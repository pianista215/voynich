"""E87 (usuario, 2026-12-20): como los «cribs» de Turing, ¿empiezan igual los párrafos o las páginas (Recipe, Item, In nomine…)? -> results/formulas.md
Se compara cuánto se parecen entre sí los comienzos (sin espacios): % de parejas con los mismos N primeros signos, y cuántas veces sale el comienzo más
común. Referencia: comienzos de las demás líneas de los mismos párrafos. También sin la letra alta inicial (p, t, k, f), que puede ser adorno."""
import sys
from collections import Counter
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT))
from voynich import ocultos as oc  # noqa: E402
from voynich.tokenize import tokenize  # noqa: E402
rng = np.random.default_rng(0)
def ini(ws, quita):
    if "?" in "".join(ws[:3]): return None
    g = tuple(x for w in ws for x in tokenize(w, "glyph"))
    return g[1:] if quita and g and g[0] in "ptkf" else g
def par(X, n):
    c = Counter(x[:n] for x in X if len(x) >= n); m = sum(c.values()); return 100 * sum(k * (k - 1) for k in c.values()) / max(1, m * (m - 1))
o = ["# E87 · ¿Hay una fórmula de arranque?", "", "| dónde | letra alta inicial | comienzos | signos | parejas iguales | en las otras líneas | p | comienzo más común |", "|---|---|---|---|---|---|---|---|"]; det = []
for s in "AB":
    T = oc.texto(s); pa = [p for pg in T for p in pg if len(p) > 1]; G = {"párrafo": [p[0] for p in pa], "página": [pg[0][0] for pg in T if pg and pg[0]]}; otras = [l for p in pa for l in p[1:]]
    for d, L in G.items():
        for q in (False, True):
            X = [x for x in (ini(l, q) for l in L) if x]; R = [x for x in (ini(l, q) for l in otras) if x]
            for n in (3, 5, 8):
                v = par(X, n); z = np.array([par([R[i] for i in rng.choice(len(R), len(X), replace=False)], n) for _ in range(500)]); c, k = Counter(x[:n] for x in X).most_common(1)[0]
                o.append(f"| {s}, {d} | {'quitada' if q else 'puesta'} | {len(X)} | {n} | {v:.2f} % | {z.mean():.2f} ± {z.std():.2f} % | {(1+(z>=v).sum())/501:.3f} | {''.join(c)} ×{k} |")
        for j in range(3):
            C = Counter(l[j] for l in L if len(l) > j and "?" not in l[j]); det.append(f"- {s}, {d}, palabra {j+1}: " + ", ".join(f"`{w}` {k}" for w, k in C.most_common(5)) + f" (de {sum(C.values())}; {len(C)} distintas)")
        C = Counter(tuple(l[:2]) for l in L if "?" not in "".join(l[:2])); det.append(f"- {s}, {d}, dos primeras palabras repetidas: " + (", ".join(f"`{' '.join(w)}` {k}" for w, k in C.most_common(4) if k > 1) or "ninguna"))
        C = Counter(l[0][0] for l in L); det.append(f"- {s}, {d}, primer signo: " + ", ".join(f"{w} {100*k/len(L):.0f} %" for w, k in C.most_common(6)))
o += ["", "## Palabras", ""] + det; (ROOT / "results/formulas.md").write_text("\n".join(o) + "\n"); print("\n".join(o))
