"""E128b: ¿la rueda de f67r2 es SIMÉTRICA en espejo, como las formas de la luna de Isidoro?

Isidoro, Etym. III.54 (De formis lunae): bicornis, sectilis, dimidia, plena, dimidia, sectilis, bicornis
(+ III.55 interlunium) = 8 formas en círculo, con los mismos nombres a ambos lados de la llena.
Si las 8 palabras del centro (o las 12 caras) fueran una lista así, las palabras en posiciones
espejo respecto de algún eje se parecerían más entre sí que en un orden al azar.

Estadístico: para cada eje (por dos posiciones opuestas o entre posiciones), distancia media entre
parejas espejo; se toma el MEJOR eje. Nulo: las mismas palabras barajadas (también con su mejor eje).
Con y sin letra alta (decisión 16); glifos y EVA.
"""
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts" / "analisis"))

from caras_f67r2 import ed, glif, jac, limpio, matriz  # noqa: E402
from rueda import rueda  # noqa: E402
from voynich import limpia  # noqa: E402

N_PERM = 20000


def ejes(n):
    """Lista de (nombre, parejas espejo). Eje por la posición a (y a+n/2) o entre a y a+1."""
    out = []
    for a in range(n // 2):
        pares = [((a - k) % n, (a + k) % n) for k in range(1, n // 2)]
        out.append((f"por {a + 1} y {a + 1 + n // 2}", pares))
    for a in range(n // 2):
        pares = [((a - k) % n, (a + 1 + k) % n) for k in range(n // 2)]
        out.append((f"entre {a + 1}|{a + 2}", pares))
    return out


def mejor(M, E, perm=None):
    best = None
    for nom, pares in E:
        if perm is not None:
            v = float(np.mean([M[perm[i], perm[j]] for i, j in pares]))
        else:
            v = float(np.mean([M[i, j] for i, j in pares]))
        if best is None or v < best[0]:
            best = (v, nom, pares)
    return best


def prueba(W, nombre, rng, out):
    n = len(W)
    E = ejes(n)
    for sm in (False, True):
        for tok, d in (("glyph", ed), ("eva", ed), ("bigramas", jac)):
            if tok == "eva":
                G = [tuple(limpio(limpia.sin_mayuscula(w) if sm else w)) for w in W]
            else:
                G = [glif(w, sm) for w in W]
            M = matriz(G, d)
            v, nom, pares = mejor(M, E)
            nul = np.array([mejor(M, E, rng.permutation(n))[0] for _ in range(N_PERM)])
            p = (1 + np.sum(nul <= v)) / (N_PERM + 1)
            pp = ", ".join(f"{W[i]}~{W[j]}" for i, j in pares)
            out.append(f"| {nombre} | {'sin' if sm else 'con'} | {tok} | {v:.3f} | {nul.mean():.3f} | {p:.4f} | {nom}: {pp} |")


def main():
    caras, centro = rueda()
    rng = np.random.default_rng(128)
    out = ["# E128b: simetría en espejo de la rueda de f67r2 (¿formas de la luna de Isidoro?)", "",
           "Mejor eje de simetría (distancia media entre palabras en posiciones espejo; menor = más parecidas) frente a las",
           f"mismas palabras barajadas con SU mejor eje ({N_PERM} permutaciones). Posiciones en sentido horario desde las 9.", "",
           "| lista | letra alta | medida | real | nulo medio | p | eje y parejas |", "|---|---|---|---|---|---|---|"]
    prueba(centro, "centro (8)", rng, out)
    prueba(caras, "caras (12)", rng, out)
    txt = "\n".join(out) + "\n"
    (ROOT / "results" / "espejo_f67r2.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
