"""E127 · Los 12 rótulos junto a las CARAS de f67r2 (usuario 2026-12-30: "centrarse en la parte derecha donde hay dos caras rojas y dos blancas y luego se
van alternando. El texto justo debajo de las caras. ¿Se parece algo entre ellos?").
Foto: archive.org voynich-manuscript-fhd, Voynich-New-121.jpg (f67r1 + f67r2). Correspondencia cara -> rótulo comprobada a ojo: los loci Ls de ZL van
uno junto a cada cara, en el sentido del reloj desde las 9 (qotoear). Color de la media luna anotado a ojo (R = roja, B = blanca/ocre):
  R B R B R B B R R B R B   (las dos blancas y las dos rojas seguidas están a la derecha, de las 2 a las 5).
Preguntas: (1) ¿se parecen los 12 rótulos entre sí más que 12 rótulos cualesquiera del manuscrito?; (2) ¿se parecen más los del MISMO color?
(enumeración exacta de los 924 repartos 6/6); (3) ¿se parecen más los VECINOS en el círculo? (4) ¿dónde más aparecen estas palabras?
Distancia: edición sobre glifos (tokenize 'glyph') normalizada por el largo mayor; también bigramas de glifos compartidos (Jaccard). Con y sin letra alta.
Uso: .venv/bin/python scripts/analisis/caras_f67r2.py -> results/caras_f67r2.md
"""
import itertools
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from voynich import limpia  # noqa: E402
from voynich.search import pages  # noqa: E402
from voynich.tokenize import tokenize  # noqa: E402

COLOR = "RBRBRBBRRBRB"


def limpio(lbl):
    return re.sub(r"[^a-z]", "", lbl)


def glif(w, sm=False):
    if sm:
        w = limpia.sin_mayuscula(w)
    return tuple(tokenize(w, "glyph"))


def ed(a, b):
    n, m = len(a), len(b)
    D = np.zeros((n + 1, m + 1))
    D[:, 0] = range(n + 1)
    D[0, :] = range(m + 1)
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            D[i, j] = min(D[i - 1, j] + 1, D[i, j - 1] + 1, D[i - 1, j - 1] + (a[i - 1] != b[j - 1]))
    return D[n, m] / max(n, m, 1)


def jac(a, b):
    A, B = set(zip(a, a[1:])), set(zip(b, b[1:]))
    return 1 - len(A & B) / max(1, len(A | B))


def matriz(G, d):
    n = len(G)
    M = np.zeros((n, n))
    for i in range(n):
        for j in range(i + 1, n):
            M[i, j] = M[j, i] = d(G[i], G[j])
    return M


def media(M, pares):
    return float(np.mean([M[i, j] for i, j in pares]))


