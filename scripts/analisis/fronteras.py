"""A. ¿Se "hablan" las palabras entre sí a través del espacio? (2026-12-07)

Información mutua (bits) entre el ÚLTIMO glifo de una palabra y el PRIMERO de la siguiente, frente a:
  - la misma medida con el orden de las palabras barajado DENTRO de cada línea (sesgo de muestra ~ 0),
  - la información mutua entre glifos vecinos DENTRO de la palabra (escala),
  - las mismas medidas en las lenguas (última letra / primera letra de la palabra siguiente).
Si en el Voynich la dependencia a través del espacio es mucho mayor que en una lengua, los espacios no
serían fronteras de palabra "de verdad" (sospecha original del usuario) y explicaría por qué el modelo
`posicional` aprovecha el orden de las palabras (E39).
Reproducir: nice .venv/bin/python -I scripts/analisis/fronteras.py  -> results/fronteras.md
"""
import sys
from collections import Counter

import numpy as np

sys.path.insert(0, ".")
from voynich.search import pages  # noqa: E402
from voynich.tokenize import tokenize  # noqa: E402

rng = np.random.default_rng(0)


def mi(pairs):
    n = len(pairs)
    cxy = Counter(pairs)
    cx = Counter(a for a, _ in pairs)
    cy = Counter(b for _, b in pairs)
    return sum(c / n * np.log2(c * n / (cx[a] * cy[b])) for (a, b), c in cxy.items())


def measures(lines):
    """lines: lista de líneas; cada línea = lista de palabras; cada palabra = lista de símbolos."""
    cross, within = [], []
    for ln in lines:
        for w in ln:
            within += [(w[i], w[i + 1]) for i in range(len(w) - 1)]
        cross += [(ln[i][-1], ln[i + 1][0]) for i in range(len(ln) - 1)]
    shuf = []
    for ln in lines:
        p = [ln[i] for i in rng.permutation(len(ln))]
        shuf += [(p[i][-1], p[i + 1][0]) for i in range(len(p) - 1)]
    return mi(cross), mi(shuf), mi(within), len(cross)


out = ["# ¿Dependencia entre palabras a través del espacio?", "",
       "MI = información mutua (bits) último símbolo de una palabra → primero de la siguiente. "
       "`barajado` = mismo cálculo con las palabras desordenadas dentro de cada línea (sesgo de muestra). "
       "`exceso` = MI − barajado. `/dentro` = exceso relativo a la MI entre símbolos vecinos dentro de palabra.",
       "", "| texto | pares | MI frontera | barajado | exceso | MI dentro | exceso/dentro |", "|---|---|---|---|---|---|---|"]
for sec in ("A", "B"):
    for scheme in ("eva", "glyph"):
        lines = []
        for p in pages().values():
            if p.currier != sec or p.illustration == "combo":
                continue
            for l in p.lines:
                ws = [tokenize(w, scheme) for w in l.replace(",", ".").split(".") if w and "?" not in w]
                ws = [w for w in ws if w]
                if len(ws) > 1:
                    lines.append(ws)
        a, b, c, n = measures(lines)
        out.append(f"| Voynich Currier {sec} · {scheme} | {n} | {a:.3f} | {b:.3f} | **{a-b:.3f}** | {c:.3f} | **{(a-b)/c:.2f}** |")
for lang in ("la", "la_rit", "osp_xv", "it", "fr", "gmh", "enm"):
    ws = open(f"data/lang/{lang}/corpus.txt").read().split()
    ws = ws[len(ws) // 3: len(ws) // 3 + 40000]
    lines = [[list(w) for w in ws[i:i + 9]] for i in range(0, len(ws), 9)]
    a, b, c, n = measures(lines)
    out.append(f"| {lang} (letras, líneas de 9 palabras) | {n} | {a:.3f} | {b:.3f} | **{a-b:.3f}** | {c:.3f} | **{(a-b)/c:.2f}** |")
open("results/fronteras.md", "w").write("\n".join(out) + "\n")
print("\n".join(out))

# ---- ¿Y si los espacios separan SÍLABAS? dependencia entre sílabas consecutivas en las lenguas
sys.path.insert(0, "scripts/analisis")
src = open("scripts/analisis/generador.py").read()
ns = {}
exec(src[src.index("import re  # noqa: E402"):src.index("rows += [\"\", \"### ¿Cada")], ns)
out += ["", "### Lenguas troceadas en SÍLABAS (cada sílaba = una \"palabra\"; líneas de 9 sílabas)", "",
        "| texto | pares | MI frontera | barajado | exceso | MI dentro | exceso/dentro |", "|---|---|---|---|---|---|---|"]
for lang in ("la", "la_rit", "osp_xv", "it", "fr", "ca"):
    ws = open(f"data/lang/{lang}/corpus.txt").read().split()
    ws = ws[len(ws) // 3: len(ws) // 3 + 15000]
    sy = [s for w in ws for s in ns["syllables"](w)]
    lines = [[list(s) for s in sy[i:i + 9]] for i in range(0, len(sy), 9)]
    a, b, c, n = measures(lines)
    out.append(f"| {lang} (sílabas) | {n} | {a:.3f} | {b:.3f} | **{a-b:.3f}** | {c:.3f} | **{(a-b)/c:.2f}** |")
open("results/fronteras.md", "w").write("\n".join(out) + "\n")
print("\n".join(out[-9:]))
