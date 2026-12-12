"""E70 · Frase probable que CRECE (idea del usuario 2026-12-07 y 2026-12-12: "buscar del revés, coger una frase entera
y crecer hacia arriba").

1. COLOCAR: una frase probable (config/frases_probables.yaml, sin espacios) se prueba en cada posición de la secuencia de
   símbolos. Homofónico: una letra puede tener varios símbolos, pero un símbolo da SIEMPRE la misma letra -> dos
   posiciones con letras DISTINTAS no pueden tener el mismo símbolo. Las colocaciones que lo cumplen dan una clave parcial.
2. CRECER (barato): la clave parcial se aplica a TODO el texto; donde dos símbolos fijados quedan juntos (o a un símbolo
   de distancia) salen parejas de letras, que se puntúan con la información mutua puntual (PMI) de la lengua. Se resta
   la propia ventana de la frase (eso lo cumple siempre). t = suma / raíz(n.º de parejas).
3. CRECER (solver): las 10 mejores colocaciones se congelan en el solver homofónico (cpu/frase.cpp) y se completa la
   clave; ganancia = puntuación con la frase − puntuación sin frase (mismo solver). Si la frase es verdad, la clave
   congelada lee al menos tan bien como la libre; si no, la estropea.
Todo frente a controles (texto Markov-1 y palabras barajadas), con el mismo proceso: cuenta lo que el real supere.
"""
from __future__ import annotations

import ctypes
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import yaml

from . import langmodel, pareja as p

NL = langmodel.NL
_LIB = None
_PMI: dict = {}


def lib():
    global _LIB
    if _LIB is None:
        _LIB = p.compila("frase")
        f, v, i = ctypes.c_float, ctypes.c_void_p, ctypes.c_int
        _LIB.frase_sa.restype = ctypes.c_double
        _LIB.frase_sa.argtypes = [i, v, i, v, i, v, v, v, ctypes.c_long, f, f, f, f, ctypes.c_uint, v]
    return _LIB


def frases(lang: str, minlen: int = 6) -> list:
    """[(texto, ids)] de la lengua (la_rit usa las latinas), sin espacios, sin repetir, de >= minlen letras."""
    y = yaml.safe_load((p.ROOT / "config/frases_probables.yaml").read_text())["conceptos"]
    src = "la" if lang in ("la_rit", "la_abr") else "fr" if lang == "fr_abr" else lang
    out, vistas = [], set()
    for c in y.values():
        for f in c.get(src, []) or []:
            s = "".join(langmodel.normalize_words(str(f)))
            if len(s) >= minlen and s not in vistas:
                vistas.add(s); out.append((s, langmodel.to_ids(s).astype(np.int64)))
    return out


def pmi(lang: str):
    """PMI (bits) de parejas de letras contiguas (d=1) y a un hueco (d=2) en la lengua."""
    if lang not in _PMI:
        lm = langmodel.load(p.ROOT / "data" / "lang" / lang)
        q = (10.0 ** lm["quad"].astype(float)).reshape((NL,) * 4)
        q = np.where(q <= q.min() * 1.5, 0, q); q /= q.sum()
        u = q.sum((1, 2, 3)); e = 1e-7
        m1 = np.log2((q.sum((2, 3)) + e) / (np.outer(u, u) + e))
        m2 = np.log2((q.sum((1, 3)) + e) / (np.outer(u, u) + e))
        _PMI[lang] = (m1, m2)
    return _PMI[lang]


def adyacencias(seq, nsym):
    """C1[a, b] = veces que b sigue a a; C2 = a un símbolo de distancia (sin cortes)."""
    s = np.asarray(seq)
    C = []
    for d in (1, 2):
        a, b = s[:-d], s[d:]
        ok = (a >= 0) & (b >= 0)
        if d == 2:
            ok &= s[1:-1] >= 0
        C.append(np.bincount(a[ok] * nsym + b[ok], minlength=nsym * nsym).reshape(nsym, nsym).astype(np.float32))
    return C


def colocaciones(seq, c):
    """Inicios donde la frase c (ids de letras) es coherente con un homofónico (símbolo -> una sola letra)."""
    L = len(c)
    W = np.lib.stride_tricks.sliding_window_view(np.asarray(seq), L)
    ok = (W >= 0).all(1)
    for j in range(L):
        for k in range(j + 1, L):
            if c[j] != c[k]:
                ok &= W[:, j] != W[:, k]
    return np.flatnonzero(ok), W


def puntua(W, starts, c, C, M):
    """t de crecimiento barato para cada colocación (ver docstring del módulo). -> (t, parejas)."""
    C1, C2 = C; M1, M2 = M
    L = len(c); S = W[starts]                                  # P x L símbolos
    dup = np.zeros(S.shape, bool)                              # posición repetida (mismo símbolo antes) -> fuera
    for j in range(1, L):
        dup[:, j] = (S[:, :j] == S[:, j:j + 1]).any(1)
    m = (~dup).astype(np.float32)
    mm = m[:, :, None] * m[:, None, :]
    a, b = S[:, :, None], S[:, None, :]
    n1, n2 = C1[a, b] * mm, C2[a, b] * mm
    num = (n1 * M1[c[:, None], c[None, :]]).sum((1, 2)) + (n2 * M2[c[:, None], c[None, :]]).sum((1, 2))
    den = n1.sum((1, 2)) + n2.sum((1, 2))
    own = M1[c[:-1], c[1:]].sum() + M2[c[:-2], c[2:]].sum()
    num, den = num - own, den - (2 * L - 3)
    return num / np.sqrt(np.maximum(den, 1)), den


