"""E72 · "Bolsa de palabras": clave única para TODO el manuscrito, puntuada sin mirar el orden de las palabras.

Pregunta del usuario (2026-12-13): ¿y si el texto es un puzzle (trozos de un sitio combinados con otros)? Con trozos
grandes los ataques de siempre verían palabras igual; con palabras cambiadas de sitio, los cuadrigramas que cruzan
palabras se rompen. Aquí el modelo de lengua tiene 25 símbolos (24 letras + ESPACIO) y se entrena con las palabras del
corpus BARAJADAS: solo sabe cómo son las palabras por dentro y por sus bordes. El Voynich se da palabra a palabra
(espacios del manuscrito = espacio fijo) y el recocido (cpu/bolsa.cpp) busca la clave homofónica.
Medidas: legibilidad de palabras (0 = letras barajadas, 1 = palabras reales), acuerdo entre arranques y PALABRAS DEL
DICCIONARIO que salen (fracción de apariciones de >= 3 letras y tipos distintos de >= 4 letras), siempre frente a
controles markov1/markov2 DENTRO de la palabra (misma forma de palabra que el Voynich, sin lengua detrás).
"""
from __future__ import annotations

import ctypes
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

from . import langmodel
from . import pareja as p

ROOT = Path(__file__).resolve().parent.parent
SP, NLB = 24, 25
ALF = langmodel.ALPHABET + "_"
_LIB = None
_LM: dict = {}


def lib():
    global _LIB
    if _LIB is None:
        _LIB = p.compila("bolsa")
        f, v, i = ctypes.c_float, ctypes.c_void_p, ctypes.c_int
        _LIB.bolsa_sa.restype = ctypes.c_double
        _LIB.bolsa_sa.argtypes = [i, v, i, i, i, v, v, v, ctypes.c_long, f, f, f, ctypes.c_uint, v]
    return _LIB


def _stream(words, rng):
    ids = [np.array([SP], np.int64)]
    for i in rng.permutation(len(words)):
        ids.append(np.append(langmodel.to_ids(words[i]).astype(np.int64), SP))
    return np.concatenate(ids)


def _mean_cond(s, cond):
    w = np.lib.stride_tricks.sliding_window_view(s, 4)
    return float(cond[((w[:, 0] * NLB + w[:, 1]) * NLB + w[:, 2]) * NLB + w[:, 3]].mean())


def lang_model(lang: str) -> dict:
    """Cuadrigramas condicionales interpolados (como pareja.lang_model) sobre palabras barajadas, con ESPACIO.
    techo = palabras reales no vistas (10 % final) barajadas; suelo = mismas letras barajadas (espacios en su sitio)."""
    if lang in _LM:
        return _LM[lang]
    words = [w for w in (ROOT / "data" / "lang" / lang / "corpus.txt").read_text().split() if w]
    words = [w for w in words if all(c in langmodel.A2I for c in w)]
    cut = int(len(words) * 0.9)
    tr, ho = words[:cut], words[cut:]
    rng = np.random.default_rng(0)
    s = _stream(tr, rng)
    w = np.lib.stride_tricks.sliding_window_view(s, 4)
    q = np.bincount(((w[:, 0] * NLB + w[:, 1]) * NLB + w[:, 2]) * NLB + w[:, 3], minlength=NLB ** 4)
    q = q.astype(float).reshape((NLB,) * 4)
    t = q.sum(0); b = t.sum(0); u = b.sum(0) / b.sum()
    c = lambda a: a / np.maximum(a.sum(-1, keepdims=True), 1e-12)  # noqa: E731
    P2 = 0.95 * c(b) + 0.05 * np.maximum(u, 1e-5)
    P4 = 0.75 * c(q) + 0.25 * (0.8 * c(t) + 0.2 * P2)
    cond = np.ascontiguousarray(np.log10(P4).reshape(-1), np.float32)
    sh = _stream(ho[:60000], rng)
    techo = _mean_cond(sh, cond)
    let = sh[sh != SP].copy(); rng.shuffle(let); fl = sh.copy(); fl[fl != SP] = let
    suelo = _mean_cond(fl, cond)
    cnt = Counter(tr)
    lm = {"cond": cond, "u": np.maximum(u[:24], 1e-5).astype(np.float32), "techo": techo, "suelo": suelo,
          "dic": {x for x, n in cnt.items() if n >= 2}, "lang": lang}
    _LM[lang] = lm
    return lm


def leg(seq, key, lm) -> float:
    s = np.asarray(seq); w = np.lib.stride_tricks.sliding_window_view(s, 4); w = w[(w >= 0).all(1)]
    k = np.asarray(key, np.int64)[w]
    m = float(lm["cond"][((k[:, 0] * NLB + k[:, 1]) * NLB + k[:, 2]) * NLB + k[:, 3]].mean())
    return (m - lm["suelo"]) / (lm["techo"] - lm["suelo"])


