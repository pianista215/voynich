"""E123 · ¿Se escribió por COLUMNAS y se copió por filas? (transposición de PALABRAS entre líneas; idea 2026-12-30)
Si el texto claro se escribió en una rejilla por filas y el escriba copió por columnas (o al revés), las palabras ligadas en la lengua (concordancia,
E96: el final de una palabra depende del de su vecina) quedarían UNA ENCIMA DE OTRA en líneas seguidas, no una al lado de otra.
Medida (sin clave, sin suponer el orden de las páginas: solo líneas seguidas de la misma lista, decisión 14): exceso de información mutua entre
rasgos de dos palabras — final (2 últimos glifos/letras), principio (primer glifo/letra) y palabra entera igual — para
  H: vecinas en la línea (i, i+1);  V: misma posición en líneas seguidas (desde el principio de línea);  Vf: misma posición contando desde el final;
frente al mismo rasgo con la segunda palabra tomada de OTRA línea cercana (±2..8 líneas) en la misma posición (quita lo que comparte la página).
Control positivo: latín escrito por filas en rejillas de 10 líneas × 9 palabras y copiado por columnas (V debe superar a H). Control negativo: latín seguido.
Con y sin letra alta (decisión 16), secciones B y A. Uso: .venv/bin/python scripts/analisis/vertical.py -> results/vertical.md
"""
import os
import sys
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from voynich import pareja  # noqa: E402
from voynich.tokenize import tokenize  # noqa: E402


def mi(pares):
    if len(pares) < 200:
        return float("nan")
    a = Counter(x for x, _ in pares); b = Counter(y for _, y in pares); ab = Counter(pares); n = len(pares)
    h = lambda c: -sum(v / n * np.log2(v / n) for v in c.values()) + (len(c) - 1) / (2 * n * np.log(2))  # noqa: E731
    return h(a) + h(b) - h(ab)


RASGOS = {"final": lambda w: tuple(w[-2:]), "principio": lambda w: w[0], "palabra": lambda w: tuple(w)}


def pares(L, modo, rng, desplaz=None):
    out = []
    for i, ln in enumerate(L):
        if modo == "H":
            out += [(a, b) for a, b in zip(ln, ln[1:]) if a and b]
            continue
        j = i + 1 if desplaz is None else i + desplaz[i]
        if not (0 <= j < len(L)):
            continue
        ln2 = L[j]
        n = min(len(ln), len(ln2))
        if modo == "V":
            out += [(ln[k], ln2[k]) for k in range(n) if ln[k] and ln2[k]]
        else:
            out += [(ln[-1 - k], ln2[-1 - k]) for k in range(n) if ln[-1 - k] and ln2[-1 - k]]
    return out


def mide(L, reps=5):
    rng = np.random.default_rng(0)
    r = {}
    for modo in ("H", "V", "Vf"):
        P = pares(L, modo, rng)
        for nom, f in RASGOS.items():
            real = mi([(f(a), f(b)) for a, b in P])
            if modo == "H":   # nulo: la palabra siguiente cambiada por la misma posición de otra línea cercana
                nul = []
                for _ in range(reps):
                    d = rng.choice([-8, -6, -4, -3, 3, 4, 6, 8], len(L))
                    Q = []
                    for i, ln in enumerate(L):
                        j = i + d[i]
                        if 0 <= j < len(L):
                            Q += [(a, L[j][k + 1]) for k, a in enumerate(ln[:-1]) if a and k + 1 < len(L[j]) and L[j][k + 1]]
                    nul.append(mi([(f(a), f(b)) for a, b in Q]))
            else:
                nul = [mi([(f(a), f(b)) for a, b in pares(L, modo, rng, rng.choice([-8, -6, -4, -3, 3, 4, 6, 8], len(L)))])
                       for _ in range(reps)]
            r[f"{modo}/{nom}"] = round(real - float(np.mean(nul)), 4)
        r[f"{modo}/n"] = len(P)
    return r


def latin(columnas: bool, R=10, C=9, n_pal=60000):
    w = (ROOT / "data/lang/la/corpus.txt").read_text().split()
    w = [list(x) for x in w[int(len(w) * 0.6):][:n_pal]]
    L = []
    for p in range(0, len(w) - R * C, R * C):
        G = [w[p + r * C:p + (r + 1) * C] for r in range(R)]
        L += [[G[r][c] for r in range(R)] for c in range(C)] if columnas else G
    return L


def voynich(sec):
    return [[tokenize(x, "glyph") if x else None for x in ln] for ln in pareja.voynich_lines(sec)]


def main():
    filas = [("latín seguido (control −)", latin(False)), ("latín por filas → copiado por columnas (control +)", latin(True))]
    for sm in ("", "1"):
        if sm:
            os.environ["VMS_SIN_MAYUS"] = "1"
        else:
            os.environ.pop("VMS_SIN_MAYUS", None)
        for sec in ("B", "A"):
            filas.append((f"Voynich {sec} {'sin' if sm else 'con'} letra alta", voynich(sec)))
    os.environ.pop("VMS_SIN_MAYUS", None)
    cols = [f"{m}/{r}" for m in ("H", "V", "Vf") for r in RASGOS]
    o = ["# E123 · ¿Escrito por columnas y copiado por filas? Ligazón entre palabras vecinas en la línea (H) y una encima de otra (V, Vf)", "",
         "Exceso de información mutua (bits) sobre la misma medida con la 2.ª palabra de otra línea cercana. H = vecinas en la línea; V = misma posición en",
         "la línea siguiente contando desde el principio; Vf = contando desde el final. Si el texto se hubiera copiado por columnas, V (o Vf) > H.", "",
         "| texto | " + " | ".join(cols) + " | pares H / V |", "|---|" + "---|" * (len(cols) + 1)]
    for nom, L in filas:
        r = mide(L)
        print(nom, r, flush=True)
        o.append(f"| {nom} | " + " | ".join(f"{r[c]:+.3f}" for c in cols) + f" | {r['H/n']} / {r['V/n']} |")
    (ROOT / "results/vertical.md").write_text("\n".join(o) + "\n")
    print("\n".join(o))


if __name__ == "__main__":
    main()