def mejores(seq, nsym, lang, k=10, por_frase=2, minpar=20):
    """Todas las frases de la lengua -> (n.º colocaciones coherentes, k mejores [(t, frase, inicio, clave parcial)])."""
    C, M = adyacencias(seq, nsym), pmi(lang)
    todas, ncol = [], 0
    for s, c in frases(lang):
        if len(c) > len(seq):
            continue
        st, W = colocaciones(seq, c)
        ncol += len(st)
        if not len(st):
            continue
        for a in range(0, len(st), 4000):
            t, den = puntua(W, st[a:a + 4000], c, C, M)
            for i in np.argsort(-t)[:por_frase * 3]:
                if den[i] >= minpar:
                    todas.append((float(t[i]), s, int(st[a + i])))
    todas.sort(reverse=True)
    out, cuenta = [], {}
    for t, s, i in todas:
        if cuenta.get(s, 0) < por_frase:
            cuenta[s] = cuenta.get(s, 0) + 1; out.append((t, s, i))
        if len(out) == k:
            break
    return ncol, out


def clave_parcial(seq, frase: str, i: int) -> dict:
    c = langmodel.to_ids(frase)
    return {int(seq[i + j]): int(c[j]) for j in range(len(c))}


def crece(seq, cls, lm, fija: dict | None, iters, restarts=4, threads=4, seed=0):
    """Solver homofónico con los símbolos de `fija` congelados. -> (puntuación por símbolo, clave)."""
    seq, cls = np.ascontiguousarray(seq, np.int32), np.ascontiguousarray(cls, np.int32)
    nsym, u, Q = len(cls), lm["u"], lm["cond"]
    m = (seq >= 0).sum() / nsym / 190
    T0, T1 = max(30.0 * m, 6.0), max(1.0 * m, 0.3)
    pr = u.astype(float) / u.astype(float).sum()
    fijo = np.zeros(nsym, np.uint8)
    for s in (fija or {}):
        fijo[s] = 1
    L = lib(); n = int((seq >= 0).sum())

    def one(r):
        rng = np.random.default_rng([seed, r])
        key = rng.choice(NL, nsym, p=pr).astype(np.uint8)
        for s, l in (fija or {}).items():
            key[s] = l
        sc = L.frase_sa(len(seq), seq.ctypes.data, nsym, cls.ctypes.data, int(cls.max()) + 1, Q.ctypes.data,
                        u.ctypes.data, key.ctypes.data, iters, T0, T1, 1.0, 0.0, int(rng.integers(1, 2**31)),
                        fijo.ctypes.data)
        return sc / n, key
    with ThreadPoolExecutor(threads) as ex:
        return max(ex.map(one, range(restarts)), key=lambda x: x[0])


def evalua(seq, cls, lang, iters, k=10, threads=4, restarts=4):
    """Proceso completo sobre un texto: colocar, crecer barato, crecer con solver. -> dict."""
    lm = p.lang_model(lang); nsym = len(cls)
    ncol, top = mejores(seq, nsym, lang, k=k)
    libre = crece(seq, cls, lm, None, iters, restarts, threads)
    res = []
    for t, s, i in top:
        sc, key = crece(seq, cls, lm, clave_parcial(seq, s, i), iters, restarts, threads)
        res.append({"t": round(t, 2), "frase": s, "pos": i, "sc": round(sc, 4), "gan": round(sc - libre[0], 4),
                    "leg": round(p.leg(seq, key, lm), 3), "texto": p.text(seq[max(0, i - 30):i + 90], key), "_key": key})
    res.sort(key=lambda r: -r["gan"])
    return {"ncol": ncol, "libre": round(libre[0], 4), "leg_libre": round(p.leg(seq, libre[1], lm), 3),
            "tmax": max((r["t"] for r in res), default=None), "ganmax": res[0]["gan"] if res else None, "top": res,
            "_libre": libre[1]}


def limpia(d):
    """Quita las claves internas (_key, _libre) para guardar en JSON."""
    if isinstance(d, dict):
        return {k: limpia(v) for k, v in d.items() if not k.startswith("_")}
    return [limpia(x) for x in d] if isinstance(d, list) else d


# ------------------------------------------------------------------ control positivo
def cifra(x, nsym, rng):
    """Homofónico: nsym símbolos repartidos entre las letras según su frecuencia, uso desigual. -> (seq, verdad)."""
    f = np.bincount(x, minlength=NL).astype(float) + 1
    n = np.ones(NL, int)
    for _ in range(nsym - NL):
        n[np.argmax(f / n)] += 1
    verdad = np.repeat(np.arange(NL), n).astype(np.uint8)
    off = np.concatenate([[0], np.cumsum(n)])
    pesos = [rng.dirichlet(np.ones(k) * 2) for k in n]
    seq = np.array([off[l] + rng.choice(n[l], p=pesos[l]) for l in x], np.int32)
    return seq, verdad
