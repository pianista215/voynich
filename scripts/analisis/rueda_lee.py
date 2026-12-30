"""E128e · "Si la clave encaja se tiene que ver claro" (usuario 2026-12-30). Prueba fuera de muestra del ataque a la rueda.
Para las mejores parejas de `results/rueda_nulo_amplia.json`: se ajusta la clave COMÚN con las 12 caras + 8 del centro (orientación ganadora), se
toma para cada glifo su letra más probable (o nulo) y se aplica al RESTO de f67r2 (anillo rojo, párrafos de los sectores y sus encabezados), que la
clave no ha visto. Si la lectura es la verdadera, ese texto debería parecerse más a la lengua de la lista que lo que leen las claves sacadas de las
MISMAS listas barajadas (mismo procedimiento: mejores orientaciones y ajuste conjunto). Medida: legibilidad de cuadrigramas (0 = letras al azar,
1 = texto real), solo sobre los glifos que la clave conoce; se informa de la cobertura.
Uso: LISTAS=amplia nice -n 10 .venv/bin/python scripts/analisis/rueda_lee.py [N_PAREJAS=10] [NN=60]
"""
import json
import os
import sys
import time
import zlib
from collections import defaultdict
from math import log
from multiprocessing import Pool
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/analisis"))
import rotulos as R  # noqa: E402
import rueda as RU  # noqa: E402
from caras_sector import sectores  # noqa: E402
from voynich import langmodel  # noqa: E402
from voynich.langmodel import normalize_words  # noqa: E402

NP = int(os.environ.get("N_PAREJAS", "10"))
NN = int(os.environ.get("NN", "60"))


def clave(G, W, iters=8, alfa=0.3, salto=4.0):
    """Igual que rotulos.ajusta, pero devuelve la tabla glifo → letra más frecuente (None = nulo)."""
    nl, cnt = 25, None
    for _ in range(iters):
        if cnt is None:
            lp = lambda g, x: -log(nl)  # noqa: E731
        else:
            tot = {g: sum(c.values()) for g, c in cnt.items()}
            lp = lambda g, x: log((cnt.get(g, {}).get(x, 0) + alfa) / (tot.get(g, 0) + alfa * nl))  # noqa: E731
        nuevo = defaultdict(lambda: defaultdict(float))
        for g, w in zip(G, W):
            for a, b in R.alinea(g, w, lp, salto)[1]:
                nuevo[a][b] += 1
        cnt = {g: dict(c) for g, c in nuevo.items()}
    return {g: max(c, key=c.get) for g, c in cnt.items()}


def lengua(a, b):
    for nom in (a, b):
        suf = nom.split("_", 1)[1] if "_" in nom else ""
        if suf and (ROOT / "data/lang" / suf / "model.npz").exists():
            return suf
    return "la"


def resto(esq):
    rojos, bloques, _ = sectores()
    ws = [w for r in rojos for w in r] + [w for b in bloques for w in b["enc"] + b["texto"]]
    return [R.glifos(w, esq) for w in ws]


def lee(tab, H):
    txt, conoc, tot = [], 0, 0
    for g in H:
        for x in g:
            tot += 1
            if x in tab:
                conoc += 1
                if tab[x] is not None:
                    txt.append(tab[x])
    return "".join(txt), conoc / max(tot, 1)


def puntua(s, lm):
    ids = langmodel.to_ids(s)
    return langmodel.legibility(langmodel.mean_quad_score(ids, lm["quad"]), lm)


def orientada(W, o):
    d, r = o
    n = len(W)
    return [W[(r + d * k) % n] for k in range(n)]


def tarea(arg):
    a, b, esq, s = arg
    g = RU.guard()
    caras, centro = RU.rueda()
    GA = [R.glifos(x, esq) for x in caras]; GB = [R.glifos(x, esq) for x in centro]
    WA = normalize_words(RU.DOCE[a]); WB = normalize_words(RU.OCHO[b])
    if s >= 0:
        rng = np.random.default_rng(zlib.crc32(f"lee{a}{b}{esq}{s}".encode()))
        WA = list(rng.permutation(WA)); WB = list(rng.permutation(WB))
    t = time.time()
    r = RU.par(GA, GB, WA, WB)
    tab = clave(GA + GB, orientada(WA, r[4]) + orientada(WB, r[5]))
    lm = langmodel.load(ROOT / "data/lang" / lengua(a, b))
    s_txt, cob = lee(tab, resto(esq))
    g.after_launch(time.time() - t, lambda: False)
    return a, b, esq, s, puntua(s_txt, lm), cob, s_txt[:160], {"".join(k): v for k, v in tab.items()}


