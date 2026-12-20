"""Patrones cortos de palabras (ABAB, ABCABC, ABBA) en el Voynich, con y sin la letra alta inicial, frente a barajar dentro de la página, y en textos."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import frases as F  # noqa: E402
import salmos as S  # noqa: E402
PAT = {"ABAB": (0, 1, 0, 1), "ABBA": (0, 1, 1, 0), "ABCABC": (0, 1, 2, 0, 1, 2)}
def busca(B, pat):
    o = []; n = len(pat); k = max(pat) + 1
    for b, (pg, w) in enumerate(B):
        for i in range(len(w) - n + 1):
            v = w[i:i + n]
            if any("?" in x for x in v): continue
            if len(set(v)) == k and all(v[j] == v[pat.index(pat[j])] for j in range(n)): o.append((pg, b, i, " ".join(v)))
    return o
def q(p, w):
    w = [x[0] for x in w]
    return ([w[0][1:]] if len(w[0]) > 1 else []) + w[1:] if p[1] == "P" and w and w[0][0] in "ptkf" else w
B0, _ = F.bloques(); B0 = [x for x in B0 if x[0][1] == "P"]; rd = lambda l: (F.ROOT / "data/lang" / l / "corpus.txt").read_text().split()[:35000]  # noqa: E731
T = {"Voynich": [(p[0], [x[0] for x in w]) for p, w in B0], "Voynich sin letra alta": [(p[0], q(p, w)) for p, w in B0], "salmos": F.muestra([[w for v in p for w in v] for p in S.salterio()], 35000), "cantigas": F.muestra(F.cantigas(), 35000)}
T |= {l: F.muestra(F.trocea(rd(l), 200), 35000) for l in ("la_rit", "oc", "it", "fr")}; o = ["# Patrones cortos de palabras", "", "| texto | palabras | patrón | veces | barajado en la página |", "|---|---|---|---|---|"]
for n, B in T.items():
    sh = [F.baraja(B) for _ in range(60)]
    for k, p in PAT.items():
        a = [len(busca(s, p)) for s in sh]; o.append(f"| {n} | {sum(len(w) for _, w in B)} | {k} | {len(busca(B, p))} | {np.mean(a):.1f} ± {np.std(a):.1f} |")
o += [""]
for k, p in PAT.items(): o += [f"- Voynich {k}: " + "; ".join(f"{pg} línea {B0[b][1][i][2]} `{t}`" for pg, b, i, t in busca(T["Voynich"], p))]
o += ["- Salmos ABAB: " + "; ".join(f"salmo {pg+1} `{t}`" for pg, b, i, t in busca(T["salmos"], PAT["ABAB"]))]
(F.ROOT / "results/patrones_cortos.md").write_text("\n".join(o) + "\n"); print("\n".join(o))
