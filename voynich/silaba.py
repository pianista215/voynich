"""Sílabas de las lenguas candidatas y troceo de las palabras del Voynich en PARTES (idea "sílaba por partes", 2026-12-27).

Silabeo (independiente de la lengua, sobre el alfabeto de 24 letras del proyecto, i=j, u=v):
  - núcleo = vocal (a e i o u y) o diptongo de la lista de la lengua; dos vocales que no forman diptongo = dos núcleos;
  - `qu` + vocal: la u va con el ataque;
  - consonantes entre núcleos: ataque máximo con los grupos que aparecen a principio de palabra en el corpus (≥ 0,02 %); el resto, coda.
Cada sílaba = (ataque, núcleo, coda); la rima = núcleo + coda.
"""
from __future__ import annotations

import re
from collections import Counter
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VOC = set("aeiouy")
DIPT = {
    "la": {"ae", "oe", "au"},
    "la_rit": {"ae", "oe", "au"},
    "it": {"ie", "uo", "ai", "ei", "oi", "au", "ui"},
    "fr": {"ai", "ei", "oi", "au", "eu", "ou", "ie", "ue"},
}
DIPT_DEF = {"ai", "ei", "oi", "au", "eu", "ou", "ie", "ue", "uo", "ae", "oe"}


def palabras(lang: str, parte: str = "train"):
    w = (ROOT / "data" / "lang" / lang / "corpus.txt").read_text().split()
    n = int(len(w) * 0.9)
    return w[:n] if parte == "train" else w[n:]


@lru_cache(None)
def ataques_legales(lang: str, umbral: float = 2e-4) -> frozenset:
    c = Counter()
    ws = palabras(lang)
    for w in ws:
        m = re.match(r"^(qu|[^aeiouy]*)", w)
        c[m.group(1)] += 1
    tot = sum(c.values())
    return frozenset(o for o, k in c.items() if k / tot >= umbral)


def silabea(w: str, lang: str, modo: str = "ataque"):
    """[(ataque, núcleo, coda)] de una palabra (letras del alfabeto del proyecto). modo="ataque": ataque máximo legal;
    modo="coda": coda máxima (solo la última consonante pasa a la sílaba siguiente) — para probar un silabeo distinto del supuesto."""
    leg = ataques_legales(lang)
    dip = DIPT.get(lang, DIPT_DEF)
    # trozos: consonantes / vocales, con qu como consonante
    trozos = re.findall(r"qu(?=[aeiouy])|[^aeiouy]+|[aeiouy]+", w)
    # partir grupos de vocales en núcleos
    toks = []                      # ('C', s) o ('V', s)
    for t in trozos:
        if t[0] in VOC and not t.startswith("qu"):
            i = 0
            while i < len(t):
                if i + 1 < len(t) and t[i:i + 2] in dip:
                    toks.append(("V", t[i:i + 2])); i += 2
                else:
                    toks.append(("V", t[i])); i += 1
        else:
            if toks and toks[-1][0] == "C":
                toks[-1] = ("C", toks[-1][1] + t)
            else:
                toks.append(("C", t))
    nuc = [i for i, (k, _) in enumerate(toks) if k == "V"]
    if not nuc:
        return [("", "", w)] if w else []
    sil = []
    for j, i in enumerate(nuc):
        sil.append(["", toks[i][1], ""])
    # consonantes iniciales
    if nuc[0] > 0:
        sil[0][0] = toks[0][1]
    # finales
    if nuc[-1] < len(toks) - 1:
        sil[-1][2] = toks[-1][1]
    # entre núcleos
    for j in range(len(nuc) - 1):
        a, b = nuc[j], nuc[j + 1]
        if b - a == 1:
            continue
        cons = toks[a + 1][1]
        corte = len(cons)
        if modo == "coda":
            corte = len(cons) - 1
        for k in (range(len(cons) + 1) if modo == "ataque" else ()):           # ataque máximo legal (el sufijo más largo que es ataque)
            if cons[k:] in leg:
                corte = k
                break
        sil[j][2] = cons[:corte]
        sil[j + 1][0] = cons[corte:]
    return [tuple(s) for s in sil]


def silabas_texto(lang: str, parte: str = "train", nmax: int | None = None, modo: str = "ataque"):
    """Lista de sílabas (ataque, núcleo, coda) del corpus, sin espacios (texto continuo) y lista de fronteras de palabra."""
    out, fin = [], []
    for w in palabras(lang, parte):
        s = silabea(w, lang, modo)
        out.extend(s)
        fin.extend([0] * (len(s) - 1) + [1] if s else [])
        if nmax and len(out) >= nmax:
            break
    return out, fin


