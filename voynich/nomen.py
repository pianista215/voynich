"""Hipótesis NOMENCLÁTOR (E105, 2026-12-26): el cifrado diplomático italiano de 1400-1450 (Milán, Venecia, Florencia, Papado).
Palabras-código para las palabras más frecuentes (et, in, de, quod...) + el resto DELETREADO con una sustitución homofónica.
Nunca probado antes en el proyecto: todos los ataques trataban cada palabra o como letras o como un código entero.

En el Voynich: las T palabras más frecuentes (daiin, ol, chedy, aiin...) = palabras-código (1 símbolo cada una); las demás se
deletrean por grupos de glifos (tokenización). Solver: voynich/cpu/nomen.cpp (salida de longitud variable, delta exacta).
"""
from __future__ import annotations

import ctypes
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

from . import langmodel
from .pareja import compila, lang_model, leg as _leg  # noqa: F401

ROOT = Path(__file__).resolve().parent.parent
NL = langmodel.NL
_LIB = None


def lib():
    global _LIB
    if _LIB is None:
        _LIB = compila("nomen")
        i, v, f = ctypes.c_int, ctypes.c_void_p, ctypes.c_float
        _LIB.nomen_sa.restype = ctypes.c_double
        _LIB.nomen_sa.argtypes = [i, v, i, v, i, v, v, v, v, v, ctypes.c_long, f, f, f, ctypes.c_uint]
    return _LIB


def diccionario(lang: str, M: int = 300, maxlen: int = 10, parte: str = "train"):
    """Las M palabras más frecuentes del corpus (90 % de entrenamiento), como letras 0..23, con su frecuencia."""
    words = (ROOT / "data" / "lang" / lang / "corpus.txt").read_text().split()
    words = words[: int(len(words) * 0.9)] if parte == "train" else words
    c = Counter(w for w in words if 0 < len(langmodel.to_ids(w)) <= maxlen)
    top = c.most_common(M)
    ws = [langmodel.to_ids(w).astype(np.uint8) for w, _ in top]
    doff = np.zeros(len(ws) + 1, np.int32); doff[1:] = np.cumsum([len(w) for w in ws])
    dlet = np.ascontiguousarray(np.concatenate(ws), np.uint8)
    fr = np.array([n for _, n in top], float)
    return dict(words=[w for w, _ in top], doff=doff, dlet=dlet, freq=fr)


def texto(seq, isw, key, D) -> str:
    out = []
    for s in seq:
        if s < 0:
            out.append("·")
        elif isw[s]:
            out.append("[" + D["words"][key[s]] + "]")
        else:
            out.append(langmodel.ALPHABET[key[s]])
    return "".join(out)


def llano(seq, isw, key, D) -> np.ndarray:
    """Texto llano continuo (letras), 255 en los ilegibles."""
    out = []
    for s in seq:
        if s < 0:
            out.append(255)
        elif isw[s]:
            out.extend(D["dlet"][D["doff"][key[s]]:D["doff"][key[s] + 1]])
        else:
            out.append(key[s])
    return np.array(out, np.int64)


def legibilidad(seq, isw, key, D, lm) -> float:
    t = llano(seq, isw, key, D)
    w = np.lib.stride_tricks.sliding_window_view(t, 4)
    w = w[(w < NL).all(1)]
    if not len(w):
        return float("nan")
    q = lm["quad"][((w[:, 0] * NL + w[:, 1]) * NL + w[:, 2]) * NL + w[:, 3]].mean()
    return float(langmodel.legibility(q, lm))


def solve(seq, isw, D, lm, iters=3_000_000, restarts=8, threads=8, T0=20.0, T1=0.5, klw=1.0, seed=0, alfa=0.5):
    seq = np.ascontiguousarray(seq, np.int32); isw = np.ascontiguousarray(isw, np.int32)
    nsym = len(isw); nd = len(D["words"])
    dcum = np.ascontiguousarray(np.cumsum(D["freq"] ** alfa), np.float32)
    m = (seq >= 0).sum() / max(nsym, 1) / 190                         # mismas escalas que pareja.solve
    T0, T1 = max(T0 * m, 6.0), max(T1 * m, 0.3)
    u = lm["u"].astype(float); u /= u.sum()
    L = lib()

    def one(r):
        rng = np.random.default_rng([seed, r])
        key = np.where(isw == 1, rng.choice(nd, nsym, p=(D["freq"] ** alfa) / (D["freq"] ** alfa).sum()),
                       rng.choice(NL, nsym, p=u)).astype(np.int32)
        sc = L.nomen_sa(len(seq), seq.ctypes.data, nsym, isw.ctypes.data, nd, D["doff"].ctypes.data, D["dlet"].ctypes.data,
                        dcum.ctypes.data, lm["cond"].ctypes.data, key.ctypes.data, iters, T0, T1, klw, int(rng.integers(1, 2**31)))
        return sc, key
    with ThreadPoolExecutor(threads) as ex:
        return sorted(ex.map(one, range(restarts)), key=lambda x: -x[0])


