"""Hipótesis "cada palabra del Voynich = una SÍLABA" (silabario verboso homofónico, E41, 2026-12-07).

Clave: tipo de palabra del Voynich -> sílaba de la lengua (varios tipos pueden ser la misma sílaba: grafías
alternativas). Modelo: bigramas de sílabas sobre el flujo continuo de sílabas (las fronteras de palabra de la
lengua NO se ven, igual que en el Voynich si cada "palabra" es una sílaba), interpolados con la unigrama
(evita el fallo del suavizado add-k). Penalización KL de frecuencias (como en el kernel) contra el colapso.
Solver: recocido incremental en C++ (voynich/cpu/syllab.cpp).
"""
from __future__ import annotations

import ctypes
import hashlib
import re
import subprocess
from collections import Counter
from pathlib import Path

import numpy as np

from . import langmodel

ROOT = Path(__file__).resolve().parent.parent
_LIB = None


def lib():
    global _LIB
    if _LIB is None:
        src = ROOT / "voynich" / "cpu" / "syllab.cpp"
        h = hashlib.sha256(src.read_bytes()).hexdigest()[:12]
        so = ROOT / "state" / "build" / f"syllab_{h}.so"
        if not so.exists():
            so.parent.mkdir(parents=True, exist_ok=True)
            tmp = so.with_suffix(".tmp.so")
            subprocess.run(["g++", "-O3", "-march=native", "-fPIC", "-shared", "-o", str(tmp), str(src)], check=True)
            tmp.replace(so)
        _LIB = ctypes.CDLL(str(so))
        _LIB.syllab_sa.restype = ctypes.c_float
    return _LIB


def _p(a):
    return ctypes.c_void_p(a.ctypes.data)


# ---------------------------------------------------------------- silabeo
def syllables(w: str) -> list[str]:
    """Silabeo aproximado (núcleos vocálicos; VCV -> V.CV; VCCV -> VC.CV)."""
    parts = re.findall(r"[^aeiouy]*[aeiouy]+", w)
    if not parts:
        return [w]
    parts[-1] += w[len("".join(parts)):]
    out = []
    for i, p in enumerate(parts):
        cons = re.match(r"[^aeiouy]*", p).group()
        if i and len(cons) >= 2:
            out[-1] += cons[:-1]
            p = p[len(cons) - 1:]
        out.append(p)
    return out


def corpus_syllables(lang: str) -> list[str]:
    words = (ROOT / "data" / "lang" / lang / "corpus.txt").read_text().split()
    return [s for w in words for s in syllables(w)]


# ---------------------------------------------------------------- modelo de sílabas
class SylModel:
    def __init__(self, syls: list[str], K: int = 1500, lam: float = 0.8):
        c = Counter(syls)
        self.inv = [s for s, _ in c.most_common(K - 1)] + ["<otra>"]
        self.idx = {s: i for i, s in enumerate(self.inv)}
        ids = np.array([self.idx.get(s, K - 1) for s in syls], np.int64)
        uni = np.bincount(ids, minlength=K).astype(float) + 0.5
        self.q = uni / uni.sum()
        bi = np.zeros((K, K))
        np.add.at(bi, (ids[:-1], ids[1:]), 1)
        cond = bi / np.maximum(bi.sum(1, keepdims=True), 1)
        P = lam * cond + (1 - lam) * self.q[None, :]
        self.B = np.log10(P).astype(np.float32)
        self.logq = np.log10(self.q).astype(np.float32)
        self.cumq = np.cumsum(self.q).astype(np.float32)
        self.K = K
        self.slen = np.zeros(K, np.uint8)
        self.slet = np.zeros(K * 8, np.uint8)
        for i, s in enumerate(self.inv):
            if s == "<otra>":
                continue
            ids_ = langmodel.to_ids(s)[:8]
            self.slen[i] = len(ids_)
            self.slet[i * 8:i * 8 + len(ids_)] = ids_
        self.Q = None

    def ids(self, syls):
        return np.array([self.idx.get(s, self.K - 1) for s in syls], np.int64)


def init_key(seq: np.ndarray, ntypes: int, model: SylModel) -> np.ndarray:
    """Arranque por rangos: el tipo en el percentil acumulado p recibe la sílaba en ese mismo percentil."""
    f = np.bincount(seq[seq >= 0], minlength=ntypes).astype(float)
    order = np.argsort(-f)
    cum_t = np.cumsum(f[order]) / f.sum()
    cum_s = np.cumsum(np.sort(model.q)[::-1])
    syl_order = np.argsort(-model.q)
    key = np.zeros(ntypes, np.int32)
    for rank, t in enumerate(order):
        key[t] = syl_order[min(np.searchsorted(cum_s, cum_t[rank] - f[t] / f.sum() / 2), model.K - 1)]
    return key


