"""E126b · RÓTULOS EN CÍRCULO = lista conocida en orden (idea de imagen, usuario 2026-12-30: "igual hay algo en la imagen que no estamos viendo").
f67r1 tiene 12 rótulos en los radios de un círculo de 12 sectores y f67r2 12 rótulos alrededor de otro: lo natural en un diagrama de 12 es MESES o SIGNOS
del zodiaco, en orden circular (empezando en cualquier sitio y en cualquier sentido). Si es así, UNA sola clave (glifo → letra o nulo, letras que el
escriba se salta = abreviatura) debe llevar los 12 rótulos a los 12 nombres con una rotación y un sentido concretos.
Medida: alineamiento con EM duro (Viterbi) de los 12 pares a la vez; coste = −log verosimilitud de la clave común + letras saltadas. Para cada lista y lengua
se prueban las 24 rotaciones/sentidos y 40 órdenes al azar de la MISMA lista (también con 24 rotaciones cada uno): z del orden real frente a ellos. (Primera versión con
listas falsas del corpus descartada: meses y signos comparten terminaciones y encajan mejor que cualquier lista al azar, z 2-5 en todo.)
Control positivo: los meses de una lengua cifrados con una clave verbosa al azar (1-2 glifos por letra, homófonos en vocales, 15 % de glifos nulos, 10 % de
letras saltadas) y rotados. Tolerancia a un glifo mal leído (decisión 17): el modelo ya admite glifos nulos y letras saltadas.
Uso: .venv/bin/python scripts/analisis/rotulos.py -> results/rotulos.md
"""
import re
import sys
from collections import defaultdict
from math import log
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from voynich.langmodel import normalize_words  # noqa: E402
from voynich.search import pages  # noqa: E402
from voynich.tokenize import tokenize  # noqa: E402

MESES = {
    "la": "ianuarius februarius martius aprilis maius iunius iulius augustus september october nouember december",
    "la_abl": "ianuario februario martio aprili maio iunio iulio augusto septembri octobri nouembri decembri",
    "it": "gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre",
    "ca": "giner febrer marc abril maig juny juliol agost setembre octubre novembre desembre",
    "oc_zodiaco": "ienner feurier mars abril may yony julh augst septembre octembre novembre decembre",
    "osp": "enero febrero março abril mayo junio julio agosto setiembre octubre noviembre deziembre",
    "gp": "janeiro fevereiro março abril mayo junho julho agosto setembro outubro novembro dezembro",
    "fr": "janvier fevrier mars avril mai juin juillet aoust septembre octobre novembre decembre",
    "gmh": "jenner hornung merz april meie brachot hewi ougest herbest wimmat winter christmanot",
    "gmh_lat": "jenner februar merz april mai juni juli august september october november dezember",
    "enm": "januarie februarie march aprill may june julie august september october november december",
    "dum": "lauwe sporkel maerte april meie wedemaent hoymaent oustmaent herfstmaent wijnmaent slachtmaent wintermaent",
    "cs_old": "leden unor brzezen duben kweten czerwen czerwenec srpen zarzi rzijen listopad prosinec",
}
SIGNOS = {
    "la": "aries taurus gemini cancer leo uirgo libra scorpius sagittarius capricornus aquarius pisces",
    "it": "ariete toro gemelli cancro leone vergine libra scorpione sagittario capricorno aquario pesci",
    "ca": "ares taure bessons cranc leo verge libra escorpi sagitari capricorn aquari peixos",
    "osp": "aries tauro geminis cancro leon virgo libra escorpion sagitario capricornio aquario piscis",
    "fr": "mouton taureau gemeaux cancer lion vierge balance scorpion sagittaire capricorne verseau poissons",
    "gmh": "wider stier zwilling krebs lewe juncfrouwe wage scorpion schutze steinbock wazzerman vische",
    "enm": "ram bole twynnes crabbe leoun mayde balaunce scorpioun archer goot watirberere fisshes",
}


def rotulos():
    P = pages()
    f1 = [l for t, l in P["f67r1"].items if t == "R"]
    L2 = [l for t, l in P["f67r2"].items if t == "L"]
    f2 = L2[:12]
    caras = L2[19:31]      # E126b bis: los 12 rótulos junto a las caras (lunas/planetas), loci Ls de ZL (tras los 7 encabezados de sector)
    assert caras[0] == "qotoear" and caras[-1] == "okodar", caras
    if "--caras" in sys.argv:
        return {"f67r2 (12 rótulos junto a las caras)": caras}
    return {"f67r1 (12 radios)": f1, "f67r2 (12 rótulos del círculo)": f2}


def glifos(lbl, esquema):
    w = re.sub(r"[^a-z]", "", lbl.replace("?", ""))
    return tuple(tokenize(w, esquema))


