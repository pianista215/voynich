"""E126d · control positivo de potencia: ¿qué diferencia de vocabulario entre colores detectaría la prueba de E126d con estos grupos reales?
Se inyecta un "dialecto" en los grupos ROJOS: cada palabra de las 150 más frecuentes se cambia, con probabilidad q, por su pareja en un emparejamiento fijo al azar
de esas palabras (misma frecuencia global aproximada, distinto uso por color). Se cuenta en cuántas semillas la divergencia de palabras sale p <= 0,05
(permutaciones dentro de página, 200). Uso: .venv/bin/python scripts/analisis/estrellas2_control.py -> results/estrellas2_control.md
"""
import sys
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/analisis"))
import estrellas as E  # noqa: E402
import estrellas2 as E2  # noqa: E402


def main():
    G0 = E2.grupos()
    frec = Counter(w for g in G0 for w in E.palabras(g["texto"], True))
    top = [w for w, _ in frec.most_common(150)]
    o = ["# E126d · Control positivo de potencia (dialecto inyectado en los grupos rojos)", "",
         "| conjunto | q (fracción de palabras frecuentes cambiadas) | semillas con p ≤ 0,05 |", "|---|---|---|"]
    for nom, sel in (("23 páginas", lambda g: True), ("6 nuevas", lambda g: g["f"] in E2.NUEVAS)):
        for q in (0.05, 0.1, 0.2, 0.3):
            ok = 0
            for s in range(8):
                rng = np.random.default_rng(100 + s)
                perm = list(rng.permutation(top)); par = {}
                for a, b in zip(perm[::2], perm[1::2]):
                    par[a] = b; par[b] = a
                G = []
                for g in G0:
                    if not sel(g):
                        continue
                    t = g["texto"]
                    if g["col"] == "R":
                        ws = t.replace(",", ".").split(".")
                        ws = [par[w] if w in par and rng.random() < q else w for w in ws]
                        t = ".".join(ws)
                    G.append(dict(g, texto=t))
                real, n1, _, _, _ = E2.prueba(G, [True] * len(G), True, rng, nperm=200)
                ok += np.mean(n1["palabras"] >= real["palabras"]) <= 0.05
            o.append(f"| {nom} | {q} | {ok}/8 |")
            print(o[-1], flush=True)
    (ROOT / "results/estrellas2_control.md").write_text("\n".join(o) + "\n")


if __name__ == "__main__":
    main()
