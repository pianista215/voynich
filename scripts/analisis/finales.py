"""¿Rachas de palabras que acaban igual? (observación del usuario en f2r, 2026-12-08)

El usuario ve en las páginas de plantas tiradas de palabras que acaban en el mismo glifo (p.ej. el "2"
= EVA r tras o: -or, -ar) y luego otra tirada con otro final. Medimos, por pares de palabras vecinas en
la MISMA línea:
  - igual  = fracción de pares con el mismo último símbolo (excluyendo palabras idénticas: `igual≠`)
  - lin    = lo esperado barajando las palabras DENTRO de la línea
  - pag    = lo esperado barajando las palabras dentro de la PÁGINA (quita el efecto "vocabulario de la página")
  - racha  = nº de rachas de ≥4 palabras seguidas con el mismo final por 1000 palabras (real / barajado en página)
y lo mismo en las lenguas (líneas de 9 palabras; la "página" = bloque de 300 palabras).
En latín o romance la concordancia (rosa alba, las hojas largas) produce rachas de finales reales.
Reproducir: nice .venv/bin/python -I scripts/analisis/finales.py -> results/finales.md
"""
import sys

import numpy as np

sys.path.insert(0, ".")
from voynich.search import pages  # noqa: E402

rng = np.random.default_rng(0)
R = 30


def stats(pgs):
    """pgs: lista de páginas; página = lista de líneas; línea = lista de palabras (str)."""
    def pairs(pg):
        s = d = n = 0
        for ln in pg:
            for a, b in zip(ln, ln[1:]):
                n += 1
                if a[-1] == b[-1]:
                    s += 1
                    d += a != b
        return s, d, n

    def runs(pg, k=4):
        c = 0
        for ln in pg:
            r = 1
            for a, b in zip(ln, ln[1:]):
                r = r + 1 if a[-1] == b[-1] else 1
                c += r == k
        return c

    S = D = N = W = RU = 0
    for pg in pgs:
        s, d, n = pairs(pg)
        S, D, N = S + s, D + d, N + n
        W += sum(map(len, pg))
        RU += runs(pg)
    lin = pag = rpag = 0.0
    for _ in range(R):
        for pg in pgs:
            sl = [[ln[i] for i in rng.permutation(len(ln))] for ln in pg]
            lin += pairs(sl)[0]
            flat = [w for ln in pg for w in ln]
            flat = [flat[i] for i in rng.permutation(len(flat))]
            sp, i = [], 0
            for ln in pg:
                sp.append(flat[i:i + len(ln)])
                i += len(ln)
            pag += pairs(sp)[0]
            rpag += runs(sp)
    return S / N, D / N, lin / R / N, pag / R / N, 1000 * RU / W, 1000 * rpag / R / W, N


def row(name, pgs):
    a, d, lin, pag, ru, rp, n = stats(pgs)
    return f"| {name} | {n} | {a:.3f} | {d:.3f} | {lin:.3f} | {pag:.3f} | **{a/pag:.2f}** | {ru:.1f} / {rp:.1f} |"


def vpage(p):
    out = []
    for l in p.lines:
        ws = [w for w in l.replace(",", ".").split(".") if w and "?" not in w]
        if len(ws) > 1:
            out.append(ws)
    return out


P = pages()
out = ["# ¿Rachas de palabras con el mismo final?", "",
       "`igual` = pares vecinos (misma línea) con el mismo último símbolo; `igual≠` = ídem sin contar palabras "
       "idénticas; `lin`/`pag` = esperado barajando dentro de la línea / de la página; `real/pag` = exceso sobre "
       "el vocabulario de la página; `rachas≥4` = rachas de ≥ 4 finales iguales por 1000 palabras (real / barajado).",
       "", "| texto | pares | igual | igual≠ | lin | pag | real/pag | rachas≥4 |", "|---|---|---|---|---|---|---|---|"]
for f in ("f2r", "f3r"):
    out.append(row(f"Voynich {f}", [vpage(P[f])]))
for sec in ("A", "B"):
    for ill in ("H", None):
        pgs = [vpage(p) for p in P.values() if p.currier == sec and p.illustration != "combo"
               and (ill is None or p.illustration == ill)]
        out.append(row(f"Voynich Currier {sec}{' herbario' if ill else ' todo'}", pgs))
for lang in ("la", "la_rit", "osp_xv", "it", "ca", "fr", "oc", "gmh", "enm", "dum"):
    ws = open(f"data/lang/{lang}/corpus.txt").read().split()
    ws = ws[len(ws) // 3: len(ws) // 3 + 30000]
    pgs = []
    for i in range(0, len(ws), 300):
        b = ws[i:i + 300]
        pgs.append([b[j:j + 9] for j in range(0, len(b), 9)])
    out.append(row(lang, pgs))
open("results/finales.md", "w").write("\n".join(out) + "\n")
print("\n".join(out))