# ------------------------------------------------------------------ texto palabra a palabra
def build(words_tok, min_count=5):
    """words_tok: lista de palabras, cada una lista de unidades (str). -> seq (con ESPACIO = último símbolo), vocab, ws.
    Las palabras con alguna unidad rara (< min_count) se quitan enteras (no se trocean)."""
    cnt = Counter(t for w in words_tok for t in w)
    vocab = [t for t, c in cnt.most_common() if c >= min_count]
    ix = {t: i for i, t in enumerate(vocab)}
    ws = [np.array([ix[t] for t in w], np.int32) for w in words_tok if w and all(t in ix for t in w)]
    return junta(ws, len(vocab)), vocab, ws


def junta(ws, nsym):
    out = [np.array([nsym], np.int32)]
    for w in ws:
        out += [w, np.array([nsym], np.int32)]
    return np.concatenate(out).astype(np.int32)


def control_ws(ws, nsym, orden: int, seed: int):
    """Palabras sintéticas con una cadena de Markov de orden 1 o 2 DENTRO de la palabra (inicio y fin incluidos)."""
    rng = np.random.default_rng(seed)
    nxt: dict = {}
    for w in ws:
        x = [-1] * orden + list(map(int, w)) + [-2]
        for i in range(orden, len(x)):
            nxt.setdefault(tuple(x[i - orden:i]), []).append(x[i])
    out = []
    for _ in range(len(ws)):
        h, w = [-1] * orden, []
        while len(w) < 30:
            o = nxt[tuple(h[-orden:])]
            c = o[rng.integers(len(o))]
            if c == -2:
                break
            w.append(c); h.append(c)
        if w:
            out.append(np.array(w, np.int32))
    return out


def solve(seq, nsym, lm, iters=400_000, restarts=6, threads=6, T0=30.0, T1=1.0, klw=1.0, seed=0):
    seq = np.ascontiguousarray(seq, np.int32)
    ntot = nsym + 1
    fijo = np.zeros(ntot, np.uint8); fijo[nsym] = 1
    m = (seq >= 0).sum() / ntot / 190
    T0, T1 = max(T0 * m, 6.0), max(T1 * m, 0.3)
    u = lm["u"].astype(float); pr = u / u.sum()
    L = lib()

    def one(r):
        rng = np.random.default_rng([seed, r])
        key = np.append(rng.choice(24, nsym, p=pr), SP).astype(np.uint8)
        s = L.bolsa_sa(len(seq), seq.ctypes.data, ntot, NLB, 24, lm["cond"].ctypes.data, lm["u"].ctypes.data,
                       key.ctypes.data, iters, T0, T1, klw, int(rng.integers(1, 2**31)), fijo.ctypes.data)
        return s, key
    with ThreadPoolExecutor(threads) as ex:
        return sorted(ex.map(one, range(restarts)), key=lambda x: -x[0])


def palabras(ws, key, lm):
    """Palabras descifradas: fracción de apariciones (>= 3 letras) en el diccionario; tipos distintos (>= 4) en él."""
    dec = ["".join(ALF[key[s]] for s in w) for w in ws]
    l3 = [d for d in dec if len(d) >= 3]
    tok = float(np.mean([d in lm["dic"] for d in l3])) if l3 else 0.0
    tipos = {d for d in dec if len(d) >= 4}
    hit = sorted(tipos & lm["dic"], key=lambda d: -dec.count(d))
    return {"tok3": round(tok, 4), "tipos4": len(hit), "frac_tipos4": round(len(hit) / max(1, len(tipos)), 4),
            "ejemplos": hit[:15]}


def evalua(ws, nsym, lm, **kw):
    seq = junta(ws, nsym)
    res = solve(seq, nsym, lm, **kw)
    key = res[0][1]
    s = seq[seq < nsym]
    ag = float(np.mean([(key[s] == k[s]).mean() for _, k in res[1:4]]))
    return {"leg": round(leg(seq, key, lm), 4), "acuerdo": round(ag, 3), **palabras(ws, key, lm),
            "texto": " ".join("".join(ALF[key[x]] for x in w) for w in ws[:30])}, key


# ------------------------------------------------------------------ control positivo
def cifra(lang, nword, nsym, seed, desde=0.9, otra=None):
    """Palabras reales no vistas (10 % final), en orden BARAJADO, cifradas con un homofónico de nsym símbolos
    (homófonos repartidos por frecuencia, uso desigual). -> ws, verdad[símbolo]."""
    rng = np.random.default_rng(seed)
    words = [w for w in (ROOT / "data" / "lang" / lang / "corpus.txt").read_text().split()
             if w and all(c in langmodel.A2I for c in w)]
    words = words[int(len(words) * desde):]
    words = [words[i] for i in rng.permutation(len(words))[:nword]]
    freq = np.bincount(np.concatenate([langmodel.to_ids(w) for w in words]), minlength=24) + 1.0
    n = (freq > 1).astype(int)
    for _ in range(nsym - n.sum()):
        n[np.argmax(freq / np.maximum(n, 1) * (freq > 1))] += 1
    off, tab, verdad = 0, [], []
    for a in range(24):
        tab.append((np.arange(off, off + n[a]), rng.dirichlet(np.ones(n[a])) if n[a] else None)); off += n[a]
        verdad += [a] * n[a]
    ws = [np.array([rng.choice(tab[c][0], p=tab[c][1]) for c in langmodel.to_ids(w)], np.int32) for w in words]
    return ws, np.array(verdad + [SP], np.uint8), off
