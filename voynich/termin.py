"""Hipótesis "el final de la palabra es una TERMINACIÓN ABREVIADA" (idea del usuario: el "9" = -us; E51, E55).

Cada palabra del Voynich = raíz (glifos; cada uno una letra, con homófonos) + rima (-dy, -aiin, -ol...: un signo de
terminación, 1-3 letras de la lista de finales de la lengua). Las palabras que son solo rima son palabras cortas
(et, in, de, que...). Clave única para todo el manuscrito. Solver: cpu/termin.cpp.
"""
from __future__ import annotations

import ctypes
import hashlib
import subprocess
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

from . import langmodel
from .pareja import BANCO, NL, RIMA, lang_model

ROOT = Path(__file__).resolve().parent.parent
_LIB = None


def lib():
    global _LIB
    if _LIB is None:
        src = ROOT / "voynich" / "cpu" / "termin.cpp"
        so = ROOT / "state" / "build" / f"termin_{hashlib.sha256(src.read_bytes()).hexdigest()[:12]}.so"
        if not so.exists():
            tmp = so.with_suffix(".tmp.so")
            subprocess.run(["g++", "-O3", "-march=native", "-fPIC", "-shared", "-o", str(tmp), str(src)], check=True)
            tmp.replace(so)
        _LIB = ctypes.CDLL(str(so))
        i, v, f = ctypes.c_int, ctypes.c_void_p, ctypes.c_float
        _LIB.termin_sa.restype = ctypes.c_double
        _LIB.termin_sa.argtypes = [i, v, i, v, i, i, v, v, v, v, v, v, ctypes.c_long, f, f, f, ctypes.c_uint]
    return _LIB


def corpus_words(lang):
    return (ROOT / "data" / "lang" / lang / "corpus.txt").read_text().split()


def units(lang: str, nend: int = 40, nshort: int = 40, ini: bool = False):
    """(lista de unidades, [ids raíz, ids rima, ids palabra corta]). Finales = los 2-3 últimos caracteres más
    frecuentes de las palabras de >= 4 letras. ini=True: los 2-3 PRIMEROS (con-, per-, pro-...), para las lecturas en
    espejo, donde el "9" queda al principio."""
    W = Counter(corpus_words(lang)[: 400_000])
    E, S = Counter(), Counter()
    for w, c in W.items():
        if len(w) >= 4:
            E[w[:2] if ini else w[-2:]] += c
            E[w[:3] if ini else w[-3:]] += c
        if len(w) <= 3:
            S[w] += c
    U = list(langmodel.ALPHABET)
    ends = [e for e, _ in E.most_common(nend)]
    short = [w for w, _ in S.most_common(nshort)]
    for x in ends + short:
        if x not in U:
            U.append(x)
    ix = {u: i for i, u in enumerate(U)}
    return U, [list(range(NL)), sorted({ix[e] for e in ends}), sorted({ix[w] for w in short})]


def solve(seq, cls, lang: str, U, lists, iters=600_000, restarts=8, threads=8, T0=30.0, T1=0.5, klw=1.0, seed=0, init=None):
    lm = lang_model(lang)
    seq, cls = np.ascontiguousarray(seq, np.int32), np.ascontiguousarray(cls, np.int32)
    ul = np.array([len(u) for u in U], np.uint8)
    ut = np.zeros((len(U), 3), np.uint8)
    for i, u in enumerate(U):
        ut[i, :len(u)] = langmodel.to_ids(u)
    lst = np.array([x for L in lists for x in L], np.int32)
    off = np.array(np.cumsum([0] + [len(L) for L in lists]), np.int32)
    m = (seq >= 0).sum() / len(cls) / 190
    L, Q = lib(), lm["cond"]

    def one(r):
        rng = np.random.default_rng([seed, r])
        key = np.array(init if init is not None else [rng.choice(lists[c]) for c in cls], np.int32)
        s = L.termin_sa(len(seq), seq.ctypes.data, len(cls), cls.ctypes.data, len(lists), len(U), ul.ctypes.data,
                        ut.ctypes.data, lst.ctypes.data, off.ctypes.data, Q.ctypes.data, key.ctypes.data, iters,
                        max(T0 * m, 6.0), max(T1 * m, 0.3), klw, int(rng.integers(1, 2**31)))
        return s, key
    with ThreadPoolExecutor(threads) as ex:
        return sorted(ex.map(one, range(restarts)), key=lambda x: -x[0])


