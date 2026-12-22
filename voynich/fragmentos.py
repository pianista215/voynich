"""E91 · Búsqueda de FRASES CONOCIDAS tolerante a ABREVIATURAS, en TODO el texto (usuario 2026-12-22).

Idea (usuario): "abreviaría algo, no todo". En CoMMA (manuscritos reales de 1401-1500, data/raw/corpus_comma) el 30-34 % de las
palabras latinas y el 9 % de las francesas llevan alguna abreviatura; las más comunes son siempre las mismas (⁊, ẽ, ĩ, ꝙ, nõ, cũ,
ꝑ, uł, q̃, suꝑ, eiꝰ, autẽ, sũt, dñs…). E88 exigía la frase ENTERA letra a letra y solo en comienzos de párrafo: una palabra abreviada
la rompía. Aquí:
  1. Cada frase de la biblioteca (config/fragmentos.yaml + config/formulas_arranque.yaml) se corta en PIEZAS de <= 6 palabras.
  2. Cada palabra va ENTERA o ABREVIADA (reglas fijas de abajo, no inventadas por pieza): se prueban TODAS las combinaciones
     (<= 2^6) y dos tratamientos de la raya de nasal/suspensión: signo propio ('~') o perdida (no se cifra).
     Los signos que sustituyen sílabas o palabras (⁊ ꝯ ꝰ ꝵ ꝑ ꝓ ꝙ ł) son siempre un símbolo propio.
  3. Encaje por ESTRUCTURA (sin clave, como E88): dentro de la ventana, cada signo del Voynich que se repite debe caer sobre el
     mismo símbolo de la frase que su aparición anterior. 'homo': solo eso (un símbolo puede tener varios signos). 'mono': además,
     un símbolo repetido de la frase debe caer sobre el mismo signo. Fallos tolerados K = 0..3 (erratas, abreviaturas no previstas).
     fuerza = repeticiones que la frase obliga y se cumplen.
  4. En TODAS las posiciones de cada página (párrafos seguidos dentro de la página; nunca entre páginas: decisión 14).
  5. Azar: la MISMA búsqueda con trozos al azar del corpus de la misma lengua (mismo nº de palabras, largo parecido, mismas reglas
     de abreviatura). p = posición de la pieza entre esos trozos. Se informa de cuántas piezas salen con p mínimo frente a las esperadas.
No cubre: un signo = varias letras (salvo lo que absorba la agrupación verbose/apr_todo), nulos intercalados, clave que cambia dentro de
la frase, otra grafía de la frase (otra traducción u orden de palabras).
"""
from __future__ import annotations

import ctypes
import itertools
import re
from pathlib import Path

import numpy as np
import yaml

from . import langmodel, ocultos, pareja
from .tokenize import tokenize

ROOT = Path(__file__).resolve().parent.parent
_LIB = None