# ---------------------------------------------------------------- Voynich: troceo en partes por glifos (sin partir ch/sh)
BANCO = re.compile(r"cth|ckh|cph|cfh|ch|sh|.")
CABEZA = ("qo", "q", "o", "y", "d", "s", "l", "ol", "al")
RIMA = re.compile(r"^(.*?)(e*[oa]?i*d?[ylrnmsog]?)$")


def partes_voynich(w: str):
    """(cabeza, cuerpo, rima): cabeza = prefijo (qo-, o-, y-, d-, s-, l-, ol-, al-) si deja cuerpo; rima = vocales + final;
    cuerpo = lo de en medio (horcas, bancos). Cualquiera puede ser ''."""
    pre, rima = RIMA.match(w).groups()
    cab = ""
    for c in sorted(CABEZA, key=len, reverse=True):
        if pre.startswith(c) and len(pre) > len(c):
            resto = pre[len(c):]
            # no partir 'sh' ni 'ch'
            if c == "s" and resto.startswith("h"):
                continue
            cab, pre = c, resto
            break
    return cab, pre, rima


# ================================================================ solver (voynich/cpu/silaba.cpp)
import ctypes  # noqa: E402
from concurrent.futures import ThreadPoolExecutor  # noqa: E402

import numpy as np  # noqa: E402

from . import langmodel  # noqa: E402
from .pareja import compila, lang_model  # noqa: E402

NL = langmodel.NL
_LIB = None
CLASES = {"ar": ("ataque", "rima"), "anc": ("ataque", "nucleo", "coda")}


def lib():
    global _LIB
    if _LIB is None:
        _LIB = compila("silaba")
        i, v, f = ctypes.c_int, ctypes.c_void_p, ctypes.c_float
        _LIB.silaba_sa.restype = ctypes.c_double
        _LIB.silaba_sa.argtypes = [i, v, i, v, i, v, v, v, v, v, v, ctypes.c_long, f, f, f, ctypes.c_uint]
    return _LIB


def unidades_texto(sil, esquema="ar"):
    """Sílabas -> secuencia de (clase, cadena)."""
    out = []
    for a, n, c in sil:
        if esquema == "ar":
            out += [(0, a), (1, n + c)]
        else:
            out += [(0, a), (1, n), (2, c)]
    return out


def inventario(lang, esquema="ar", cobertura=0.995, maxu=160):
    """Unidades de cada clase (del 90 % de entrenamiento) que cubren `cobertura`; siempre incluye la cadena vacía si aparece."""
    sil, _ = silabas_texto(lang, "train")
    u = unidades_texto(sil, esquema)
    ncls = len(CLASES[esquema])
    inv = []
    for c in range(ncls):
        cnt = Counter(x for k, x in u if k == c)
        tot = sum(cnt.values()); acc = 0; lst = []
        for x, k in cnt.most_common():
            if acc / tot >= cobertura or len(lst) >= maxu:
                break
            if all(ch in langmodel.ALPHABET for ch in x):
                lst.append((x, k)); acc += k
        inv.append(lst)
    # empaquetar
    units, cls_u, freq = [], [], []
    cbeg = [0]
    for c, lst in enumerate(inv):
        for x, k in lst:
            units.append(x); cls_u.append(c); freq.append(k)
        cbeg.append(len(units))
    doff = np.zeros(len(units) + 1, np.int32)
    doff[1:] = np.cumsum([len(x) for x in units])
    dlet = np.ascontiguousarray(np.concatenate([langmodel.to_ids(x) for x in units if x] or [np.zeros(0)]).astype(np.uint8))
    return dict(units=units, cls=np.array(cls_u, np.int32), cbeg=np.array(cbeg, np.int32), doff=doff, dlet=dlet,
                freq=np.array(freq, float), idx={(c, x): i for i, (c, x) in enumerate(zip(cls_u, units))})


def inventario_de(unid, esquema="ar"):
    """Inventario construido con TODAS las unidades de una secuencia (para cifrar con un silabeo distinto)."""
    ncls = len(CLASES[esquema])
    units, cls_u, freq, cbeg = [], [], [], [0]
    cnt = Counter(unid)
    for c in range(ncls):
        for (k, x), n in cnt.most_common():
            if k == c and all(ch in langmodel.ALPHABET for ch in x):
                units.append(x); cls_u.append(c); freq.append(n)
        cbeg.append(len(units))
    doff = np.zeros(len(units) + 1, np.int32); doff[1:] = np.cumsum([len(x) for x in units])
    dlet = np.ascontiguousarray(np.concatenate([langmodel.to_ids(x) for x in units if x]).astype(np.uint8))
    return dict(units=units, cls=np.array(cls_u, np.int32), cbeg=np.array(cbeg, np.int32), doff=doff, dlet=dlet,
                freq=np.array(freq, float), idx={(c, x): i for i, (c, x) in enumerate(zip(cls_u, units))})


