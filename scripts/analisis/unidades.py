"""I8 (E106): ¿escribía el escriba por UNIDADES? Huecos y uniones de tinta entre glifos vecinos dentro de la palabra.

Sobre los cortes de glifo de E100 (9 fotos): en cada frontera interna de palabra, el hueco físico (columnas SIN tinta en la franja del cuerpo, dentro de
±0,3 glifos del corte) y si la tinta une los dos glifos (hueco 0).
(1) Validación de la medida: entre palabras, los espacios DUDOSOS de ZL (`,`) deben quedar entre los huecos internos y los espacios claros (`.`).
(2) Pregunta: para la MISMA pareja de glifos, ¿hay más hueco (o menos unión) cuando la frontera separa dos TROZOS de la palabra (principio | rima de
E51/E54, o cabeza | resto de split_tri) que cuando cae dentro de un trozo? Prueba por permutación del rótulo de frontera DENTRO de cada pareja.
Una diferencia clara = el escriba escribía esos trozos como unidades (segmentación del cifrado verboso). Un control: rótulos de una segmentación
al azar con el mismo número de cortes por palabra (debe dar 0).

Uso: .venv/bin/python scripts/analisis/unidades.py
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(RAIZ / "scripts/analisis"))
import glifos as G  # noqa: E402
from voynich import ivtff, pareja  # noqa: E402

OUT = RAIZ / "results/imagenes"


def frontera_hueco(t, c):
    """Hueco (en glifos EVA) en la frontera c de la tira t: la racha más larga de columnas sin tinta en el cuerpo a ±0,3 glifos."""
    w = max(2, int(0.3 * t["r"]))
    p = t["prof"][max(0, c - w): c + w + 1]
    best = run = 0
    for v in p:
        run = run + 1 if v == 0 else 0
        best = max(best, run)
    return best / t["r"]


def cortes_morfo(palabra, toks, tipo):
    """Fronteras (índice de token k: entre toks[k-1] y toks[k]) que separan trozos según `tipo` (par: principio|rima; tri: + cabeza)."""
    trozos = pareja.split_par(palabra) if tipo == "par" else pareja.split_tri(palabra)
    offs = np.cumsum([len(x) for _, x in trozos])[:-1]          # en caracteres EVA
    tk = np.cumsum([len(x) for x in toks])[:-1]                 # final de cada token en caracteres
    return {k + 1 for k, e in enumerate(tk) if e in set(offs)}


def prueba_rotulo(filas, nperm=2000, seed=0):
    """filas: (pareja, rotulo bool, hueco). Diferencia media hueco(frontera) − hueco(dentro), ponderada por pareja; nulo por permutación
    del rótulo dentro de cada pareja. También la fracción de uniones (hueco 0)."""
    por = defaultdict(list)
    for p, r, h in filas:
        por[p].append((r, h))
    pares = {p: np.array(v) for p, v in por.items() if 5 <= sum(x[0] for x in v) <= len(v) - 5}

    def est(P):
        num = den = 0.0; unum = 0.0
        for p, a in P.items():
            r = a[:, 0].astype(bool); h = a[:, 1]
            wgt = min(r.sum(), (~r).sum())
            num += wgt * (h[r].mean() - h[~r].mean()); den += wgt
            unum += wgt * ((h[r] == 0).mean() - (h[~r] == 0).mean())
        return num / max(den, 1), unum / max(den, 1)
    obs = est(pares)
    rng = np.random.default_rng(seed)
    nul = []
    for _ in range(nperm):
        Q = {}
        for p, a in pares.items():
            b = a.copy(); b[:, 0] = rng.permutation(b[:, 0]); Q[p] = b
        nul.append(est(Q))
    nul = np.array(nul)
    z = (obs[0] - nul[:, 0].mean()) / (nul[:, 0].std() + 1e-12)
    zu = (obs[1] - nul[:, 1].mean()) / (nul[:, 1].std() + 1e-12)
    return dict(pares=len(pares), n=int(sum(len(a) for a in pares.values())), dif_hueco=float(obs[0]), z_hueco=float(z),
                dif_union=float(obs[1]), z_union=float(zu))


def separadores(folio):
    """Por línea ZL (1..): lista del separador ANTES de cada palabra ('.' o ',')."""
    out = {}
    for li, ln in enumerate(ivtff.parse(RAIZ / "data/raw/voynich/ZL3b-n.txt")[folio].lines, 1):
        seps, cur = [], "."
        for tok in re.split(r"([.,])", ln):
            if tok in (".", ","):
                cur = tok
            elif tok:
                seps.append(cur); cur = "."
        out[li] = seps
    return out


def main():
    T, segs, med = G.pipeline()
    filas = []                      # (folio, palabra, k, izq, der, hueco)
    for t, cuts in segs:
        toks = t["toks"]
        for k in range(1, len(toks)):
            filas.append((t["f"], t["palabra"], k, toks[k - 1], toks[k], frontera_hueco(t, cuts[k])))
    h = np.array([f[5] for f in filas])
    print(f"{len(filas)} fronteras internas: hueco medio {h.mean():.3f} glifos, unidas (hueco 0) {np.mean(h == 0):.1%}")
    # (1) validación con los espacios de ZL entre palabras (cajas de E99)
    pal = json.load(open(OUT / "palabras.json"))["paginas"]
    entre = {".": [], ",": []}
    for f, P in pal.items():
        seps = separadores(f)
        porl = defaultdict(dict)
        for w in P["palabras"]:
            porl[w["linea_zl"]][w["n"]] = w
        for li, ws in porl.items():
            for n in sorted(ws):
                if n + 1 in ws and li in seps and n < len(seps[li]):
                    s = seps[li][n]                              # separador antes de la palabra n+1 (índice 0-based = n)
                    entre[s].append((ws[n + 1]["x0"] - ws[n]["x1"]) / P["px_por_glifo"])
    print(f"VALIDACIÓN: hueco entre palabras con espacio CLARO (.) {np.median(entre['.']):.2f} glifos (n={len(entre['.'])}); "
          f"DUDOSO (,) {np.median(entre[',']):.2f} (n={len(entre[','])}); dentro de palabra {np.median(h):.2f} (media {h.mean():.2f})")
    res = {"fronteras": len(filas), "hueco_medio": float(h.mean()), "unidas": float(np.mean(h == 0)),
           "entre_claro": float(np.median(entre["."])), "entre_dudoso": float(np.median(entre[","])) if entre[","] else None}
    # (2) frontera de trozo frente a dentro de trozo, misma pareja
    for tipo in ("par", "tri"):
        rot = []
        rng = np.random.default_rng(7); rot_azar = []
        for (f, w, k, a, b, hh) in filas:
            toks = G.tokenize(w.replace("?", ""), "glyph")
            cm = cortes_morfo(w.replace("?", ""), toks, tipo)
            rot.append((f"{a}|{b}", k in cm, hh))
        # control: misma cantidad de fronteras de trozo por palabra, puestas al azar
        porw = defaultdict(list)
        for i, (f, w, k, a, b, hh) in enumerate(filas):
            porw[(f, w, id(w))].append(i)
        lab = np.array([r[1] for r in rot]); lab_azar = lab.copy()
        idx_por_palabra = defaultdict(list)
        cur = None
        for i, (f, w, k, a, b, hh) in enumerate(filas):
            if k == 1:
                cur = i
            idx_por_palabra[cur].append(i)
        for ii in idx_por_palabra.values():
            lab_azar[ii] = rng.permutation(lab[ii])
        rot_azar = [(r[0], bool(la), r[2]) for r, la in zip(rot, lab_azar)]
        R = prueba_rotulo(rot); Ra = prueba_rotulo(rot_azar)
        print(f"TROZOS '{tipo}': {R['pares']} parejas con ambos casos, {R['n']} fronteras: hueco frontera−dentro {R['dif_hueco']:+.3f} glifos "
              f"(z={R['z_hueco']:+.1f}); unión frontera−dentro {R['dif_union']:+.1%} (z={R['z_union']:+.1f}) | control al azar: "
              f"{Ra['dif_hueco']:+.3f} (z={Ra['z_hueco']:+.1f}), {Ra['dif_union']:+.1%} (z={Ra['z_union']:+.1f})")
        res[f"trozos_{tipo}"] = R; res[f"trozos_{tipo}_azar"] = Ra
    # (3) descriptivo: parejas más y menos separadas (≥ 40 casos)
    porp = defaultdict(list)
    for (f, w, k, a, b, hh) in filas:
        porp[f"{a}|{b}"].append(hh)
    tab = sorted(((np.mean(np.array(v) > 0), np.mean(v), len(v), p) for p, v in porp.items() if len(v) >= 40), reverse=True)
    print("parejas MÁS separadas (fracción con hueco, hueco medio, n):", ", ".join(f"{p} {s:.0%}/{m:.2f}/{n}" for s, m, n, p in tab[:12]))
    print("parejas MÁS unidas:", ", ".join(f"{p} {s:.0%}/{m:.2f}/{n}" for s, m, n, p in tab[-12:]))
    res["parejas"] = {p: dict(sep=float(s), hueco=float(m), n=n) for s, m, n, p in tab}
    (OUT / "unidades.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
    print("guardado", OUT / "unidades.json")


if __name__ == "__main__":
    main()