# ---------------------------------------------------------------- abreviaturas (Cappelli; comprobadas con CoMMA, ver E91)
# '~' = raya de nasal o de suspensión; el resto, signos que valen por una sílaba o palabra.
LEX_LA = {
    "et": "⁊", "est": "e~", "in": "i~", "non": "no~", "cum": "cu~", "quod": "ꝙ", "per": "ꝑ", "pro": "ꝓ", "uel": "uł", "que": "q~",
    "super": "suꝑ", "eius": "eiꝰ", "huius": "huiꝰ", "autem": "aute~", "sunt": "su~t", "quando": "q~n", "hoc": "h~", "tamen": "t~n",
    "quam": "qua~", "quia": "q~", "enim": "eni~", "esse": "e~e", "omnes": "om~s", "omnia": "oi~a", "omnis": "oi~s", "ipse": "ip~e",
    "sicut": "sic~", "secundum": "s~m", "nunc": "nu~c", "tunc": "tu~c", "hec": "h~", "quoniam": "q~m", "nobis": "nob~", "uobis": "uob~",
    "dominus": "dn~s", "domini": "dn~i", "domino": "dn~o", "dominum": "dn~m", "domine": "dn~e",
    "deus": "d~s", "dei": "d~i", "deo": "d~o", "deum": "d~m", "iesus": "ih~s", "iesu": "ih~u", "ihesus": "ih~s", "ihesu": "ih~u",
    "christus": "xp~s", "christi": "xp~i", "christo": "xp~o", "christum": "xp~m",
    "sanctus": "sc~s", "sancti": "sc~i", "sancta": "sc~a", "sancte": "sc~e", "sanctum": "sc~m", "spiritus": "sp~s", "spiritu": "sp~u",
    "gratia": "gr~a", "gloria": "gl~a", "noster": "nr~", "nostri": "nr~i", "nostrum": "nr~m", "nostra": "nr~a", "nostre": "nr~e",
    "nostris": "nr~is", "nomine": "noi~e", "nomen": "nom~", "misericordia": "mi~a", "ecclesia": "ecc~a", "pater": "p~r", "patris": "p~ris",
    "mater": "m~r", "omnipotens": "oip~s", "anno": "a~o", "item": "it~", "recipe": "℞",
}
# conjunción y palabras de una sílaba de las lenguas vulgares (las que CoMMA muestra abreviadas en francés y las equivalentes)
LEX_VULG = {
    "fr": {"et": "⁊", "que": "q~", "qui": "q~", "pour": "ꝓ", "par": "ꝑ", "nostre": "nr~e", "seigneur": "s~r", "comme": "ꝯme"},
    "oc": {"et": "⁊", "e": "⁊", "que": "q~", "per": "ꝑ", "nostre": "nr~e"},
    "ca": {"e": "⁊", "et": "⁊", "que": "q~", "per": "ꝑ", "nostre": "nr~e", "senyor": "s~r"},
    "it": {"e": "⁊", "et": "⁊", "che": "c~", "per": "ꝑ", "nostro": "nr~o", "signore": "s~re"},
    "osp_xv": {"e": "⁊", "y": "⁊", "que": "q~", "por": "ꝑ", "nuestro": "nr~o", "sennor": "s~or", "christo": "xp~o"},
    "osp_med": {"e": "⁊", "et": "⁊", "que": "q~", "por": "ꝑ", "nuestro": "nr~o", "sennor": "s~or"},
    "gl_pt_xv": {"e": "⁊", "que": "q~", "por": "ꝑ", "nosso": "n~o", "senhor": "s~or"},
    "gp": {"e": "⁊", "que": "q~", "por": "ꝑ"},
    "enm": {"and": "⁊", "that": "th~", "the": "th~"},
}
VOCAL = set("aeiouy")
CONSON = set("bcdfghklpqrstwxz")  # m/n no: "comm-", "ann-" no llevan raya


def abrevia(w: str, lang: str) -> str:
    """Forma abreviada de una palabra (todas las reglas que le tocan), o la misma si no tiene."""
    lex = LEX_LA if lang.startswith("la") else LEX_VULG.get(lang, {})
    if w in lex:
        return lex[w]
    s = w
    if lang.startswith("la"):
        if len(s) > 4 and s.endswith("rum"):
            s = s[:-3] + "ꝵ"
        elif len(s) > 4 and s.endswith("que") and s != "quoque":
            s = s[:-3] + "q~"
        elif len(s) > 3 and s.endswith("us"):
            s = s[:-2] + "ꝰ"
    if len(s) > 4:
        for pre, sg in (("con", "ꝯ"), ("com", "ꝯ"), ("per", "ꝑ"), ("pro", "ꝓ")):
            if s.startswith(pre) and s[3] not in "~":
                s = sg + s[3:]
                break
    # nasal: m/n delante de consonante, o m final, se pierde y deja la raya (cũ, sũt, autẽ, dolorẽ)
    t = []
    for i, c in enumerate(s):
        nxt = s[i + 1] if i + 1 < len(s) else ""
        if c in "mn" and i > 0 and s[i - 1] in VOCAL and ((nxt and nxt in CONSON)
                                                          or (c == "m" and not nxt)):
            t.append("~")
        else:
            t.append(c)
    return "".join(t)


def variantes(words: list, lang: str) -> list:
    """Todas las formas de la pieza: cada palabra entera o abreviada × raya como signo o perdida. Lista de str sin repetir."""
    alts = [(w,) if abrevia(w, lang) == w else (w, abrevia(w, lang)) for w in words]
    out = set()
    for comb in itertools.product(*alts):
        s = "".join(comb)
        out.add(s)
        out.add(s.replace("~", ""))
    return sorted(x for x in out if len(x) >= 8)


# ---------------------------------------------------------------- biblioteca y piezas
LENGUA_FORMULAS = {"la": "la", "it": "it", "osp_xv": "osp_xv", "ca": "ca", "fr": "fr", "gl_pt_xv": "gl_pt_xv", "oc": "oc"}


def norma(t: str) -> list:
    return langmodel.normalize_words(t)


def biblioteca() -> list:
    """[(id, lengua, palabras)] de config/fragmentos.yaml (solo confianza alta/media) y config/formulas_arranque.yaml."""
    out = []
    for f in yaml.safe_load((ROOT / "config/fragmentos.yaml").read_text())["fragmentos"]:
        if f.get("confianza") in ("alta", "media"):
            out.append((f["id"], f["lengua"], norma(f["texto"])))
    for lang, fs in yaml.safe_load((ROOT / "config/formulas_arranque.yaml").read_text()).items():
        for i, s in enumerate(fs):
            out.append((f"formula_{lang}_{i}", LENGUA_FORMULAS[lang], norma(s)))
    return out


