"""Hipótesis "cada palabra del Voynich = 1-2 (o 3) LETRAS" (E54, 2026-12-09).

Principio de la palabra = una letra, final (rima) = otra, con varias formas de escribir cada letra (homófonos);
las palabras que son solo rima = una letra. Es un homofónico con ~100-200 símbolos y UNA clave para todo el
manuscrito (decenas de miles de letras). Solver propio en C++ (cpu/pareja.cpp) porque el motor general se
queda en 64 símbolos y 4096 glifos.
"""
from __future__ import annotations

import ctypes
import hashlib
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

from . import langmodel

ROOT = Path(__file__).resolve().parent.parent
NL = langmodel.NL
_LIB = None


def lib():
    global _LIB
    if _LIB is None:
        src = ROOT / "voynich" / "cpu" / "pareja.cpp"
        so = ROOT / "state" / "build" / f"pareja_{hashlib.sha256(src.read_bytes()).hexdigest()[:12]}.so"
        if not so.exists():
            so.parent.mkdir(parents=True, exist_ok=True)
            tmp = so.with_suffix(".tmp.so")
            subprocess.run(["g++", "-O3", "-march=native", "-ffast-math", "-fPIC", "-shared", "-o", str(tmp), str(src)], check=True)
            tmp.replace(so)
        _LIB = ctypes.CDLL(str(so))
        _LIB.pareja_sa.restype = ctypes.c_double
        _LIB.pareja_sa.argtypes = [ctypes.c_int, ctypes.c_void_p, ctypes.c_int, ctypes.c_void_p, ctypes.c_void_p,
                                   ctypes.c_void_p, ctypes.c_long, ctypes.c_float, ctypes.c_float, ctypes.c_float,
                                   ctypes.c_float, ctypes.c_uint]
        _LIB.pareja_em.restype = ctypes.c_double
        _LIB.pareja_em.argtypes = [ctypes.c_int, ctypes.c_void_p, ctypes.c_int, ctypes.c_void_p, ctypes.c_void_p,
                                   ctypes.c_void_p, ctypes.c_int, ctypes.c_int]
    return _LIB


def lang_model(lang: str) -> dict:
    return langmodel.load(ROOT / "data" / "lang" / lang)


def solve(seq: np.ndarray, nsym: int, lm: dict, iters: int = 1_000_000, restarts: int = 6, threads: int = 6,
          T0: float = 60.0, T1: float = 1.0, klw: float = 4.0, wu: float = 0.0, seed: int = 0, init=None):
    """Devuelve [(puntuación, clave)] ordenado de mejor a peor."""
    seq = np.ascontiguousarray(seq, np.int32)
    Q = np.ascontiguousarray(lm["quad"], np.float32)
    u = np.asarray(lm["uni"], np.float64)
    if u.min() < 0:
        u = 10.0 ** u
    u = np.maximum(u / u.sum(), 1e-5).astype(np.float32)
    L = lib()

    def one(r):
        rng = np.random.default_rng([seed, r])
        key = rng.choice(NL, nsym, p=u.astype(float) / u.astype(float).sum()).astype(np.uint8)
        if init is not None:
            key = init.copy()
        s = L.pareja_sa(len(seq), seq.ctypes.data, nsym, Q.ctypes.data, u.ctypes.data, key.ctypes.data,
                        iters, T0, T1, klw, wu, int(rng.integers(1, 2**31)))
        return s, key
    with ThreadPoolExecutor(threads) as ex:
        return sorted(ex.map(one, range(restarts)), key=lambda x: -x[0])


def _ngram_tables(lm):
    """Transiciones condicionales de orden 1 y 2 (marginales de los cuadrigramas conjuntos)."""
    q = (10.0 ** lm["quad"].astype(np.float64)).reshape(NL, NL, NL, NL)
    t3 = q.sum(3) + 1e-9
    t2 = t3.sum(2)
    u = t2.sum(1) / t2.sum()
    A1 = t2 / t2.sum(1, keepdims=True)
    A2 = t3 / t3.sum(2, keepdims=True)
    A2 = 0.97 * A2 + 0.03 * A1[None, :, :]
    c = lambda a: np.ascontiguousarray(a, np.float32)  # noqa: E731
    return c(u), c(A1), c(t2 / t2.sum()), c(A2)


def em(seq, nsym, lm, restarts=40, it1=60, keep=6, it2=25, threads=6, seed=0, sa_iters=400_000, klw=5.0, warm=0.3):
    """HMM orden 1 con muchos arranques -> los mejores a orden 2 -> recocido corto con cuadrigramas.
    Devuelve [(puntuación SA, clave, log-verosimilitud)] de mejor a peor."""
    seq = np.ascontiguousarray(seq, np.int32)
    u, A1, pi2, A2 = _ngram_tables(lm)
    fs = np.bincount(seq[seq >= 0], minlength=nsym) + 0.5
    L = lib()

    def run1(r):
        rng = np.random.default_rng([seed, r])
        E = (fs / fs.sum())[None, :] * np.exp(rng.normal(0, warm, (NL, nsym)))
        E = np.ascontiguousarray(E / E.sum(1, keepdims=True), np.float32)
        ll = L.pareja_em(len(seq), seq.ctypes.data, nsym, A1.ctypes.data, u.ctypes.data, E.ctypes.data, 1, it1)
        return ll, E

    def run2(x):
        E = x[1].copy()
        ll = L.pareja_em(len(seq), seq.ctypes.data, nsym, A2.ctypes.data, pi2.ctypes.data, E.ctypes.data, 2, it2)
        key = (E * u[:, None]).argmax(0).astype(np.uint8)
        s, k = solve(seq, nsym, lm, iters=sa_iters, restarts=1, threads=1, T0=20, T1=1, klw=klw, init=key, seed=seed)[0]
        return s, k, ll
    with ThreadPoolExecutor(threads) as ex:
        a = sorted(ex.map(run1, range(restarts)), key=lambda x: -x[0])
        return sorted(ex.map(run2, a[:keep]), key=lambda x: -x[0])