def texto(seq, key, inv, sep="") -> str:
    return sep.join("·" if s < 0 else inv["units"][key[s]] for s in seq)


def llano(seq, key, inv):
    out = []
    for s in seq:
        if s < 0:
            out.append(255)
        else:
            u = key[s]
            out.extend(inv["dlet"][inv["doff"][u]:inv["doff"][u + 1]])
    return np.array(out, np.int64)


def legibilidad(seq, key, inv, lm) -> float:
    t = llano(seq, key, inv)
    w = np.lib.stride_tricks.sliding_window_view(t, 4)
    w = w[(w < NL).all(1)]
    if not len(w):
        return float("nan")
    q = lm["quad"][((w[:, 0] * NL + w[:, 1]) * NL + w[:, 2]) * NL + w[:, 3]].mean()
    return float(langmodel.legibility(q, lm))


def solve(seq, cls, inv, lm, iters=3_000_000, restarts=8, threads=8, T0=20.0, T1=0.5, klw=1.0, seed=0, alfa=0.5):
    """cls[s] = clase de cada símbolo. Devuelve [(puntuación, clave)] de mejor a peor; clave[s] = unidad global."""
    seq = np.ascontiguousarray(seq, np.int32); cls = np.ascontiguousarray(cls, np.int32)
    nsym = len(cls); ncls = len(inv["cbeg"]) - 1
    w = inv["freq"] ** alfa
    ucum = np.ascontiguousarray(np.cumsum(w), np.float32)
    m = (seq >= 0).sum() / max(nsym, 1) / 190
    T0, T1 = max(T0 * m, 6.0), max(T1 * m, 0.3)
    L = lib()

    def one(r):
        rng = np.random.default_rng([seed, r])
        key = np.zeros(nsym, np.int32)
        for s in range(nsym):
            a, b = inv["cbeg"][cls[s]], inv["cbeg"][cls[s] + 1]
            p = w[a:b] / w[a:b].sum()
            key[s] = a + rng.choice(b - a, p=p)
        sc = L.silaba_sa(len(seq), seq.ctypes.data, nsym, cls.ctypes.data, ncls, inv["cbeg"].ctypes.data, inv["doff"].ctypes.data,
                         inv["dlet"].ctypes.data, ucum.ctypes.data, lm["cond"].ctypes.data, key.ctypes.data, iters, T0, T1, klw,
                         int(rng.integers(1, 2**31)))
        return sc, key
    with ThreadPoolExecutor(threads) as ex:
        return sorted(ex.map(one, range(restarts)), key=lambda x: -x[0])


def acuerdo(seq, res, inv, top=4) -> float:
    """Acuerdo (por TEXTO de la unidad, no por índice) de la mejor clave con el mejor de los demás arranques."""
    s = np.asarray(seq); s = s[s >= 0]
    U = np.array(inv["units"], object)
    return float(max((U[res[0][1][s]] == U[k[s]]).mean() for _, k in res[1:top]))


# ---------------------------------------------------------------- control positivo
def cifra(unid, inv, rng, nsim=(250, 120), err=0.0, min_count=1):
    """unid: [(clase, cadena)] verdaderos. Cada unidad recibe homófonos (∝ frecuencia^0,6, total nsim[clase]); cada aparición elige
    uno con pesos de Dirichlet(1). err: fracción de símbolos cambiados por otro al azar de su clase (errores de lectura).
    Después el atacante solo ve los símbolos con ≥ min_count apariciones (el resto, -1). Devuelve seq, cls, verdad (unidad global)."""
    ncls = len(inv["cbeg"]) - 1
    cnt = Counter(unid)
    sym_of, cls, verdad = {}, [], []
    for c in range(ncls):
        us = [x for (k, x) in cnt if k == c and (c, x) in inv["idx"]]
        fr = np.array([cnt[(c, x)] for x in us], float)
        n = np.maximum(1, np.floor(nsim[c] * fr ** 0.6 / (fr ** 0.6).sum())).astype(int)
        for x, k in zip(us, n):
            ids = list(range(len(cls), len(cls) + k))
            sym_of[(c, x)] = (ids, rng.dirichlet(np.ones(k)))
            cls += [c] * k; verdad += [inv["idx"][(c, x)]] * k
    por_clase = [[s for s in range(len(cls)) if cls[s] == c] for c in range(ncls)]
    seq = []
    for c, x in unid:
        if (c, x) not in sym_of:
            seq.append(-1); continue
        ids, p = sym_of[(c, x)]
        s = int(rng.choice(ids, p=p))
        if err and rng.random() < err:
            s = int(rng.choice(por_clase[c]))
        seq.append(s)
    seq = np.array(seq, np.int32); cls = np.array(cls, np.int32); verdad = np.array(verdad, np.int32)
    if min_count > 1:
        f = np.bincount(seq[seq >= 0], minlength=len(cls))
        seq = np.where((seq >= 0) & (f[np.maximum(seq, 0)] >= min_count), seq, -1).astype(np.int32)
    return seq, cls, verdad