def acuerdo(seq, isw, res, top=4) -> float:
    """Acuerdo con la mejor clave, SOLO en los tokens de letras (las palabras-código cambian entre arranques aunque el deletreo
    sea correcto), y el MÁXIMO entre los demás arranques (control realista E105: a veces solo uno o dos arranques la encuentran)."""
    s = np.asarray(seq); s = s[s >= 0]
    s = s[np.asarray(isw)[s] == 0]
    if not len(s):
        return float("nan")
    return float(max((res[0][1][s] == k[s]).mean() for _, k in res[1:top]))


# ------------------------------------------------------------------ control positivo
def cifra(words, rng, K=60, nhom_cod=1.6, nlet=45, D=None):
    """words: palabras llanas (texto no visto). Las K más frecuentes del DICCIONARIO (si están) van como palabras-código, con
    ~nhom_cod homófonos de media (más para las más frecuentes); el resto se deletrea con nlet símbolos homofónicos."""
    top = D["words"][:K]
    fr = Counter(words)
    nh = np.maximum(1, np.round(nhom_cod * K * np.array([fr[w] + 1 for w in top]) / sum(fr[w] + 1 for w in top) * 0.999 + 0.5)).astype(int)
    nh = np.minimum(nh, 4)
    cod_sym, verdad, isw = {}, [], []
    for j, w in enumerate(top):
        cod_sym[w] = list(range(len(verdad), len(verdad) + nh[j]))
        verdad += [j] * nh[j]; isw += [1] * nh[j]
    lf = np.bincount(np.concatenate([langmodel.to_ids(w) for w in words if w not in cod_sym]), minlength=NL) + 1.0
    n = np.ones(NL, int)
    for _ in range(nlet - NL):
        n[np.argmax(lf / n)] += 1
    let_sym = []
    for a in range(NL):
        let_sym.append(list(range(len(verdad), len(verdad) + n[a]))); verdad += [a] * n[a]; isw += [0] * n[a]
    seq = []
    for w in words:
        if w in cod_sym:
            seq.append(int(rng.choice(cod_sym[w])))
        else:
            for a in langmodel.to_ids(w):
                seq.append(int(rng.choice(let_sym[a])))
    return np.array(seq, np.int32), np.array(isw, np.int32), np.array(verdad, np.int32)


def control(lang="la", nword=8000, K=60, nlet=45, seed=1, M=300, **kw) -> dict:
    lm = lang_model(lang)
    D = diccionario(lang, M=M)
    words = (ROOT / "data" / "lang" / lang / "corpus.txt").read_text().split()
    test = [w for w in words[int(len(words) * 0.9):] if len(langmodel.to_ids(w))][:nword]
    rng = np.random.default_rng(seed)
    seq, isw, verdad = cifra(test, rng, K=K, nlet=nlet, D=D)
    res = solve(seq, isw, D, lm, seed=seed, **kw)
    k = res[0][1]
    s = seq[seq >= 0]
    ok = (k[s] == verdad[s])
    return {"tokens": len(seq), "simbolos": len(isw), "acierto": float(ok.mean()),
            "acierto_letras": float(ok[isw[s] == 0].mean()), "acierto_codigos": float(ok[isw[s] == 1].mean()),
            "acuerdo": acuerdo(seq, isw, res), "leg": legibilidad(seq, isw, k, D, lm),
            "texto": texto(seq[:150], isw, k, D), "verdad": texto(seq[:150], isw, verdad, D)}


