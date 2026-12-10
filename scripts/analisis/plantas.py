"""¿La primera palabra de cada página de herbario es el NOMBRE DE LA PLANTA? Comprobaciones previas (E58).

1. Empiezan casi todas por p/t/k/f (letra alta de adorno). Quitándola, ¿lo que queda es una palabra rara (un nombre
   propio de esa página) o una palabra corriente del manuscrito?
2. ¿Hay palabras PROPIAS de una página (>= 2 veces en ella, 0 en las demás)? Un herbario repite el nombre de su planta.
   Se compara con repartir al azar las palabras del herbario entre páginas, y con lo mismo para la 1.ª palabra.
Reproducir: nice .venv/bin/python -I scripts/analisis/plantas.py -> results/plantas.md
"""
import re
import sys
from collections import Counter

import numpy as np

sys.path.insert(0, ".")
from voynich.search import pages  # noqa: E402

rng = np.random.default_rng(0)
ok = lambda w: re.fullmatch("[a-z]+", w)  # noqa: E731
P = {f: [[w for w in ln.replace(",", ".").split(".") if w] for ln in p.lines] for f, p in pages().items()
     if p.illustration != "combo"}
H = [f for f, p in pages().items() if p.illustration == "H"]
ALL = Counter(w for pg in P.values() for ln in pg for w in ln if ok(w))
strip = lambda w: re.sub(r"^[ptkf](?=.)", "", w)  # noqa: E731
first = {f: P[f][0][0] for f in H if ok(P[f][0][0]) and len(P[f][0][0]) > 1}
out = ["# ¿Nombres de planta en la primera palabra?", ""]
F = list(first.values())
out.append(f"- Páginas de herbario con primera palabra legible: {len(F)}; distintas: {len(set(F))}; empiezan por p/t/k/f: "
           f"{sum(w[0] in 'ptkf' for w in F)/len(F):.0%} (en las demás palabras del herbario: "
           f"{np.mean([w[0] in 'ptkf' for f in H for ln in P[f] for w in ln if ok(w)]):.0%})")
for nm, W in (("primera palabra, entera", F), ("primera palabra sin la letra alta", [strip(w) for w in F]),
              ("segunda palabra (comparación)", [P[f][0][1] for f in H if len(P[f][0]) > 1 and ok(P[f][0][1])]),
              ("palabras al azar del herbario", [w for f in H for ln in P[f][1:] for w in ln if ok(w)])):
    n = np.array([ALL[w] - (1 if nm.startswith("primera palabra, e") else 0) for w in W])
    out.append(f"- {nm}: no aparece en ningún otro sitio {np.mean(n <= (0 if 'primera' in nm else 1)):.0%}; "
               f"corriente (>= 20 veces) {np.mean(n >= 20):.0%}; mediana {np.median(n):.0f} veces; longitud media {np.mean([len(w) for w in W]):.1f}")
bodies = {f: [w for ln in P[f] for w in ln if ok(w)] for f in H}
tot = Counter(w for b in bodies.values() for w in b)


def propias(B):
    n, L = 0, []
    pg = [Counter(b) for b in B]
    for c in pg:
        x = [w for w, k in c.items() if k >= 2 and k == T[w]]
        n += len(x); L.append(x)
    return n, L


T = tot
real, L = propias(list(bodies.values()))
flat = [w for b in bodies.values() for w in b]
sim = []
for _ in range(200):
    p = [flat[i] for i in rng.permutation(len(flat))]
    B, i = [], 0
    for b in bodies.values():
        B.append(p[i:i + len(b)]); i += len(b)
    sim.append(propias(B)[0])
out.append(f"- Palabras propias de una página (>= 2 veces en ella y 0 en el resto del herbario): **{real}** en {len(H)} páginas "
           f"({sum(bool(x) for x in L)} páginas con alguna); al azar {np.mean(sim):.1f} ± {np.std(sim):.1f}")
fr = sum(any(strip(first[f]) == w or first[f] == w for w in bodies[f][1:]) for f in first)
keys = list(first)
sh = []
for _ in range(200):
    q = rng.permutation(len(keys))
    sh.append(sum(any(strip(first[keys[j]]) == w or first[keys[j]] == w for w in bodies[keys[i]][1:]) for i, j in enumerate(q)))
out.append(f"- La primera palabra (con o sin letra alta) se repite en SU página: {fr} de {len(first)}; si se cruza con otra página al azar: "
           f"{np.mean(sh):.1f} ± {np.std(sh):.1f}")
out.append("")
out.append("Palabras propias: " + "; ".join(f"{f}: {', '.join(x)}" for f, x in zip(H, L) if x))
open("results/plantas.md", "w").write("\n".join(out) + "\n")
print("\n".join(out))
