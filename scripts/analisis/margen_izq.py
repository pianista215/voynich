"""E108b: ¿el primer glifo de cada línea sobresale del margen izquierdo (añadido delante de un bloque alineado)?

Para cada línea (salvo la primera de cada párrafo) se toma el x0 de la primera palabra (cajas de E99) y la anchura
prevista de su primer glifo (anchos EVA ajustados en E99 × px por glifo). Dentro de cada párrafo se quita la
inclinación del margen (recta x0 ~ y por mínimos cuadrados robustos) y se ajusta
    resid_x0 = a + b · ancho_primer_glifo
b ≈ 0  -> el escriba alinea el PRIMER glifo (justificación normal).
b ≈ -1 -> alinea el SEGUNDO glifo: el primero se escribió delante, fuera del margen.
Nulo: permutar las anchuras entre líneas del mismo párrafo.

Uso: .venv/bin/python scripts/analisis/margen_izq.py   (salida en results/imagenes/margen_izq.json)
"""
from __future__ import annotations

import json
import re
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ))
LINE_RE = re.compile(r"^<(f\w+)\.(\d+),([^>]*)>\s*(.*)$")


def parrafos(folio):
    """nlinea -> (id de párrafo, es_primera)"""
    out, p = {}, 0
    for raw in open(RAIZ / "data/raw/voynich/ZL3b-n.txt", encoding="latin-1"):
        m = LINE_RE.match(raw.rstrip("\n"))
        if not m or m.group(1) != folio or len(m.group(3)) < 2 or m.group(3)[1] != "P":
            continue
        ini = "<%>" in m.group(4) or p == 0
        p += ini
        out[int(m.group(2))] = (p, ini)
    return out


def recta_robusta(y, x, it=3):
    w = np.ones_like(x)
    for _ in range(it):
        A = np.c_[np.ones_like(y), y] * w[:, None]
        c, *_ = np.linalg.lstsq(A, x * w, rcond=None)
        r = x - (c[0] + c[1] * y)
        s = 1.4826 * np.median(np.abs(r)) + 1e-6
        w = 1 / np.maximum(1, np.abs(r) / (2 * s))
    return x - (c[0] + c[1] * y)


def pendiente(r, w):
    w = w - w.mean()
    return float((w * (r - r.mean())).sum() / ((w * w).sum() + 1e-9))


def main(nperm=5000, semilla=1):
    D = json.load(open(RAIZ / "results/imagenes/palabras.json"))
    anch = D["anchos_glifo_eva"]
    rng = np.random.default_rng(semilla)
    res = {}
    for folio, P in D["paginas"].items():
        ppx = P["px_por_glifo"]
        par = parrafos(folio)
        primera = {}
        for w in P["palabras"]:
            if w["n"] == 1:
                primera[w["linea_zl"]] = w
        grupos = defaultdict(list)
        for n, w in primera.items():
            if n not in par:
                continue
            p, ini = par[n]
            if ini:
                continue
            g = w["palabra"][0]
            grupos[p].append((w["y"], w["x0"], anch.get(g, 1.0) * ppx, w["palabra"]))
        filas = []
        for p, L in grupos.items():
            if len(L) < 4:
                continue
            y, x, wd, pal = map(np.array, zip(*L))
            r = recta_robusta(y.astype(float), x.astype(float))
            b = pendiente(r, wd.astype(float))
            null = []
            for _ in range(nperm):
                null.append(pendiente(r, rng.permutation(wd.astype(float))))
            null = np.array(null)
            filas.append(dict(par=int(p), n=len(L), b=round(b, 3), p_menor=float((null <= b).mean()),
                              sd_x0=round(float(r.std()), 1), sd_x1=round(float((r + wd).std()), 1),
                              detalle=[(str(a), round(float(c), 1), round(float(d), 1)) for a, c, d in zip(pal, r, wd)]))
        # global de la página: unir párrafos (pendiente común, permutando dentro de cada párrafo)
        R, W = [], []
        for p, L in grupos.items():
            if len(L) < 4:
                continue
            y, x, wd, _ = map(np.array, zip(*L))
            r = recta_robusta(y.astype(float), x.astype(float))
            R.append(r - r.mean())
            W.append(wd.astype(float) - wd.mean())
        if R:
            Rc, Wc = np.concatenate(R), np.concatenate(W)
            b = float((Wc * Rc).sum() / (Wc * Wc).sum())
            null = []
            for _ in range(nperm):
                Wp = np.concatenate([rng.permutation(w) for w in W])
                null.append(float((Wp * Rc).sum() / (Wp * Wp).sum()))
            null = np.array(null)
            res[folio] = dict(b=round(b, 3), p_menor=float((null <= b).mean()), lineas=int(len(Rc)), parrafos=filas)
            print(f"{folio}: b={b:+.2f}  p(≤)={res[folio]['p_menor']:.3f}  lineas={len(Rc)}")
            for f in filas:
                print(f"    par {f['par']}: n={f['n']} b={f['b']:+.2f} p={f['p_menor']:.3f} sd x0 {f['sd_x0']} / x1 {f['sd_x1']}")
    (RAIZ / "results/imagenes/margen_izq.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