# ------------------------------------------------------------------ Voynich
def construye(lines, T=60, esquema="glyph", min_count=10, direccion="fwd"):
    """lines: líneas (listas de palabras EVA; None = ilegible). Las T palabras más frecuentes = palabras-código; el resto se
    deletrea con tokenize(esquema). Devuelve seq, isw, vocab, ws (tokens por palabra, para el control de palabras barajadas)."""
    from .tokenize import tokenize
    flat = [w for ln in lines for w in ln]
    cw = Counter(w for w in flat if w)
    cod = [w for w, _ in cw.most_common(T)]
    toks = []
    for w in flat:
        if not w:
            toks.append([None])
        elif w in cod:
            toks.append([("W", w)])
        else:
            t = [("L", x) for x in tokenize(w, esquema)]
            toks.append(t[::-1] if direccion == "wordrev" else t)
    if direccion == "rev":
        toks = [t[::-1] for t in toks][::-1]
    cl = Counter(t for x in toks for t in x if t and t[0] == "L")
    vocab = [("W", w) for w in cod] + [t for t, c in cl.most_common() if c >= min_count]
    idx = {t: i for i, t in enumerate(vocab)}
    ws = [np.array([idx.get(t, -1) for t in x], np.int32) for x in toks]
    seq = np.concatenate(ws).astype(np.int32)
    isw = np.array([1 if t[0] == "W" else 0 for t in vocab], np.int32)
    return seq, isw, vocab, ws


def controles(seq, ws, kind, seed):
    from .pareja import control_seq
    return control_seq(seq, ws, kind, seed)


def control_real(lang="la", nword=8000, Kverdad=30, T=60, nlet=45, seed=1, M=300, **kw) -> dict:
    """Control REALISTA: el cifrado conserva las fronteras de palabra y el atacante NO sabe qué palabras son códigos: toma las
    T palabras cifradas más frecuentes (con Kverdad códigos verdaderos, algunas serán palabras deletreadas y viceversa)."""
    lm = lang_model(lang)
    D = diccionario(lang, M=M)
    words = (ROOT / "data" / "lang" / lang / "corpus.txt").read_text().split()
    test = [w for w in words[int(len(words) * 0.9):] if len(langmodel.to_ids(w))][:nword]
    rng = np.random.default_rng(seed)
    seq0, isw0, verdad0 = cifra(test, rng, K=Kverdad, nlet=nlet, D=D)
    # volver a trocear en palabras (cifra() emite un símbolo por código o uno por letra, en orden)
    ws, i = [], 0
    cod = set(D["words"][:Kverdad])
    for w in test:
        k = 1 if w in cod else len(langmodel.to_ids(w))
        ws.append((w, tuple(seq0[i:i + k]))); i += k
    cnt = Counter(t for _, t in ws)
    top = [t for t, _ in cnt.most_common(T)]
    tid = {t: j for j, t in enumerate(top)}
    nlet_sym = len(isw0)
    dpos = {w: j for j, w in enumerate(D["words"])}
    seq, verdad_tok, es_letra = [], [], []
    for w, t in ws:
        if t in tid:
            seq.append(nlet_sym + tid[t]); verdad_tok.append(dpos.get(w, -1)); es_letra.append(False)
        else:
            for s in t:
                seq.append(s); verdad_tok.append(verdad0[s]); es_letra.append(True)
    isw = np.r_[isw0 * 0, np.ones(len(top), np.int32)].astype(np.int32)   # los símbolos de código verdaderos que no salen en el top
    seq = np.array(seq, np.int32); verdad_tok = np.array(verdad_tok); es_letra = np.array(es_letra)
    # símbolos de código verdaderos fuera del top: quedan como "letra" (isw 0) y su verdad no se puntúa
    usados = np.zeros(len(isw), bool); usados[seq] = True
    res = solve(seq, isw, D, lm, seed=seed, **kw)
    k = res[0][1]
    pred = k[seq]
    let_ok = (pred == verdad_tok)[es_letra & (isw0[np.minimum(seq, nlet_sym - 1)] == 0) & (seq < nlet_sym)]
    cod_m = ~es_letra & (verdad_tok >= 0)
    return {"tokens": len(seq), "codigos_verdaderos_en_top": int(sum(1 for t in top if len(t) == 1 and isw0[t[0]] == 1)),
            "acierto_letras": float(let_ok.mean()), "acierto_codigos": float((pred == verdad_tok)[cod_m].mean()) if cod_m.any() else None,
            "acuerdo": acuerdo(seq, isw, res), "leg": legibilidad(seq, isw, k, D, lm), "texto": texto(seq[:150], isw, k, D)}
