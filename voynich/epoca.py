"""E75 · Homófonos como los de la época: las claves italianas de h. 1400 (Mantua 1401) dan varios signos a las VOCALES y uno a las
consonantes. Imponer ese reparto quita libertad al homofónico (menos soluciones falsas). Clave única para toda la sección.

Repartos (mínimo, máximo de signos por letra):
  mantua: a e i o 2-4, u 1-4, consonantes 0-1        laxa: vocales 1-4, consonantes 0-2
No cubre nulos, sílabas ni nomenclátor."""
from __future__ import annotations

import ctypes
from concurrent.futures import ThreadPoolExecutor

import numpy as np

from . import langmodel, pareja as p

NL, VOC = langmodel.NL, [langmodel.A2I[c] for c in "aeiou"]
REPARTOS = ("mantua", "laxa")
_L = None


def _lib():
    global _L
    if _L is None:
        _L = p.compila("epoca")
        f, v, i = ctypes.c_float, ctypes.c_void_p, ctypes.c_int
        _L.epoca_sa.restype = ctypes.c_double
        _L.epoca_sa.argtypes = [i, v, v, i, v, v, v, v, v, ctypes.c_long, f, f, ctypes.c_uint, v, f]
    return _L


def limites(reparto: str):
    mn, mx = np.zeros(NL, np.int32), np.full(NL, {"mantua": 1, "laxa": 2, "libre": 99}[reparto], np.int32)
    if reparto != "libre":
        mn[VOC], mx[VOC] = (2 if reparto == "mantua" else 1), 4
        mn[langmodel.A2I["u"]] = 1
    return mn, mx


def clave_azar(nsym, mn, mx, u, rng):
    """Clave inicial válida: mínimos primero, el resto al azar según la frecuencia de cada letra."""
    k = list(np.repeat(np.arange(NL), mn))
    assert len(k) <= nsym <= mx.sum(), f"{nsym} signos no caben en el reparto"
    n = mn.copy()
    while len(k) < nsym:
        q = np.where(n < mx, u, 0).astype(float)
        a = rng.choice(NL, p=q / q.sum()); k.append(a); n[a] += 1
    return rng.permutation(np.array(k, np.uint8))


def solve(seq, nsym, lm, reparto, iters=300_000, restarts=8, threads=4, T0=None, T1=None, seed=0, fija=None, pswap=0.5):
    """[(puntuación, clave)] de mejor a peor. Mismo objetivo que pareja.solve (cuadrigramas condicionales + emisión)."""
    seq = np.asarray(seq)
    w = np.lib.stride_tricks.sliding_window_view(seq, 4)
    g, c = np.unique(w[(w >= 0).all(1)], axis=0, return_counts=True)
    g, c = np.ascontiguousarray(g, np.int32), c.astype(np.float32)
    f = np.bincount(seq[seq >= 0], minlength=nsym).astype(np.float64)
    mn, mx = limites(reparto); Q, L = lm["cond"], _lib()
    m = f.sum() / nsym / 190
    fijo = np.zeros(nsym, np.uint8)                    # fija: {símbolo: letra} congelados (E84; usar con reparto 'libre')
    for s in (fija or {}): fijo[s] = 1
    T0, T1 = T0 or max(30 * m, 6.0), T1 or max(m, 0.3)

    def one(r):
        rng = np.random.default_rng([seed, r])
        key = clave_azar(nsym, mn, mx, lm["u"], rng).astype(np.uint8)
        for s, l in (fija or {}).items(): key[s] = l
        s = L.epoca_sa(len(g), g.ctypes.data, c.ctypes.data, nsym, f.ctypes.data, Q.ctypes.data, mn.ctypes.data,
                       mx.ctypes.data, key.ctypes.data, iters, T0, T1, int(rng.integers(1, 2**31)), fijo.ctypes.data, pswap)
        return s, key
    with ThreadPoolExecutor(threads) as ex:
        return sorted(ex.map(one, range(restarts)), key=lambda x: -x[0])


def cifra(ids, nsym, reparto, rng, err=0.0):
    """Cifra con una clave de época de nsym signos: los signos sobrantes van a las letras más cargadas; homófonos de uso desigual."""
    f = np.bincount(ids, minlength=NL).astype(float)
    mn, mx = limites(reparto); n = np.maximum(mn, (f > 0).astype(int))
    while n.sum() > nsym:                              # no caben todas: las letras más raras quedan sin signo
        n[min(np.flatnonzero(n > mn), key=lambda a: f[a])] -= 1
    while n.sum() < nsym:
        n[np.argmax(np.where(n < mx, f / np.maximum(n, 1), -1))] += 1
    sig = np.split(rng.permutation(nsym), np.cumsum(n)[:-1])
    truth = np.zeros(nsym, np.uint8); out = np.full(len(ids), -1, np.int32)
    for a in range(NL):
        truth[sig[a]] = a
        if n[a]:
            i = ids == a; out[i] = rng.choice(sig[a], i.sum(), p=rng.dirichlet(np.full(n[a], 3.0)))
    e = rng.random(len(out)) < err
    out[e] = rng.permutation(out)[e]
    return out, truth


def control(lang="it", reparto="mantua", resuelve=None, solve_lang=None, n=35000, nsym=34, err=0.0, seed=1, **kw):
    """Control positivo con el 10 % final del corpus (fuera del entrenamiento)."""
    lm = p.lang_model(solve_lang or lang)
    ws = (p.ROOT / "data/lang" / lang / "corpus.txt").read_text().split()
    ids = langmodel.to_ids("".join(ws[int(len(ws) * 0.9):])).astype(np.int64)[:n]
    seq, truth = cifra(ids, nsym, reparto, np.random.default_rng(seed), err)
    res = solve(seq, nsym, lm, resuelve or reparto, seed=seed, **kw)
    s = seq[seq >= 0]
    return {"n": len(seq), "acierto": [round(float((k[s] == truth[s]).mean()), 3) for _, k in res],
            "acuerdo": round(p.agreement(seq, res), 3), "leg": round(p.leg(seq, res[0][1], lm), 3),
            "texto": p.text(seq, res[0][1])[:70]}
