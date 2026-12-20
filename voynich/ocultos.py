"""E76-E78 · Mensajes ocultos al estilo de Tritemio (Steganographia h. 1499; Polygraphia, "Ave María", 1518) y Bacon (1605).
Texto por página > párrafo > línea > palabras EVA. Toda cuenta empieza de cero en cada línea, párrafo o página: nada depende del orden
del libro (decisión 14). Entre unidades se mete un corte (-1)."""
from __future__ import annotations

import re

from . import ivtff
from .limpia import RAW
from .tokenize import tokenize

UNIDADES = ("linea", "parrafo", "pagina")


def texto(sec: str) -> list:
    """[página][párrafo][línea][palabra]; solo texto en párrafos. Las palabras ilegibles llevan '?' (cuentan como palabra)."""
    P = ivtff.parse(RAW); out: dict = {}
    with open(RAW, encoding="latin-1") as fh:
        for raw in fh:
            m = ivtff.LINE_RE.match(raw.rstrip("\n"))
            if not m or len(m.group(3)) < 2 or m.group(3)[1] != "P" or (sec in "AB" and P[m.group(1)].currier != sec):
                continue
            ws = [w for w in ivtff.clean_line(m.group(4)).replace(",", ".").split(".") if w]
            pg = out.setdefault(m.group(1), [])
            if "<%>" in m.group(4) or not pg:
                pg.append([])
            if ws:
                pg[-1].append(ws)
    return list(out.values())


def unidades(T, unidad: str) -> list:
    """Listas de palabras: una por línea, párrafo o página (ahí empieza de cero la cuenta). None = corte del mensaje: al final de cada
    párrafo o página, NUNCA al final de cada línea (con un corte por línea casi no quedaban 4 letras seguidas que puntuar: E79)."""
    if unidad == "pagina":
        return [x for pg in T for x in ([w for pa in pg for ln in pa for w in ln], None)]
    if unidad == "parrafo":
        return [x for pg in T for pa in pg for x in ([w for ln in pa for w in ln], None)]
    return [x for pg in T for pa in pg for x in [*pa, None]]


# ---------------------------------------------------------------- E76: solo cuentan ciertas palabras
LETRAS = ("inicial", "todas", "impares", "pares")


def elegidas(w: str, letras: str) -> list:
    """Símbolos que cuentan en la palabra w, como posiciones de glifo."""
    n = len(tokenize(w, "glyph"))
    return {"inicial": [0], "todas": list(range(n)), "impares": list(range(0, n, 2)), "pares": list(range(1, n, 2))}[letras]


def steganographia(U, desfase: int, letras: str, paso: int = 2) -> list:
    """Glifos (None = corte/ilegible) de las palabras desfase, desfase+paso, ... de cada unidad."""
    out = []
    for u in U:
        if u is None:
            out.append(None); continue
        for w in u[desfase::paso]:
            g = tokenize(w, "glyph")
            out += [None] if "?" in w or not g else [g[i] for i in elegidas(w, letras)]
    return out


# ---------------------------------------------------------------- E78: dos formas de la misma letra
PARES = {"k": ("k", 0), "t": ("k", 1), "ch": ("ch", 0), "sh": ("ch", 1), "l": ("l", 0), "r": ("l", 1), "a": ("a", 0), "o": ("a", 1)}
VAR = re.compile("ch|sh|[ktlrao]")


def canales() -> dict:
    """Cada pareja sola y las cuatro juntas con los 8 signos relativos posibles (el signo global da igual: 32 grupos libres)."""
    C = {x: {x: 0} for x in ("k", "ch", "l", "a")}
    for s in range(8):
        C[f"todas{s}"] = {"k": 0, "ch": s & 1, "l": s >> 1 & 1, "a": s >> 2 & 1}
    return C


def bits(u, canal: dict) -> list:
    return [PARES[m][1] ^ canal[PARES[m][0]] for w in u for m in VAR.findall(w) if PARES[m][0] in canal]


def bacon(U, canal: dict, fase: int = 0) -> list:
    """Grupos de 5 bits seguidos dentro de cada unidad (0..31; None = corte)."""
    out = []
    for u in U:
        if u is None:
            out.append(None); continue
        b = bits(u, canal)[fase:]
        out += [sum(x << k for k, x in enumerate(b[i:i + 5])) for i in range(0, len(b) - 4, 5)]
    return out
