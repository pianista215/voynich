"""E73 · Texto "limpio": deshace las manías del escriba que dependen del SITIO y se confirman en páginas no vistas
(results/manias.md, results/manias_equiv.md). Se activa con VMS_LIMPIO=1; los resultados van a *_lim.jsonl.

Reglas (solo texto en párrafos; etiquetas y círculos no se tocan):
  - inicial de párrafo: quitar la letra alta inicial p/t/k/f          (B y A)
  - resto de la 1.ª línea: p,f -> k ; cph,cfh -> ckh                  (B y A)
  - última palabra de línea: -m -> -r                                 (B y A; l y r empatan)
  - primera palabra de línea: quitar y- (B y A); quitar s- (no sh) y d- (solo B; en A no se confirma)
Nunca deja una palabra vacía. Todo es local a la línea: no depende del orden del libro (decisión 14)."""
from __future__ import annotations

import re
from pathlib import Path

from . import ivtff

RAW = Path(__file__).resolve().parent.parent / "data" / "raw" / "voynich" / "ZL3b-n.txt"


def regla(w: str, sec: str, primera: bool, j: int, n: int) -> str:
    """w: palabra EVA; primera: ¿1.ª línea del párrafo?; j: posición en la línea de n palabras."""
    if not re.fullmatch("[a-z]+", w):
        return w
    if primera and j == 0:
        if len(w) > 1 and w[0] in "ptkf":
            w = w[1:]
    elif j == 0 and len(w) > 1:
        if w[0] == "y" or (sec == "B" and (w[0] == "d" or (w[0] == "s" and w[1] != "h"))):
            w = w[1:]
    if primera:
        w = re.sub("c[pf]h", "ckh", w)
        w = re.sub("[pf]", "k", w)
    if j == n - 1 and n > 1 and w.endswith("m"):
        w = w[:-1] + "r"
    return w


def lineas(sec: str, limpio: bool = True, info: bool = False, sin_mayus: bool = False) -> list:
    """Mismas líneas y orden que pareja.voynich_lines (sin fusión), como listas de palabras EVA (con ? las ilegibles).
    sin_mayus: SOLO quita la letra alta inicial de párrafo (p/t/k/f), sin las demás reglas (decisión 16; VMS_SIN_MAYUS=1)."""
    P = ivtff.parse(RAW)
    por: dict = {f: [] for f in P}
    primera = False
    with open(RAW, encoding="latin-1") as fh:
        for raw in fh:
            m = ivtff.LINE_RE.match(raw.rstrip("\n"))
            if not m:
                continue
            code, txt = m.group(3), ivtff.clean_line(m.group(4))
            parr = len(code) > 1 and code[1] == "P"
            if parr:
                primera = "<%>" in m.group(4)
            if not txt:
                continue
            ws = [w for w in txt.replace(",", ".").split(".") if w]
            if limpio and parr:
                ws = [regla(w, P[m.group(1)].currier, primera, j, len(ws)) for j, w in enumerate(ws)]
            elif sin_mayus and parr and primera and ws and re.fullmatch("[a-z]+", ws[0]) and len(ws[0]) > 1 and ws[0][0] in "ptkf":
                ws = [ws[0][1:]] + ws[1:]
            por[m.group(1)].append(ws)
    return [ws for f, ls in por.items() if sec not in "AB" or P[f].currier == sec for ws in ls]


def primeras() -> dict:
    """{folio: {k}}: índices (entre las líneas no vacías del folio, mismo orden que Page.lines) de las 1.as líneas de párrafo (<%>)."""
    out: dict = {}
    cuenta: dict = {}
    with open(RAW, encoding="latin-1") as fh:
        for raw in fh:
            m = ivtff.LINE_RE.match(raw.rstrip("\n"))
            if not m or not ivtff.clean_line(m.group(4)):
                continue
            f, code = m.group(1), m.group(3); k = cuenta.get(f, 0); cuenta[f] = k + 1
            if len(code) > 1 and code[1] == "P" and "<%>" in m.group(4):
                out.setdefault(f, set()).add(k)
    return out


def sin_mayuscula(w: str) -> str:
    """Quita la letra alta inicial (p/t/k/f) de la primera palabra de un párrafo (decisión 16)."""
    return w[1:] if re.fullmatch("[a-z]+", w) and len(w) > 1 and w[0] in "ptkf" else w