def main():
    P = {f: p for f, p in pages().items() if not f.startswith("C_")}   # sin las páginas virtuales (combinaciones)
    L2 = [l for t, l in P["f67r2"].items if t == "L"]
    caras = L2[19:31]
    assert caras[0] == "qotoear" and caras[-1] == "okodar"
    pal = [limpio(x) for x in caras]
    # rótulos de referencia: todos los rótulos (L) de 1-2 palabras de la sección astronómica/cosmológica/zodiaco (f67-f73, f85-f86), sin estos 12
    ref = []
    for f, p in P.items():
        mm = re.match(r"f(\d+)", f)
        num = int(mm.group(1)) if mm else 0
        if (67 <= num <= 73 or 85 <= num <= 86) and p.illustration in "ACZS":
            for t, l in p.items:
                if t == "L" and l not in caras and 1 <= len(l.split(".")) <= 2 and len(limpio(l)) >= 4:
                    ref.append(limpio(l))
    # palabras del texto corrido (párrafos) como segunda referencia
    txt = [w for p in P.values() for t, l in p.items if t == "P" for w in re.split(r"[.,]", l) if len(w) >= 4 and re.fullmatch("[a-z]+", w)]
    rng = np.random.default_rng(0)
    o = ["# E127 · Los 12 rótulos junto a las caras de f67r2: ¿se parecen entre sí?", "",
         "Foto: archive.org `voynich-manuscript-fhd`, Voynich-New-121.jpg. Orden: en el sentido del reloj desde las 9; color de la media luna a ojo.", "",
         "| # | rótulo | color | vecino siguiente |", "|---|---|---|---|"]
    for i, (w, c) in enumerate(zip(caras, COLOR)):
        o.append(f"| {i + 1} | {w} | {'roja' if c == 'R' else 'blanca'} | {caras[(i + 1) % 12]} |")
    todos = list(itertools.combinations(range(12), 2))
    for sm in (False, True):
        G = [glif(w, sm) for w in pal]
        o += ["", f"## {'Sin' if sm else 'Con'} letra alta inicial", ""]
        for nom, d in (("edición", ed), ("bigramas (1 − Jaccard)", jac)):
            M = matriz(G, d)
            real = media(M, todos)
            # (1) frente a 12 rótulos cualesquiera de la sección y 12 palabras del texto
            res = {}
            for rn, pool in (("rótulos astronómicos", ref), ("palabras del texto", txt)):
                v = []
                for _ in range(2000):
                    S = [glif(pool[k], sm) for k in rng.choice(len(pool), 12, replace=False)]
                    v.append(media(matriz(S, d), todos))
                v = np.array(v)
                res[rn] = (v.mean(), v.std(), float(np.mean(v <= real)))
            # (2) mismo color frente a distinto color: los 924 repartos 6/6
            def dif(col):
                mis = [(i, j) for i, j in todos if col[i] == col[j]]
                dis = [(i, j) for i, j in todos if col[i] != col[j]]
                return media(M, dis) - media(M, mis)
            r2 = dif(COLOR)
            alls = []
            for S in itertools.combinations(range(12), 6):
                col = ["R" if k in S else "B" for k in range(12)]
                alls.append(dif(col))
            alls = np.array(alls)
            # (3) vecinos en el círculo frente al resto (giro de las etiquetas: 12 giros x 2 sentidos; y 5000 órdenes al azar)
            vec = [(i, (i + 1) % 12) for i in range(12)]
            r3 = media(M, vec)
            ordn = []
            for _ in range(5000):
                pm = rng.permutation(12)
                ordn.append(media(M, [(pm[i], pm[(i + 1) % 12]) for i in range(12)]))
            ordn = np.array(ordn)
            o += [f"**Distancia {nom}** (0 = iguales, 1 = nada en común)", "",
                  f"- Media entre los 12 rótulos: **{real:.3f}**. 12 rótulos astronómicos al azar: {res['rótulos astronómicos'][0]:.3f} ± {res['rótulos astronómicos'][1]:.3f} "
                  f"(p de parecerse tanto = {res['rótulos astronómicos'][2]:.3f}); 12 palabras del texto: {res['palabras del texto'][0]:.3f} ± {res['palabras del texto'][1]:.3f} "
                  f"(p = {res['palabras del texto'][2]:.3f}).",
                  f"- Distinto color − mismo color: {r2:+.3f} (positivo = los del mismo color se parecen más); p exacto entre los 924 repartos 6/6 = {np.mean(alls >= r2):.3f}.",
                  f"- Vecinos en el círculo: {r3:.3f} frente a {ordn.mean():.3f} ± {ordn.std():.3f} en órdenes al azar (p = {np.mean(ordn <= r3):.3f}).", ""]
            if nom == "edición":
                pares = sorted((M[i, j], caras[i], caras[j], COLOR[i] + COLOR[j]) for i, j in todos)[:8]
                o += ["Parejas más parecidas: " + "; ".join(f"{a} ~ {b} ({c}, {x:.2f})" for x, a, b, c in pares), ""]
            print(sm, nom, real, res, r2, np.mean(alls >= r2), r3, np.mean(ordn <= r3), flush=True)
    # (4) dónde más aparecen
    donde = defaultdict(Counter)
    for f, p in P.items():
        for t, l in p.items:
            for w in re.split(r"[.,]", l):
                donde[w][(f, t)] += 1
    o += ["## ¿Dónde más aparecen? (palabra exacta, en todo el manuscrito ZL)", "", "| rótulo | color | apariciones | dónde (folio, tipo) |", "|---|---|---|---|"]
    for w, c in zip(caras, COLOR):
        partes = [x for x in re.split(r"[.,]", w) if x]
        for x in partes:
            cn = donde[x]
            tot = sum(cn.values())
            lugares = ", ".join(f"{f}{'' if t == 'P' else '·' + t} ×{k}" if k > 1 else f"{f}{'' if t == 'P' else '·' + t}" for (f, t), k in cn.most_common(8))
            o.append(f"| {x}{' (de ' + w + ')' if len(partes) > 1 else ''} | {'roja' if c == 'R' else 'blanca'} | {tot} | {lugares}{' …' if len(cn) > 8 else ''} |")
    (ROOT / "results/caras_f67r2.md").write_text("\n".join(o) + "\n")
    print("\n".join(o))


if __name__ == "__main__":
    main()