# ------------------------------------------------------------------ alineamiento
# E128f (usuario 2026-12-30: "lo que pensamos que es un glifo podrían ser dos o al revés. Dos ser uno. Seamos permisivos"). Con VMS_PERMISIVO=1 el
# alineamiento admite además UN glifo → DOS letras (ligadura) y DOS glifos seguidos → UNA letra (un glifo partido en dos); cada uso paga PEN_MULTI y,
# como cualquier entrada de la clave, su coste de clave en `ajusta`. Sin la variable, el alineamiento es el de siempre (resultados anteriores intactos).
import os  # noqa: E402
PERMISIVO = os.environ.get("VMS_PERMISIVO") == "1"
PEN_MULTI = float(os.environ.get("VMS_PEN_MULTI", "3.0"))   # E128f: con 1,0 pierde potencia en el control; 3,0 ≈ estricto


def alinea(g, w, lp, salto):
    """Viterbi: glifo → letra (lp[g][x]) o nulo (lp[g][None]); letra sin glifo = salto. Devuelve (coste, pares).
    Permisivo: glifo → bigrama de letras (clave g → "xy") y pareja de glifos → letra (clave (g1, g2) → x)."""
    n, m = len(g), len(w)
    D = np.full((n + 1, m + 1), 1e18)
    B = np.zeros((n + 1, m + 1), int)
    D[0, 0] = 0
    for i in range(n + 1):
        for j in range(m + 1):
            if i == j == 0:
                continue
            best, b = 1e18, 0
            if i and j:
                c = D[i - 1, j - 1] - lp(g[i - 1], w[j - 1])
                if c < best:
                    best, b = c, 1
            if i:
                c = D[i - 1, j] - lp(g[i - 1], None)
                if c < best:
                    best, b = c, 2
            if j:
                c = D[i, j - 1] + salto
                if c < best:
                    best, b = c, 3
            if PERMISIVO:
                if i and j >= 2:
                    c = D[i - 1, j - 2] - lp(g[i - 1], w[j - 2] + w[j - 1]) + PEN_MULTI
                    if c < best:
                        best, b = c, 4
                if i >= 2 and j:
                    c = D[i - 2, j - 1] - lp((g[i - 2], g[i - 1]), w[j - 1]) + PEN_MULTI
                    if c < best:
                        best, b = c, 5
            D[i, j], B[i, j] = best, b
    pares, i, j = [], n, m
    while i or j:
        b = B[i, j]
        if b == 1:
            pares.append((g[i - 1], w[j - 1])); i -= 1; j -= 1
        elif b == 2:
            pares.append((g[i - 1], None)); i -= 1
        elif b == 4:
            pares.append((g[i - 1], w[j - 2] + w[j - 1])); i -= 1; j -= 2
        elif b == 5:
            pares.append(((g[i - 2], g[i - 1]), w[j - 1])); i -= 2; j -= 1
        else:
            j -= 1
    return D[n, m], pares


def ajusta(G, W, iters=8, alfa=0.3, salto=4.0):
    """EM duro con clave común para todos los pares. Coste final = −Σ log p(letra|glifo) + saltos + coste de la clave (entradas usadas)."""
    nl = 25
    cnt = None
    for _ in range(iters):
        if cnt is None:
            lp = lambda g, x: -log(nl)  # noqa: E731
        else:
            tot = {g: sum(c.values()) for g, c in cnt.items()}
            lp = lambda g, x: log((cnt.get(g, {}).get(x, 0) + alfa) / (tot.get(g, 0) + alfa * nl))  # noqa: E731
        nuevo = defaultdict(lambda: defaultdict(float))
        total = 0.0
        for g, w in zip(G, W):
            c, pares = alinea(g, w, lp, salto)
            total += c
            for a, b in pares:
                nuevo[a][b] += 1
        cnt = {g: dict(c) for g, c in nuevo.items()}
    claves = sum(len(c) for c in cnt.values())
    return total + 2.0 * claves


def mejor_rot(G, W):
    sc = []
    for d in (1, -1):
        for r in range(12):
            sc.append((ajusta(G, [W[(r + d * k) % 12] for k in range(12)]), d, r))
    sc.sort()
    return sc


def evalua(G, W, rng, nperm=40):
    """¿Importa el ORDEN circular? Mejor de 24 rotaciones de la lista real frente al mejor de 24 de la misma lista desordenada."""
    sc = mejor_rot(G, W)
    nul = np.array([mejor_rot(G, list(rng.permutation(W)))[0][0] for _ in range(nperm)])
    return sc, float((nul.mean() - sc[0][0]) / nul.std()), float(np.mean(nul <= sc[0][0]))


def falsas(lid, lista, n, rng):
    corpus = ROOT / f"data/lang/{lid}/corpus.txt"
    ws = corpus.read_text().split()[:400000]
    porlen = defaultdict(list)
    for w in set(ws):
        porlen[len(w)].append(w)
    out = []
    for _ in range(n):
        f = []
        for w in lista.split():
            L = len(w)
            while not porlen.get(L):
                L -= 1
            f.append(porlen[L][rng.integers(len(porlen[L]))])
        out.append(f)
    return out