def control(lang="la", nsil=30000, esquema="ar", nsim=(250, 120), err=0.0, min_count=1, seed=1, modo="ataque", **kw) -> dict:
    lm = lang_model(lang)
    inv = inventario(lang, esquema)
    sil, _ = silabas_texto(lang, "test", nmax=nsil, modo=modo)
    unid = unidades_texto(sil[:nsil], esquema)
    rng = np.random.default_rng(seed)
    if modo != "ataque":      # el cifrado usa OTRO silabeo: sus unidades no están en el inventario -> se añaden (el atacante no lo sabe)
        inv_c = inventario_de(unid, esquema)
    else:
        inv_c = inv
    seq, cls, verdad_c = cifra(unid, inv_c, rng, nsim=nsim, err=err, min_count=min_count)
    U_c = np.array(inv_c["units"], object)
    verdad = np.array([inv["idx"].get((int(cls[s]), U_c[v]), -1) for s, v in enumerate(verdad_c)], np.int32)
    res = solve(seq, cls, inv, lm, seed=seed, **kw)
    k = res[0][1]
    U = np.array(inv["units"] + [None], object)
    s = seq[seq >= 0]
    ok = U[k[s]] == U[verdad[s]]
    porc = {CLASES[esquema][c]: float(ok[cls[s] == c].mean()) for c in range(len(inv["cbeg"]) - 1)}
    import difflib
    a_txt = texto(seq[:6000], k, inv).replace("·", ""); v_txt = texto(seq[:6000], verdad_c, inv_c).replace("·", "")
    letras = difflib.SequenceMatcher(None, a_txt, v_txt, autojunk=False).ratio()
    return {"tokens": int(len(seq)), "simbolos": int(len(cls)), "visibles": float((seq >= 0).mean()), "acierto": float(ok.mean()),
            "acierto_letras": float(letras),
            "por_clase": porc, "acuerdo": acuerdo(seq, res, inv), "leg": legibilidad(seq, k, inv, lm),
            "leg_verdad": legibilidad(seq, verdad_c, inv_c, lm), "punt": res[0][0],
            "texto": texto(seq[:120], k, inv), "verdad": texto(seq[:120], verdad_c, inv_c)}


# ---------------------------------------------------------------- Voynich
def construye(lines, cabeza=True, min_count=5):
    """Cada palabra -> [principio, rima]: principio = cabeza|cuerpo (o solo cuerpo si cabeza=False, la cabeza se ignora),
    clase 0 (→ ataque); rima, clase 1 (→ rima de sílaba). Símbolos con ≥ min_count apariciones; el resto, -1.
    Devuelve seq, cls, vocab [(clase, texto)], ws (símbolos por palabra, para el control de palabras barajadas)."""
    toks = []
    for ln in lines:
        for w in ln:
            if not w:
                toks.append(None); continue
            c, b, r = partes_voynich(w)
            toks.append(((0, (c + "|" + b) if cabeza else b), (1, r)))
    cnt = Counter(t for x in toks if x for t in x)
    vocab = [t for t, k in cnt.most_common() if k >= min_count]
    idx = {t: i for i, t in enumerate(vocab)}
    ws = [np.array([-1], np.int32) if x is None else np.array([idx.get(t, -1) for t in x], np.int32) for x in toks]
    seq = np.concatenate(ws).astype(np.int32)
    cls = np.array([t[0] for t in vocab], np.int32)
    return seq, cls, vocab, ws


# ---------------------------------------------------------------- criterio independiente (E114): palabras largas reales
_LEX = {}


def largas_por_1000(t: str, lang: str, Lmin: int = 6) -> float:
    """Palabras DISTINTAS del vocabulario de la lengua (≥ 2 apariciones en el 90 % de entrenamiento) de ≥ Lmin letras que aparecen
    como subcadena del texto llano, por 1000 letras. Referencias E114: lengua real 35-70, galimatías de 4-gramas 13-25, descifrados
    del Voynich hasta hoy ≈ 1 (igual que sus controles)."""
    if lang not in _LEX:
        w = (ROOT / "data" / "lang" / lang / "corpus.txt").read_text().split()
        c = Counter(w[: int(len(w) * 0.9)])
        _LEX[lang] = {L: {x for x, k in c.items() if k >= 2 and len(x) == L} for L in range(Lmin, 13)}
    t = "".join(ch for ch in t if ch.isalpha())
    n = sum(len({t[i:i + L] for i in range(len(t) - L + 1)} & s) for L, s in _LEX[lang].items())
    return 1000 * n / max(len(t), 1)