def tarea_control(arg):
    """Control positivo: listas latinas + un trozo de latín del tamaño del resto de f67r2, TODO con la misma clave verbosa al azar."""
    a, b, sem, salta, s = arg
    g = RU.guard()
    rng = np.random.default_rng(5000 + sem)
    WA = normalize_words(RU.DOCE[a]); WB = normalize_words(RU.OCHO[b])
    ra, rb = int(rng.integers(12)), int(rng.integers(8))
    tA = [WA[(ra + k) % 12] for k in range(12)]; tB = [WB[(rb + k) % 8] for k in range(8)]
    corp = normalize_words((ROOT / "data/lang/la/corpus.txt").read_text()[:2_000_000])
    i0 = int(rng.integers(len(corp) - 2000))
    trozo, n = [], 0
    while n < NLET:
        trozo.append(corp[i0]); n += len(corp[i0]); i0 += 1
    G = R.cifra(" ".join(tA + tB + trozo), rng, salta=salta)
    GA, GB, H = G[:12], G[12:20], G[20:]
    lm = langmodel.load(ROOT / "data/lang/la")
    if s >= 0:
        r2 = np.random.default_rng(zlib.crc32(f"ctl{a}{b}{sem}{s}".encode()))
        WA = list(r2.permutation(WA)); WB = list(r2.permutation(WB))
    t = time.time()
    r = RU.par(GA, GB, WA, WB)
    tab = clave(GA + GB, orientada(WA, r[4]) + orientada(WB, r[5]))
    txt, cob = lee(tab, H)
    g.after_launch(time.time() - t, lambda: False)
    return a, b, sem, salta, s, puntua(txt, lm), cob, txt[:100]


NLET = 0


def control():
    global NLET
    NLET = sum(len(g) for g in resto("glyph"))
    args = [(a, b, sem, sal, s) for a, b in (("meses_la", "planetas8_la"), ("vientos12_la", "vientos8_la")) for sem in range(3)
            for sal in (0.10, 0.35) for s in range(-1, 30)]
    with Pool(4) as p:
        res = p.map(tarea_control, args, chunksize=4)
    o = ["# E128e · Control positivo de la lectura fuera de muestra", "",
         f"Listas latinas + {NLET} letras de latín (≈ los glifos del resto de f67r2) cifradas con la MISMA clave verbosa al azar; la clave se ajusta solo con",
         "las 20 palabras de la rueda y se lee el trozo. Nulo: 30 claves con las listas barajadas.", "",
         "| listas | semilla | letras saltadas | legibilidad fuera | nulo | p | cobertura | comienzo |", "|---|---|---|---|---|---|---|---|"]
    for a, b in (("meses_la", "planetas8_la"), ("vientos12_la", "vientos8_la")):
        for sem in range(3):
            for sal in (0.10, 0.35):
                v = [x for x in res if x[:4] == (a, b, sem, sal) and x[4] == -1][0]
                nul = np.array([x[5] for x in res if x[:4] == (a, b, sem, sal) and x[4] >= 0])
                pf = (1 + np.sum(nul >= v[5])) / (len(nul) + 1)
                o.append(f"| {a} + {b} | {sem} | {sal} | {v[5]:.3f} | {nul.mean():.3f} ± {nul.std():.3f} | {pf:.3f} | {v[6]:.0%} | `{v[7][:60]}` |")
    (ROOT / "results/rueda_lee_control.md").write_text("\n".join(o) + "\n")
    print("\n".join(o))


def main():
    if sys.argv[1:] == ["control"]:
        return control()
    filas = json.load(open(ROOT / f"results/rueda_nulo{RU.SUF}.json"))[:NP]
    args = [(a, b, e, s) for _, (a, b, e), *_ in filas for s in range(-1, NN)]
    with Pool(4) as p:
        res = p.map(tarea, args, chunksize=4)
    o = ["# E128e · ¿Se lee el RESTO de f67r2 con la clave de la rueda? (prueba fuera de muestra)", "",
         f"Mejores {NP} parejas de `rueda_nulo{RU.SUF}.md`. Clave ajustada con las 20 palabras de la rueda (orientación ganadora), aplicada al anillo rojo",
         f"y a los párrafos y encabezados de los sectores. Nulo: {NN} claves sacadas de las MISMAS listas barajadas. Legibilidad: 0 = letras al azar, 1 = texto real.", "",
         "| lista 12 | lista 8 | esquema | lengua | p de la rueda | legibilidad fuera | nulo (media ± desv.) | p fuera | cobertura |",
         "|---|---|---|---|---|---|---|---|---|"]
    textos = []
    for p_rueda, (a, b, e), *_ in filas:
        v = [x for x in res if x[:3] == (a, b, e) and x[3] == -1][0]
        nul = np.array([x[4] for x in res if x[:3] == (a, b, e) and x[3] >= 0])
        pf = (1 + np.sum(nul >= v[4])) / (len(nul) + 1)
        o.append(f"| {a} | {b} | {e} | {lengua(a, b)} | {p_rueda:.3f} | {v[4]:.3f} | {nul.mean():.3f} ± {nul.std():.3f} | {pf:.3f} | {v[5]:.0%} |")
        textos.append(f"- **{a} + {b} ({e})**: `{v[6]}`\n  clave: {v[7]}")
    o += ["", "## Comienzo de la lectura del resto de la página con cada clave", ""] + textos
    (ROOT / f"results/rueda_lee{RU.SUF}.md").write_text("\n".join(o) + "\n")
    print("\n".join(o))


if __name__ == "__main__":
    main()