def cifra(lista, rng, nulos=0.15, salta=0.10, ligas=0, parte=0.0):
    """Clave verbosa al azar: cada letra → 1-2 glifos; vocales con 2 homófonos; glifos nulos sueltos; letras saltadas.
    E128f: `ligas` bigramas frecuentes se escriben con UN glifo propio (ligadura); `parte` = probabilidad de que un glifo de un rótulo
    se lea partido en dos (error de segmentación al transcribir, siempre igual para ese glifo)."""
    sim = [f"g{i}" for i in range(30)]
    clave = {}
    for x in "abcdefghiklmnopqrstuwxyz":
        k = 2 if x in "aeiou" else 1
        clave[x] = [tuple(rng.choice(sim, rng.integers(1, 3))) for _ in range(k)]
    bis = ["us", "er", "um", "en", "on", "an", "ar", "or", "is", "es", "re", "in", "nt", "ra", "ti", "ri"]
    liga = {b: (f"L{i}",) for i, b in enumerate(rng.choice(bis, ligas, replace=False))} if ligas else {}
    partido = {x: (x + "a", x + "b") for x in sim if rng.random() < parte} if parte else {}
    out = []
    for w in lista.split():
        g, i = [], 0
        while i < len(w):
            if w[i:i + 2] in liga:
                if rng.random() >= salta:
                    g += list(liga[w[i:i + 2]])
                i += 2
                continue
            x = w[i]; i += 1
            if rng.random() < salta:
                continue
            h = clave[x]
            g += list(h[rng.integers(len(h))])
            if rng.random() < nulos:
                g.append("n" + str(rng.integers(3)))
        g2 = []
        for x in g:
            g2 += list(partido.get(x, (x,)))
        out.append(tuple(g2))
    return out


LID = {"la": "la", "la_abl": "la", "it": "it", "ca": "ca", "oc_zodiaco": "oc", "osp": "osp_xv", "gp": "gp", "fr": "fr", "gmh": "gmh", "gmh_lat": "gmh",
       "enm": "enm", "dum": "dum", "cs_old": "cs_old"}


def main():
    rng = np.random.default_rng(0)
    o = ["# E126b · Rótulos en círculo de 12 (f67r1, f67r2) = meses o signos en orden", "",
         "Coste del mejor alineamiento con UNA clave común (glifo → letra o nulo, letras saltadas) para la mejor de las 24 rotaciones/sentidos; ventaja sobre la",
         "2.ª rotación; z frente a la MISMA lista desordenada (40 órdenes al azar, también con 24 rotaciones cada uno): ¿importa el orden del círculo?;",
         "p = fracción de órdenes al azar que lo igualan. (Listas falsas de palabras del corpus NO sirven: meses y signos comparten terminaciones y encajan mejor.)", ""]
    # control positivo
    o += ["## Control positivo (meses cifrados con clave verbosa al azar y rotados)", "", "| lengua | semilla | mejor | 2.ª | z | p | ¿rotación correcta? |",
          "|---|---|---|---|---|---|---|"]
    for lid in ("la", "it", "fr"):
        W = normalize_words(MESES[lid])
        for sd in range(3):
            r = int(rng.integers(12))
            G = cifra(" ".join(W[(r + k) % 12] for k in range(12)), np.random.default_rng(100 + sd))
            sc, z, p = evalua(G, W, rng)
            fila = f"| {lid} | {sd} | {sc[0][0]:.1f} | {sc[1][0]:.1f} | {z:.1f} | {p:.3f} | {'sí' if (sc[0][1], sc[0][2]) == (1, r) else 'NO'} |"
            print(fila, flush=True)
            o.append(fila)
    o += ["", "## Voynich", "", "| rótulos | esquema | lista | lengua | mejor | 2.ª | z | p | empieza en |", "|---|---|---|---|---|---|---|---|---|"]
    for nom, lbls in rotulos().items():
        for esq in ("glyph", "eva"):
            G = [glifos(x, esq) for x in lbls]
            for tipo, D in (("meses", MESES), ("signos", SIGNOS)):
                for lid, txt in D.items():
                    lista = " ".join(normalize_words(txt))
                    if len(lista.split()) != 12:
                        print("OJO", lid, tipo, len(lista.split()))
                        continue
                    W = lista.split()
                    sc, z, p = evalua(G, W, rng)
                    ini = W[sc[0][2]] + (" →" if sc[0][1] == 1 else " ←")
                    fila = f"| {nom} | {esq} | {tipo} | {lid} | {sc[0][0]:.1f} | {sc[1][0]:.1f} | {z:.1f} | {p:.3f} | {ini} |"
                    print(fila, flush=True)
                    o.append(fila)
    (ROOT / f"results/rotulos{'_caras' if '--caras' in sys.argv else ''}.md").write_text("\n".join(o) + "\n")


if __name__ == "__main__":
    main()