def piezas(win: int = 6, paso: int = 3, minlet: int = 12) -> list:
    """[(id, lengua, palabras)] sin repetir: frases de <= 8 palabras enteras; las largas, en ventanas de `win` palabras."""
    out, vistas = [], set()
    for fid, lang, ws in biblioteca():
        if len(ws) <= 8:
            trozos = [(0, ws)]
        else:
            ini = list(range(0, len(ws) - win + 1, paso))
            if ini[-1] != len(ws) - win:
                ini.append(len(ws) - win)
            trozos = [(i, ws[i:i + win]) for i in ini]
        for i, t in trozos:
            k = (lang, tuple(t))
            if sum(map(len, t)) >= minlet and k not in vistas:
                vistas.add(k)
                out.append((f"{fid}@{i}", lang, list(t)))
    return out


# ---------------------------------------------------------------- texto del Voynich
def secuencia(esq: str, sentido: str, quita_alta: bool):
    """Signos de todas las páginas de texto (A y B), una tras otra, con -1 entre páginas y en cada palabra ilegible.
    Devuelve (seq int32, prev int32, nextsep int32, lugar) con lugar[k] = (folio, nº de párrafo, nº de línea)."""
    folios = _folios()
    voc: dict = {}
    seq, lugar = [], []
    for fol, pg in folios:
        for npa, pa in enumerate(pg):
            for nl, ln in enumerate(pa):
                for nw, w in enumerate(ln):
                    if "?" in w:
                        seq.append(-1); lugar.append((fol, npa, nl))
                        continue
                    t = tokenize(w, esq)
                    if quita_alta and nl == 0 and nw == 0 and t and t[0] in ("p", "t", "k", "f"):
                        t = t[1:]
                    if sentido == "wordrev":
                        t = t[::-1]
                    for x in t:
                        seq.append(voc.setdefault(x, len(voc))); lugar.append((fol, npa, nl))
        seq.append(-1); lugar.append((fol, -1, -1))
    seq = np.array(seq, dtype=np.int32)
    return (seq, *indices(seq), lugar, voc)


def _folios():
    """[(folio, [párrafo][línea][palabra])] de A y B (ocultos.texto no devuelve el folio: se recalcula igual)."""
    from . import ivtff
    P = ivtff.parse(ocultos.RAW)
    out: dict = {}
    with open(ocultos.RAW, encoding="latin-1") as fh:
        for raw in fh:
            m = ivtff.LINE_RE.match(raw.rstrip("\n"))
            if not m or len(m.group(3)) < 2 or m.group(3)[1] != "P" or P[m.group(1)].currier not in ("A", "B"):
                continue
            ws = [w for w in ivtff.clean_line(m.group(4)).replace(",", ".").split(".") if w]
            pg = out.setdefault(m.group(1), [])
            if "<%>" in m.group(4) or not pg:
                pg.append([])
            if ws:
                pg[-1].append(ws)
    return list(out.items())


def indices(seq: np.ndarray):
    """prev[k] = última posición < k con el mismo signo (-1 si no hay); nextsep[k] = primer separador >= k."""
    n = len(seq)
    prev = np.full(n, -1, dtype=np.int32)
    last: dict = {}
    for k, x in enumerate(seq.tolist()):
        if x < 0:
            continue
        prev[k] = last.get(x, -1)
        last[x] = k
    nextsep = np.empty(n + 1, dtype=np.int32)
    nextsep[n] = n
    for k in range(n - 1, -1, -1):
        nextsep[k] = k if seq[k] < 0 else nextsep[k + 1]
    return prev, nextsep


# ---------------------------------------------------------------- encaje (C)
def lib():
    global _LIB
    if _LIB is None:
        _LIB = pareja.compila("huella")
        v, i = ctypes.c_void_p, ctypes.c_int
        _LIB.huella.restype = None
        _LIB.huella.argtypes = [i, v, v, v, i, v, v, v, v, i, v, v, v, v, v, v]
    return _LIB


KMAX = 3


def codifica(vs: list, rev: bool = False):
    """Variantes -> (concat int32, lens, offs, prevL) con símbolos numerados por pieza (solo importa la igualdad)."""
    sims: dict = {}
    cat, lens, offs, pl = [], [], [], []
    for s in vs:
        s = s[::-1] if rev else s
        offs.append(len(cat)); lens.append(len(s))
        ult: dict = {}
        for i, c in enumerate(s):
            cat.append(sims.setdefault(c, len(sims)))
            pl.append(ult.get(c, -1)); ult[c] = i
    a = lambda x: np.ascontiguousarray(np.array(x, dtype=np.int32))  # noqa: E731
    return a(cat), a(lens), a(offs), a(pl)


