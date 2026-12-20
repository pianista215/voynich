"""E83 · ¿`daiin` es signo de cierre o relleno? -> results/cierre.md
1) Palabras que cierran párrafo más de lo esperado, separando el efecto de FIN DE LÍNEA: se compara el final de la última línea con los finales de
   las demás líneas del mismo párrafo. 2) Costura: si X sobra, sus dos vecinas eran contiguas -> afinidad de final/principio (último glifo de una,
   primero de la otra) como en las parejas contiguas. Costura 1 = como contiguas; 0 = como palabras de la misma línea al azar."""
import sys
from collections import Counter
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT))
from voynich import ocultos as oc  # noqa: E402
from voynich.tokenize import tokenize  # noqa: E402
rng = np.random.default_rng(0); o = ["# E83 · ¿Signo de cierre o de relleno?", ""]
for sec in "BA":
    P = [pa for pg in oc.texto(sec) for pa in pg if len(pa) > 1]; C = Counter(w for p in P for ln in p for w in ln)
    fp, fl = Counter(p[-1][-1] for p in P), Counter(ln[-1] for p in P for ln in p[:-1]); nl = sum(fl.values()); den = Counter(w for p in P for w in p[-1][:-1]); nd = sum(den.values())
    o += [f"## Currier {sec}", "", f"{len(P)} párrafos de 2 o más líneas.", "", "| palabra | cierra párrafo | esperado por fin de línea normal | esperado dentro de la última línea | p (fin de línea) |", "|---|---|---|---|---|"]
    R = []
    for w, k in fp.items():
        if k < 3 or "?" in w: continue
        sims = rng.hypergeometric(fp[w] + fl[w], nl + len(P) - fp[w] - fl[w], len(P), 20000); R.append(((1 + (sims >= k).sum()) / 20001, w, k, fl[w] / nl * len(P), den[w] / nd * len(P)))
    o += [f"| `{w}` | {k} | {a:.1f} | {b:.1f} | {p:.4f} |" for p, w, k, a, b in sorted(R)[:10]]
    L = [[w for w in ln if "?" not in w] for p in P for ln in p]; g = {w: tokenize(w, "glyph") for w in C if "?" not in w}; M = Counter(); F = Counter(); I = Counter()
    for ln in L:
        for a, b in zip(ln, ln[1:]): M[g[a][-1], g[b][0]] += 1; F[g[a][-1]] += 1; I[g[b][0]] += 1
    n = sum(M.values()); S = lambda a, b: np.log2((M[g[a][-1], g[b][0]] + .5) / (F[g[a][-1]] * I[g[b][0]] / n + .5))  # noqa: E731
    cont = np.mean([S(a, b) for ln in L for a, b in zip(ln, ln[1:])]); az = []
    for ln in L:
        for _ in range(3):
            if len(ln) > 3:
                i, j = rng.choice(len(ln), 2, replace=False)
                if j != i + 1: az.append(S(ln[i], ln[j]))
    az = np.mean(az); V = {}
    for ln in L:
        for a, x, b in zip(ln, ln[1:], ln[2:]): V.setdefault(x, []).append(S(a, b))
    Q = {w: ((np.mean(v) - az) / (cont - az), np.std(v) / np.sqrt(len(v)) / (cont - az), len(v)) for w, v in V.items() if len(v) >= 60}; i = sorted(Q, key=lambda w: -Q[w][0]); allv = [x for v in V.values() for x in v]
    o += ["", f"**Costura al quitar la palabra** (contiguas = 1, al azar = 0; media de todas las palabras {(np.mean(allv)-az)/(cont-az):+.2f}): " + ", ".join(f"`{w}` {Q[w][0]:+.2f} ± {Q[w][1]:.2f}" for w in i[:6]) +
          f". `daiin`: **{Q['daiin'][0]:+.2f} ± {Q['daiin'][1]:.2f}**, puesto {i.index('daiin')+1} de {len(i)}.", ""]
(ROOT / "results/cierre.md").write_text("\n".join(o) + "\n"); print("\n".join(o))
