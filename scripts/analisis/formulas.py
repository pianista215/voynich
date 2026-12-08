"""Fórmulas: secuencias de 3-4 palabras que se repiten en el Voynich, cuántas veces, en cuántas páginas y en qué
posición (inicio de párrafo / inicio de línea / final de línea / dentro). Comparado con un control (mismas palabras
barajadas dentro de cada página). Prepara el ataque con frases probables (2026-12-08).
Reproducir: nice .venv/bin/python -I scripts/analisis/formulas.py -> results/formulas.md"""
import re, sys
from collections import Counter, defaultdict
import numpy as np
sys.path.insert(0, ".")
from voynich.search import TRANSCRIPTION
from voynich.ivtff import clean_line
LR = re.compile(r"^<(f\w+)\.(\d+),([^>]*)>\s*(.*)$")
lines = []  # (folio, sección, es_inicio_parrafo, palabras)
cur_sec = {}
for raw in open(TRANSCRIPTION, encoding="latin-1"):
    m = LR.match(raw.rstrip())
    if not m or "P" not in m.group(3):
        continue
    ws = [w for w in clean_line(m.group(4)).replace(",", ".").split(".") if w and "?" not in w]
    if ws:
        lines.append((m.group(1), "<%>" in m.group(4), ws))

def grams(ln_list, n):
    occ = defaultdict(list)
    for f, par, ws in ln_list:
        for i in range(len(ws) - n + 1):
            pos = "inicio de párrafo" if par and i == 0 else "inicio de línea" if i == 0 else \
                  "final de línea" if i == len(ws) - n else "dentro"
            occ[tuple(ws[i:i + n])].append((f, pos))
    return occ

rng = np.random.default_rng(0)
by_f = defaultdict(list)
for l in lines:
    by_f[l[0]].append(l)
shuf = []
for f, ls in by_f.items():
    allw = [w for _, _, ws in ls for w in ws]; rng.shuffle(allw); k = 0
    for _, par, ws in ls:
        shuf.append((f, par, allw[k:k + len(ws)])); k += len(ws)
out = ["# Fórmulas repetidas (secuencias de palabras)", ""]
for n in (3, 4):
    real, ctl = grams(lines, n), grams(shuf, n)
    rep_r = {g: o for g, o in real.items() if len(o) >= 3}
    rep_c = {g: o for g, o in ctl.items() if len(o) >= 3}
    out += [f"## {n} palabras: {len(rep_r)} secuencias repetidas ≥ 3 veces (control barajado: {len(rep_c)})", "",
            "| secuencia | veces | páginas | posición más frecuente |", "|---|---|---|---|"]
    for g, o in sorted(rep_r.items(), key=lambda kv: -len(kv[1]))[:15]:
        pos = Counter(p for _, p in o).most_common(1)[0]
        out.append(f"| `{' '.join(g)}` | {len(o)} | {len(set(f for f, _ in o))} | {pos[0]} ({pos[1]}) |")
    out.append("")
# palabras que abren párrafo: ¿se repiten (una fórmula tipo "Recipe")?
first = Counter(ws[0] for f, par, ws in lines if par)
out += ["## Primera palabra de párrafo", "", f"Párrafos: {sum(first.values())}; primeras palabras distintas: {len(first)}; "
        f"las 10 más frecuentes: " + ", ".join(f"`{w}`×{c}" for w, c in first.most_common(10)), ""]
open("results/formulas.md", "w").write("\n".join(out) + "\n")
print("\n".join(out))

# ---- comparación: secuencias repetidas en lenguas (palabras y SÍLABAS) con el mismo número de unidades
N = sum(len(ws) for _, _, ws in lines)
src = open("scripts/analisis/generador.py").read()
ns = {}; exec(src[src.index("import re  # noqa: E402"):src.index("rows += [\"\", \"### ¿Cada")], ns)
def reps(units, n):
    c = Counter(tuple(units[i:i + n]) for i in range(len(units) - n + 1)); return sum(v >= 3 for v in c.values())
vw = [w for _, _, ws in lines for w in ws]
out += [f"## Comparación con el mismo número de unidades ({N})", "",
        "| texto | 3-gramas repetidos ≥ 3 | 4-gramas repetidos ≥ 3 |", "|---|---|---|",
        f"| **Voynich (palabras)** | **{reps(vw,3)}** | **{reps(vw,4)}** |"]
for lang in ("la", "la_rit", "osp_xv", "it", "fr", "oc", "gmh"):
    ws = open(f"data/lang/{lang}/corpus.txt").read().split(); ws = ws[len(ws)//3: len(ws)//3 + N]
    sy = [s for w in ws for s in ns["syllables"](w)][:N]
    out.append(f"| {lang} palabras / sílabas | {reps(ws,3)} / {reps(sy,3)} | {reps(ws,4)} / {reps(sy,4)} |")
open("results/formulas.md", "w").write("\n".join(out) + "\n")
print("\n".join(out[-12:]))

# ---- ¿aparecen más frases repetidas si agrupamos las variantes a 1 glifo (familias, E41)?
fsrc = open("scripts/analisis/familias.py").read()
fns = {"Counter": Counter}; exec(fsrc[fsrc.index("def neighbors"):fsrc.index("def stats")], fns)
out += ["", "## Agrupando variantes a 1 glifo (cabeza de familia, ≥ 3× más frecuente)", "",
        "| texto | 3-gramas repetidos ≥ 3 | 4-gramas repetidos ≥ 3 |", "|---|---|---|"]
for name, units in (("Voynich", vw),) + tuple((l, open(f"data/lang/{l}/corpus.txt").read().split()[len(open(f'data/lang/{l}/corpus.txt').read().split())//3:][:N]) for l in ("la", "osp_xv", "fr")):
    fam, nf, nt = fns["families"](units)
    out.append(f"| {name}: sin agrupar → agrupado ({nt}→{nf} tipos) | {reps(units,3)} → **{reps(fam,3)}** | {reps(units,4)} → **{reps(fam,4)}** |")
open("results/formulas.md", "w").write("\n".join(out) + "\n")
print("\n".join(out[-7:]))

# ---- control decisivo: texto sintético Markov-2 de glifos (sin frases reales) agrupado igual
gsrc = open("scripts/analisis/generador.py").read(); gns = {"Counter": Counter, "defaultdict": defaultdict, "np": np}
exec(gsrc[gsrc.index("def markov2"):gsrc.index("rows = [")], gns)
out += ["", "### Control: sintético Markov-2 de glifos del Voynich (mismas transiciones, sin frases), agrupado igual", ""]
for s in (1, 2):
    syn = gns["markov2"](" ".join(vw), s)[:N]
    fam, nf, nt = fns["families"](syn)
    out.append(f"- sintético {s}: {reps(syn,3)} → **{reps(fam,3)}** (3-gramas) · {reps(syn,4)} → **{reps(fam,4)}** (4-gramas) · tipos {nt}→{nf}")
# y palabras del Voynich BARAJADAS (mismo vocabulario, sin orden) agrupadas
vs = list(vw); rng.shuffle(vs); fam, nf, nt = fns["families"](vs)
out.append(f"- Voynich con las palabras barajadas: {reps(vs,3)} → **{reps(fam,3)}** · {reps(vs,4)} → **{reps(fam,4)}**")
open("results/formulas.md", "w").write("\n".join(out) + "\n")
print("\n".join(out[-4:]))