def puntua(seq, prev, nextsep, vs: list, rev: bool = False, K: int = KMAX):
    """Para homo y mono y cada K <= KMAX: mejor fuerza con <= K fallos, su posición y su variante (-1 si nada encaja)."""
    cat, lens, offs, pl = codifica(vs, rev)
    bH, pH, vH, bM, pM, vM = (np.full(K + 1, -1, dtype=np.int32) for _ in range(6))
    lib().huella(len(seq), seq.ctypes.data, prev.ctypes.data, nextsep.ctypes.data, len(vs), cat.ctypes.data, lens.ctypes.data,
                 offs.ctypes.data, pl.ctypes.data, K, bH.ctypes.data, pH.ctypes.data, vH.ctypes.data, bM.ctypes.data,
                 pM.ctypes.data, vM.ctypes.data)
    return {"homo": (bH, pH, vH), "mono": (bM, pM, vM)}


def puntua_py(seq, vs: list, rev: bool = False, K: int = KMAX):
    """Recuento INDEPENDIENTE (Python puro, sin prev/nextsep precalculados): misma definición, otro código. Para comprobar el C."""
    seq = [int(x) for x in seq]
    res = {"homo": [-1] * (K + 1), "mono": [-1] * (K + 1)}
    for s0 in vs:
        f = s0[::-1] if rev else s0
        L = len(f)
        for s in range(len(seq) - L + 1):
            w = seq[s:s + L]
            if min(w) < 0:
                continue
            ultG, ultL = {}, {}
            F = vh = vl = 0
            for i in range(L):
                g, c = w[i], f[i]
                if g in ultG:
                    if f[ultG[g]] == c:
                        F += 1
                    else:
                        vh += 1
                if c in ultL and w[ultL[c]] != g:
                    vl += 1
                ultG[g] = i; ultL[c] = i
                if vh > K:
                    break
            if vh > K:
                continue
            for k in range(vh, K + 1):
                res["homo"][k] = max(res["homo"][k], F)
            for k in range(vh + vl, K + 1):
                res["mono"][k] = max(res["mono"][k], F)
    return res


# ---------------------------------------------------------------- azar: trozos del corpus de la misma lengua
_CORPUS: dict = {}


def corpus(lang: str) -> list:
    if lang not in _CORPUS:
        ws = (ROOT / "data/lang" / lang / "corpus.txt").read_text().split()
        _CORPUS[lang] = ws[len(ws) // 20: len(ws) * 19 // 20]  # fuera la cabecera y el pie (Gutenberg)
    return _CORPUS[lang]


def patron(ws: list) -> tuple:
    """Dónde se repiten palabras dentro de la pieza: para cada palabra, el índice de su primera aparición."""
    return tuple(ws.index(w) for w in ws)


def corto(ws: list, lang: str) -> int:
    """Largo de la forma más corta de la pieza (todo abreviado y la raya perdida)."""
    return sum(min(len(w), len(abrevia(w, lang).replace("~", ""))) for w in ws)


def cubo(ws: list, lang: str) -> tuple:
    """Las piezas se comparan con trozos de azar del mismo cubo: nº de palabras, letras // 4 y repeticiones de palabra internas
    (E91: el Voynich repite palabras; sin igualar esto, las piezas con una palabra repetida encajan más que su azar) y largo de la forma
    más corta (las piezas llenas de "est, et, quod" encogen mucho al abreviarse y encajan con más facilidad)."""
    return len(ws), sum(map(len, ws)) // 4, corto(ws, lang) // 3, patron(ws)


def trozos_azar(lang: str, cb: tuple, n: int, rng) -> list:
    """n trozos de palabras seguidas del corpus de `lang` del mismo cubo que la pieza: mismo nº de palabras, mismo largo y las
    palabras repetidas en los mismos sitios (se copia la palabra del trozo donde la pieza repite la suya)."""
    ws, out = corpus(lang), []
    nw, _, _, pat = cb
    for _ in range(20000 * n):
        i = int(rng.integers(0, len(ws) - nw))
        t = list(ws[i:i + nw])
        t = [t[pat[j]] for j in range(nw)] if pat != tuple(range(nw)) else t
        if cubo(t, lang)[:3] == cb[:3] and (pat == tuple(range(nw)) or patron(t) == pat):
            out.append(t)
            if len(out) == n:
                break
    return out