def text(seq, key, U):
    return "".join("·" if s < 0 else U[key[s]] for s in seq)


def split(w, kind="rima"):
    """Palabra EVA -> [(tabla, símbolo)]: raíz glifo a glifo (0) + final (1); solo final -> (2).
    kind rima = grupo final entero (-edy, -aiin...); ult = solo el último glifo (el "9" literal)."""
    if kind == "ult":
        g = BANCO.findall(w)
        a, b = "".join(g[:-1]), g[-1]
    else:
        a, b = RIMA.match(w).groups()
    if not a:
        return [(2, b)]
    return [(0, g) for g in BANCO.findall(a)] + ([(1, b)] if b else [])


def build(lines, kind="rima", direction="fwd", min_count=15):
    flat = [w for ln in lines for w in ln]
    toks = [split(w, kind) if w else [None] for w in flat]
    if direction in ("rev", "wordrev"):
        toks = [x[::-1] for x in toks]
    if direction == "rev":
        toks = toks[::-1]
    cnt = Counter(t for x in toks for t in x if t)
    vocab = [t for t, c in cnt.most_common() if c >= min_count]
    ix = {t: i for i, t in enumerate(vocab)}
    ws = [np.array([ix.get(t, -1) for t in x], np.int32) for x in toks]
    return np.concatenate(ws).astype(np.int32), np.array([t[0] for t in vocab], np.int32), vocab, ws


# ------------------------------------------------------------------ control positivo
def encrypt(lang, U, lists, nword, rng, nroot=30, nrime=50, nshort=30, noise=0.1):
    W = corpus_words(lang)
    W = W[int(len(W) * 0.9):][:nword]
    ends = {U[i] for i in lists[1]}
    cut = []
    for w in W:
        if w in {U[i] for i in lists[2]}:
            cut.append([(2, w)]); continue
        e = next((w[-k:] for k in (3, 2) if len(w) > k and w[-k:] in ends), "")
        cut.append([(0, x) for x in w[: len(w) - len(e)]] + ([(1, e)] if e else []))
    tab, truth, cls = {}, [], []
    for c, n in ((0, nroot), (1, nrime), (2, nshort)):
        fr = Counter(t for x in cut for t in x if t[0] == c)
        k = Counter({t: 1 for t, _ in fr.most_common(n)})
        for _ in range(n - len(k)):
            k[max(k, key=lambda t: fr[t] / k[t])] += 1
        for t, q in k.items():
            tab[t] = (np.arange(len(truth), len(truth) + q), rng.dirichlet(np.ones(q)))
            truth += [U.index(t[1])] * q
            cls += [c] * q
    seq = [int(rng.choice(tab[t][0], p=tab[t][1])) if t in tab and rng.random() > noise else -1 for x in cut for t in x]
    return np.array(seq, np.int32), np.array(truth, np.int32), np.array(cls, np.int32)


def control(lang="la", nword=15000, seed=1, noise=0.1, nroot=30, nrime=50, nshort=30, **kw):
    U, lists = units(lang)
    seq, truth, cls = encrypt(lang, U, lists, nword, np.random.default_rng(seed), nroot, nrime, nshort, noise)
    res = solve(seq, cls, lang, U, lists, seed=seed, **kw)
    s = seq[seq >= 0]
    real = solve(seq, cls, lang, U, lists, init=truth, iters=0, restarts=1)[0][0]
    return {"n": len(seq), "nsym": len(truth), "acc": [float((k[s] == truth[s]).mean()) for _, k in res], "real": real,
            "score": [r[0] for r in res], "text": text(seq, res[0][1], U)[:130], "truth": text(seq, truth, U)[:130]}