def leg(seq: np.ndarray, key: np.ndarray, lm: dict) -> float:
    """Legibilidad (0 = letras al azar, 1 = texto real) SIN penalización KL; ignora ventanas con cortes."""
    s = np.asarray(seq)
    w = np.lib.stride_tricks.sliding_window_view(s, 4)
    w = w[(w >= 0).all(1)]
    k = np.asarray(key, np.int64)[w]
    q = lm["quad"][((k[:, 0] * NL + k[:, 1]) * NL + k[:, 2]) * NL + k[:, 3]].mean()
    return float(langmodel.legibility(q, lm))


def text(seq, key) -> str:
    return "".join("·" if s < 0 else langmodel.ALPHABET[key[s]] for s in seq)


# ------------------------------------------------------------------ control positivo
def encrypt(letters: np.ndarray, nword: int, rng, npre=100, nsuf=50, nuni=15, p1=0.15, noise=0.0, skew=1.0):
    """Cifra como la hipótesis: cada palabra = 1 letra (prob p1, tabla 'sola') o 2 (tabla principio + tabla final).
    Homófonos repartidos según frecuencia; uso desigual (Dirichlet `skew`). noise = fracción de símbolos cortados."""
    freq = np.bincount(letters, minlength=NL) + 1.0
    off, tabs = 0, []
    for m in (npre, nsuf, nuni):
        n = np.zeros(NL, int)
        order = np.argsort(-freq)
        if m >= NL:
            n[:] = 1
        else:                       # tabla corta: solo las letras frecuentes pueden ir solas
            n[order[:m]] = 1
        for _ in range(m - n.sum()):
            n[np.argmax(freq / np.maximum(n, 1) * (n > 0))] += 1
        t = []
        for l in range(NL):
            t.append((np.arange(off, off + n[l]), rng.dirichlet([skew] * n[l]) if n[l] else None))
            off += n[l]
        tabs.append(t)
    truth = np.full(off, 255, np.uint8)
    for t in tabs:
        for l in range(NL):
            truth[t[l][0]] = l
    out, i = [], 0
    for _ in range(nword):
        if i + 2 > len(letters):
            break
        a, b = letters[i], letters[i + 1]
        if rng.random() < p1 and len(tabs[2][a][0]):
            out.append(rng.choice(tabs[2][a][0], p=tabs[2][a][1])); i += 1
        else:
            out.append(rng.choice(tabs[0][a][0], p=tabs[0][a][1]))
            out.append(rng.choice(tabs[1][b][0], p=tabs[1][b][1])); i += 2
    seq = np.array(out, np.int32)
    if noise:
        seq[rng.random(len(seq)) < noise] = -1
    return seq, truth


def control_em(lang="la", nword=20000, noise=0.15, seed=1, **kw):
    sk = {k: kw.pop(k) for k in ("npre", "nsuf", "nuni", "p1", "skew") if k in kw}
    lm = lang_model(lang)
    words = (ROOT / "data" / "lang" / lang / "corpus.txt").read_text().split()
    ids = langmodel.to_ids("".join(words[int(len(words) * 0.9):])).astype(np.int64)
    seq, truth = encrypt(ids, nword, np.random.default_rng(seed), noise=noise, **sk)
    res = em(seq, len(truth), lm, seed=seed, **kw)
    s = seq[seq >= 0]
    return {"n": len(seq), "nsym": len(truth), "acc": [float((r[1][s] == truth[s]).mean()) for r in res],
            "score": [r[0] for r in res], "ll": [r[2] for r in res], "leg": leg(seq, res[0][1], lm),
            "text": text(seq, res[0][1])[:150], "truth": text(seq, truth)[:150]}


def control(lang="la", nword=20000, noise=0.15, iters=1_000_000, seed=1, **kw):
    """Control positivo: % de letras recuperadas con el texto NO usado para entrenar (10 % final del corpus)."""
    sk = {k: kw.pop(k) for k in ("npre", "nsuf", "nuni", "p1", "skew") if k in kw}
    lm = lang_model(lang)
    words = (ROOT / "data" / "lang" / lang / "corpus.txt").read_text().split()
    ids = langmodel.to_ids("".join(words[int(len(words) * 0.9):])).astype(np.int64)
    rng = np.random.default_rng(seed)
    seq, truth = encrypt(ids, nword, rng, noise=noise, **sk)
    res = solve(seq, len(truth), lm, iters=iters, seed=seed, **kw)
    s = seq[seq >= 0]
    acc = [float((k[s] == truth[s]).mean()) for _, k in res]
    return {"n": len(seq), "nsym": len(truth), "acc": acc, "score": [r[0] for r in res], "leg": leg(seq, res[0][1], lm),
            "score_true": solve(seq, len(truth), lm, iters=0, restarts=1, init=truth, **{k: kw[k] for k in ("klw", "wu") if k in kw})[0][0], "leg_true": leg(seq, truth, lm), "text": text(seq, res[0][1])[:150], "truth": text(seq, truth)[:150]}