def solve(seq: np.ndarray, ntypes: int, model: SylModel, iters: int = 4_000_000, T0: float = 2.0,
          kl_w: float = 1.0, seed: int = 0, restarts: int = 4, lang: str | None = None,
          wq: float = 1.0, bijective: bool = False) -> tuple[float, np.ndarray]:
    seq = np.ascontiguousarray(seq, np.int32)
    if model.Q is None and lang:
        lm = langmodel.load(ROOT / "data" / "lang" / lang)
        # centrado en el techo (media del texto real): una sílaba larga y correcta no se penaliza por tener
        # más cuadrigramas (sin esto el optimizador prefiere sílabas cortas)
        model.Q = np.ascontiguousarray(lm["quad"] - float(lm["ceiling"]), np.float32)
    Q = model.Q if model.Q is not None else np.zeros(24 ** 4, np.float32)
    wq_ = wq if model.Q is not None else 0.0
    best = (-1e30, None)
    for r in range(restarts):
        if bijective:
            f = np.bincount(seq[seq >= 0], minlength=ntypes)
            key = np.zeros(ntypes, np.int32)
            perm = np.argsort(-model.q) if r == 0 else np.random.default_rng(seed + r).permutation(model.K)
            for rank, t in enumerate(np.argsort(-f)):
                key[t] = perm[rank % model.K]
        else:
            key = init_key(seq, ntypes, model) if r == 0 else np.random.default_rng(seed + r).choice(
                model.K, ntypes, p=model.q).astype(np.int32)
        key = np.ascontiguousarray(key, np.int32)
        sc = lib().syllab_sa(ctypes.c_int(len(seq)), _p(seq), ctypes.c_int(ntypes), ctypes.c_int(model.K),
                             _p(model.B), _p(model.logq), _p(model.cumq), _p(key), ctypes.c_int(iters),
                             ctypes.c_float(T0), ctypes.c_float(kl_w), ctypes.c_uint(seed * 977 + r),
                             ctypes.c_int(1), _p(model.slen), _p(model.slet), _p(Q), ctypes.c_float(wq_), ctypes.c_int(int(bijective)))
        if sc > best[0]:
            best = (float(sc), key.copy())
    return best


# ---------------------------------------------------------------- control positivo
def selftest(lang="la", n=20000, max_spellings=3, iters=4_000_000, seed=0, kl_w=1.0, T0=2.0, wq=1.0):
    """Cifra n sílabas reales con un silabario inventado (1..max_spellings grafías por sílaba, elegidas al
    azar en cada aparición) y comprueba cuántas posiciones recupera. Modelo entrenado en OTRA parte del corpus."""
    import time
    syls = corpus_syllables(lang)
    cut = int(len(syls) * 0.8)
    model = SylModel(syls[:cut])
    test = syls[cut:cut + n]
    rng = np.random.default_rng(seed)
    spell = {}
    types = 0
    for s in dict.fromkeys(test):
        k = int(rng.integers(1, max_spellings + 1))
        spell[s] = list(range(types, types + k))
        types += k
    seq = np.array([spell[s][int(rng.integers(len(spell[s])))] for s in test], np.int32)
    truth_type = {}
    for s, ts in spell.items():
        for t in ts:
            truth_type[t] = model.idx.get(s, model.K - 1)
    t0 = time.time()
    sc, key = solve(seq, types, model, iters=iters, seed=seed, kl_w=kl_w, T0=T0, lang=lang, wq=wq)
    ok = np.mean([key[t] == truth_type[t] for t in seq])
    inv = model.inv
    print(f"[sílabas {lang} n={n} grafías≤{max_spellings} tipos={types}] acierto por posición {100*ok:.1f}%  "
          f"puntuación {sc:.3f}  {time.time()-t0:.0f}s")
    print("   original  :", "".join(test[:40]))
    print("   recuperado:", "".join(inv[key[t]] if inv[key[t]] != "<otra>" else "?" for t in seq[:40]))
    return ok


def score_key(seq, key, model, kl_w=1.0):
    s = model.B[key[seq[:-1]], key[seq[1:]]].sum()
    cnt = np.bincount(key[seq], minlength=model.K).astype(float); N = cnt.sum()
    nz = cnt > 0
    kl = (cnt[nz] * (np.log10(cnt[nz] / N) - model.logq[nz])).sum()
    return float((s - kl_w * kl) / N)


def exact_score(seq, key, model, kl_w=1.0, wq=1.0):
    """Puntuación exacta (bigramas de sílabas + cuadrigramas de letras centrados + KL), por posición."""
    s = float(model.B[key[seq[:-1]], key[seq[1:]]].sum())
    if model.Q is not None and wq:
        letters = np.concatenate([model.slet[k * 8:k * 8 + model.slen[k]] for k in key[seq]]).astype(np.int64)
        idx = ((letters[:-3] * 24 + letters[1:-2]) * 24 + letters[2:-1]) * 24 + letters[3:]
        s += wq * float(model.Q[idx].sum())
    cnt = np.bincount(key[seq], minlength=model.K).astype(float); N = cnt.sum(); nz = cnt > 0
    s -= kl_w * float((cnt[nz] * (np.log10(cnt[nz] / N) - model.logq[nz])).sum())
    return s / N
