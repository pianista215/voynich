"""E60 · Glifos que no valen nada (idea aceptada por el usuario, 2026-12-10): homofónico de clave ÚNICA para todo el
manuscrito en el que cada glifo es una letra o un NULO (adorno/relleno). Solver en cpu/nulos.cpp; ver allí la puntuación.

Troceos: cualquier esquema de tokenize.py, o "<esquema>^": además distingue el primer y el último glifo de cada línea
("x^", "x$") para que puedan ser adorno solo en esa posición.
"""
from __future__ import annotations

import ctypes
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

import numpy as np

from . import langmodel, pareja
from .tokenize import tokenize

NL, NUL = langmodel.NL, 24
_LIB = None


def lib():
    global _LIB
    if _LIB is None:
        _LIB = pareja.compila("nulos")
        f, v, i = ctypes.c_float, ctypes.c_void_p, ctypes.c_int
        _LIB.nulos_sa.restype = ctypes.c_double
        _LIB.nulos_sa.argtypes = [i, v, i, v, v, ctypes.c_long, f, f, f, i, ctypes.c_uint]
    return _LIB


def build(lines, scheme="glyph", direction="fwd", min_count=15):
    """-> (seq, vocab, ws): como pareja.build, con marcas de borde de línea si el esquema acaba en ^."""
    borde, sch = scheme.endswith("^"), scheme.rstrip("^")
    toks = []
    for ln in lines:
        x = [tokenize(w, sch) if w else [None] for w in ln]
        if borde and x:
            if x[0][0]: x[0][0] += "^"
            if x[-1][-1] and len(x[-1]) + len(x) > 2: x[-1][-1] += "$"
        toks += x
    if direction in ("rev", "wordrev"):
        toks = [x[::-1] for x in toks]
    if direction == "rev":
        toks = toks[::-1]
    cnt = Counter(t for x in toks for t in x if t)
    vocab = [t for t, c in cnt.most_common() if c >= min_count]
    idx = {t: i for i, t in enumerate(vocab)}
    ws = [np.array([idx.get(t, -1) for t in x], np.int32) for x in toks]
    return np.concatenate(ws), vocab, ws


def solve(seq, nsym, lm, iters=200_000, restarts=8, threads=8, T0=30.0, T1=1.0, pnul=0.1, maxnul=0.35, seed=0):
    seq = np.ascontiguousarray(seq, np.int32)
    N = int((seq >= 0).sum()); m = N / nsym / 190
    T0, T1 = max(T0 * m, 6.0), max(T1 * m, 0.3)
    p = lm["u"].astype(float) / lm["u"].astype(float).sum()
    L = lib()

    def one(r):
        rng = np.random.default_rng([seed, r])
        key = rng.choice(NL, nsym, p=p).astype(np.uint8)
        s = L.nulos_sa(len(seq), seq.ctypes.data, nsym, lm["cond"].ctypes.data, key.ctypes.data, iters, T0, T1, pnul,
                       int(maxnul * N), int(rng.integers(1, 2**31)))
        return s / N, key
    with ThreadPoolExecutor(threads) as ex:
        return sorted(ex.map(one, range(restarts)), key=lambda x: -x[0])


def text(seq, key) -> str:
    return "".join("·" if s < 0 else langmodel.ALPHABET[key[s]] for s in seq if s < 0 or key[s] < NUL)


def control(lang="la", n=60000, nhom=34, nnul=6, frac=0.2, noise=0.02, seed=1, borde=False, **kw) -> dict:
    """Control positivo: texto no visto, homofónico de `nhom` símbolos + `nnul` símbolos nulos (frac del total)."""
    rng = np.random.default_rng(seed); lm = pareja.lang_model(lang)
    words = (pareja.ROOT / "data/lang" / lang / "corpus.txt").read_text().split()
    ids = langmodel.to_ids("".join(words[int(len(words) * 0.9):])).astype(int)[:int(n * (1 - frac))]
    f = np.bincount(ids, minlength=NL).astype(float); h = (f > 0).astype(int)
    while h.sum() < nhom: h[np.argmax(f / np.maximum(h, 1) * (h > 0))] += 1
    truth = np.repeat(np.arange(NL), h); off = np.cumsum(h) - h
    out = []
    for a in ids:
        while rng.random() < frac: out.append(len(truth) + rng.choice(nnul, p=np.arange(1, nnul + 1) / (nnul * (nnul + 1) / 2)))
        out.append(off[a] + rng.integers(h[a]))
    seq = np.array(out, np.int32); truth = np.r_[truth, [NUL] * nnul].astype(np.uint8)
    seq[rng.random(len(seq)) < noise] = -1
    res = solve(seq, len(truth), lm, seed=seed, **kw)
    s = seq[seq >= 0]
    return {"n": len(seq), "sc": [round(a, 4) for a, _ in res], "acc": [round(float((k[s] == truth[s]).mean()), 3) for _, k in res],
            "nulos": [int((k == NUL).sum()) for _, k in res], "text": text(seq, res[0][1])[:100], "truth": text(seq, truth)[:100]}
