"""E74: ¿cifrado en que cada signo depende del signo cifrado ANTERIOR? (clave florentina de Piero Capponi, h. 1487:
c_i = c_{i-1} + 1 + p_i; Vito, HistoCrypt 2025.) Si fuera así, cada fila P(signo | anterior) sería la MISMA distribución con los
signos cambiados de sitio -> todas las filas con la misma entropía y el mismo perfil ordenado, sea cual sea el orden del alfabeto.
Medida: dispersión de la entropía por fila y distancia entre perfiles ordenados, solo dentro de la línea, filas con >= 300 casos.
Control positivo: latín cifrado con esa regla. Controles negativos: latín sin cifrar y latín con sustitución simple (idéntico)."""
import sys
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT))
from voynich import pareja  # noqa: E402
from voynich.tokenize import tokenize  # noqa: E402

def filas(L, minimo=300):
    T = defaultdict(Counter)
    for ln in L:
        for a, b in zip(ln, ln[1:]): T[a][b] += 1
    K = len({x for ln in L for x in ln}); rng = np.random.default_rng(0); P = []; ns = []
    for a, c in T.items():
        v = np.array(sorted(c.values(), reverse=True), float)
        if v.sum() < minimo: continue
        # misma n en todas las filas: submuestreo a `minimo` (media de 50) para no confundir tamaño con entropía
        S = -np.sort(-rng.multinomial(minimo, v / v.sum(), 50), axis=1).mean(0) / minimo
        P.append(np.pad(S, (0, K - len(S)))); ns.append(v.sum())
    P = np.array(P); ns = np.array(ns); w = ns / ns.sum(); m = w @ P
    H = -(P * np.log2(np.maximum(P, 1e-12))).sum(1)
    return len(P), w @ H, np.sqrt(w @ (H - w @ H) ** 2), H.min(), H.max(), w @ (0.5 * np.abs(P - m).sum(1))

def florentino(L, n=24):
    out = []
    for ln in L:
        c = -1; o = []
        for p in ln: c = (c + 1 + p) % n; o.append(c)
        out.append(o)
    return out

R = {}
txt = (ROOT / "data/lang/la/corpus.txt").read_text()[:900_000]
from voynich.langmodel import ALPHABET  # noqa: E402
ix = {c: i for i, c in enumerate(ALPHABET)}; s = [ix[c] for c in txt if c in ix][:150_000]
lat = [s[i:i + 45] for i in range(0, len(s), 45)]
R["latín sin cifrar"] = filas(lat); R["latín, cifrado florentino (control +)"] = filas(florentino(lat))
for sec in ("A", "B"):
    W = pareja.voynich_lines(sec)
    for esq in ("glyph", "verbose"):
        L = []
        for ln in W:
            cur = []
            for w in ln:
                if w is None: L.append(cur); cur = []
                else: cur += list(tokenize(w, esq))
            L.append(cur)
        R[f"Voynich {sec}, {esq}"] = filas(L)
o = ["# E74 · ¿Depende cada signo del signo cifrado anterior? (regla florentina)", "", "| texto | filas | entropía media | dispersión | mín | máx | distancia entre perfiles |", "|---|---|---|---|---|---|---|"]
o += [f"| {k} | {r[0]} | " + " | ".join(f"{x:.2f}" for x in r[1:]) + " |" for k, r in R.items()]
(ROOT / "results/estado.md").write_text("\n".join(o) + "\n"); print("\n".join(o))
