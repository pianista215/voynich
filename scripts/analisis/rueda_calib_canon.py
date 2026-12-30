import sys, json, numpy as np
sys.path.insert(0, "scripts/analisis"); sys.path.insert(0, ".")
import os; os.environ["LISTAS"] = "amplia"
import rueda as RU
from multiprocessing import Pool
real = {tuple(k): r for p_, k, r, m, sd in json.load(open("results/rueda_nulo_amplia.json"))}
pares = [("apostoles_canon", "santas_canon", "glyph"), ("horas12_la", "horas_canonicas", "glyph")]
N = int(os.environ.get("N", "300"))
with Pool(3) as p:
    res = p.map(RU.tarea_nulo, [(a, b, e, 1000 + s) for a, b, e in pares for s in range(N)], chunksize=10)
for a, b, e in pares:
    v = np.array([r[4] for r in res if r[:3] == (a, b, e)]); st = real[(a, b, e)][0]
    print(a, b, e, f"real {st:.1f}  nulo {v.mean():.1f}±{v.std():.1f}  p = {(1 + (v <= st).sum()) / (len(v) + 1):.4f}  (n={len(v)})", flush=True)
