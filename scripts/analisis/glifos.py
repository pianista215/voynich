"""Imágenes, paso 3b (E100): glifos dentro de cada palabra, emparejados con ZL (tokenización `glyph`: ch, sh, cth, ckh... = 1 glifo).

Para cada palabra colocada por imagen.py (E99): perfil de tinta por columna en la franja del CUERPO (las letras altas rebosan por arriba
y tapan a las vecinas) y programación dinámica que elige los cortes: columnas con poca tinta + ancho típico de cada glifo (reajustado
en varias vueltas). Comprobación: un clasificador por forma (centroide más cercano, validación cruzada por páginas) debe acertar el tipo
de glifo mucho más con estos cortes que con cortes a partes iguales y que el azar. Sus confusiones (a↔o, e↔c, r↔s...) miden cuánto
puede equivocarse la transcripción (decisión 17).

Uso: .venv/bin/python scripts/analisis/glifos.py
"""
from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from PIL import Image

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(RAIZ / "scripts/analisis"))
import imagen as I  # noqa: E402
from voynich.tokenize import tokenize  # noqa: E402

OUT = RAIZ / "results/imagenes"
FW, FH = 12, 24          # tamaño del descriptor de forma


def tiras(datos, anchos):
    """Por palabra: perfil de tinta del cuerpo por columna y recorte de la palabra (enderezado columna a columna)."""
    out = []
    for f, D in datos.items():
        ink = D["ink"]; hcu = D["hcu"]; lins = D["lins"]
        for (a_, b_, ws, cortes) in D["pal"]:
            L = lins[a_]
            for w, (x0, x1, i, j) in zip(ws, cortes):
                pred = D["r"] * sum(anchos.get(c, 1.0) for c in w)
                if not (0.75 <= (x1 - x0) / pred <= 1.33):
                    continue
                xs = np.arange(int(x0) - 2, int(x1) + 3)
                yc = L["y_de"](xs.astype(float), L["yp"])
                # recentrado: fila de máxima densidad de tinta (cuerpo) dentro de ±0,45 pasos, con la forma de la curva
                win = int(0.9 * D["paso"])
                acum = np.zeros(2 * win + 1)
                for k, x in enumerate(xs):
                    t = int(yc[k]) - win
                    col = ink[max(t, 0):t + 2 * win + 1, x]
                    acum[:len(col)] += col
                sm = np.convolve(acum, np.ones(int(hcu)) / hcu, "same")
                lo, hi = win - int(0.45 * D["paso"]), win + int(0.45 * D["paso"])
                yc = yc + (lo + int(np.argmax(sm[lo:hi + 1])) - win)
                arr = np.zeros((int(2.8 * hcu), len(xs)), bool)        # de 1,7 cuerpos por arriba a 1,1 por abajo
                top = (yc - 1.7 * hcu).astype(int)
                for k, x in enumerate(xs):
                    t = max(top[k], 0)
                    col = ink[t:t + arr.shape[0], x]
                    arr[:len(col), k] = col
                c0 = int(1.7 * hcu - 0.55 * hcu); c1 = int(1.7 * hcu + 0.55 * hcu)
                prof = arr[c0:c1].sum(0).astype(float)
                ws_ = w.replace("?", "")
                if not ws_:
                    continue
                toks = tokenize(ws_, "glyph")
                out.append(dict(f=f, palabra=w, toks=toks, prof=prof, arr=arr, x0=int(xs[0]), hcu=hcu, r=D["r"],
                                linea=b_ + 1, ancho_rel=None))
    return out


def corta(prof, mus, hcu, alfa=3.0, beta=1.0):
    """Cortes c0=0<...<cn=W: alfa·log²(ancho/mu) + beta·tinta(corte)/cuerpo. Vectorizado por glifo."""
    W = len(prof); n = len(mus)
    if W < n * 2:
        return None
    cut = beta * np.convolve(prof, [0.25, 0.5, 0.25], "same") / hcu
    INF = 1e18
    F = np.full(W + 1, INF); F[0] = 0.0
    back = []
    idx = np.arange(W + 1)
    for k in range(n):
        d = idx[None, :] - idx[:, None]                # j - i
        with np.errstate(divide="ignore", invalid="ignore"):
            cw = alfa * np.log(np.where(d > 0, d, 1) / mus[k]) ** 2
        cw[d < max(2, 0.25 * mus[k])] = INF
        cw[d > 3.0 * mus[k] + 4] = INF
        tot = F[:, None] + cw
        if k < n - 1:
            tot = tot + np.r_[cut, 0][None, :]
        b = np.argmin(tot, 0)
        F = tot[b, idx]
        back.append(b)
    if F[W] >= INF:
        return None
    cuts = [W]; j = W
    for k in range(n - 1, -1, -1):
        j = back[k][j]; cuts.append(j)
    return cuts[::-1]


def descriptor(arr, a, b, r):
    """Ventana de ANCHO FIJO (1,4 glifos EVA) centrada en el glifo, sin estirar; más el ancho del corte."""
    if b <= a:
        return None
    c = (a + b) / 2; half = int(0.7 * r)
    pad = np.pad(arr, ((0, 0), (half + 2, half + 2)))
    sub = pad[:, int(c) + 2: int(c) + 2 + 2 * half]
    im = Image.fromarray((sub * 255).astype(np.uint8)).resize((FW, FH), Image.BILINEAR)
    v = np.asarray(im, float).ravel() / 255.0
    return np.r_[v, 3 * (b - a) / r]


def segmenta(T, mus_px, uniforme=False):
    segs = []
    for t in T:
        W = len(t["prof"])
        n = len(t["toks"])
        if uniforme:
            cuts = list(np.linspace(0, W, n + 1).astype(int))
        else:
            mus = np.array([mus_px(tok, t) for tok in t["toks"]], float)
            mus = mus * (W / mus.sum())                         # el ancho total lo fija la palabra
            cuts = corta(t["prof"], mus, t["hcu"])
            if cuts is None:
                continue
        segs.append((t, cuts))
    return segs


def clasifica(segs, minimo=40):
    """Centroide más cercano con validación cruzada por páginas (A: f58r/f58v; B: recetas, dos mitades)."""
    X, y, g, meta = [], [], [], []
    for t, cuts in segs:
        for k, tok in enumerate(t["toks"]):
            v = descriptor(t["arr"], cuts[k], cuts[k + 1], t["r"])
            if v is None:
                continue
            X.append(v); y.append(tok); g.append(t["f"]); meta.append((t["f"], t["linea"], t["palabra"], k, t["x0"] + cuts[k], t["x0"] + cuts[k + 1]))
    X = np.array(X); y = np.array(y); g = np.array(g)
    cnt = Counter(y)
    tipos = sorted([c for c, n in cnt.items() if n >= minimo])
    m = np.isin(y, tipos)
    X, y, g = X[m], y[m], g[m]
    meta = [mm for mm, k in zip(meta, m) if k]
    folios = sorted(set(g))
    pliegues = [folios[i::3] for i in range(3)]
    pred = np.empty(len(y), dtype=object)
    for pl in pliegues:
        te = np.isin(g, pl); tr = ~te
        # discriminante lineal: covarianza intra-clase común (regularizada)
        mu = X[tr].mean(0)
        C = np.array([X[tr & (y == c)].mean(0) for c in tipos])
        R = X[tr] - C[np.searchsorted(tipos, y[tr])]
        S = R.T @ R / len(R) + 0.05 * np.eye(X.shape[1])
        Si = np.linalg.inv(S)
        wC = C @ Si; b0 = -0.5 * (wC * C).sum(1)
        sc = X[te] @ wC.T + b0
        pred[te] = np.array(tipos)[sc.argmax(1)]
    acc = float((pred == y).mean())
    azar = max(cnt[c] for c in tipos) / m.sum()
    return acc, azar, tipos, y, pred, meta


def main():
    datos, anch, A, yv, sol = I.procesa(I.FOLIOS, dibujar=False, guardar_tinta=True)
    T = tiras(datos, anch)
    print(f"{len(T)} palabras con tira", flush=True)
    # anchos iniciales por glifo (px) = media global; luego se reajustan con las medianas medidas (en px/glifo de la página)
    med = defaultdict(lambda: 1.0)
    for it in range(4):
        segs = segmenta(T, lambda tok, t: med[tok] * t["r"])
        acum = defaultdict(list)
        for t, cuts in segs:
            for k, tok in enumerate(t["toks"]):
                acum[tok].append((cuts[k + 1] - cuts[k]) / t["r"])
        nuevo = defaultdict(lambda: 1.0)
        for tok, v in acum.items():
            if len(v) >= 10:
                nuevo[tok] = float(np.median(v))
        med = nuevo
        print(f"vuelta {it}: {len(segs)} palabras cortadas; anchos (glifo/px-EVA): " +
              " ".join(f"{k}:{v:.2f}" for k, v in sorted(med.items(), key=lambda kv: -len(acum[kv[0]]))[:22]), flush=True)
    acc, azar, tipos, y, pred, meta = clasifica(segs)
    segs_u = segmenta(T, None, uniforme=True)
    acc_u, _, _, _, _, _ = clasifica(segs_u)
    print(f"\nCLASIFICADOR por forma ({len(tipos)} tipos con ≥ 40 ejemplos, validación cruzada por páginas): "
          f"cortes DP {acc:.1%} | cortes a partes iguales {acc_u:.1%} | azar (clase mayoritaria) {azar:.1%}")
    # confusiones
    conf = Counter(zip(y, pred))
    tot = Counter(y)
    print("aciertos por tipo:", ", ".join(f"{c} {conf[(c, c)] / tot[c]:.0%} ({tot[c]})" for c in tipos))
    pares = sorted(((n / tot[a], a, b, n) for (a, b), n in conf.items() if a != b), reverse=True)[:15]
    print("confusiones más frecuentes (transcrito → parece):", ", ".join(f"{a}→{b} {p:.0%}" for p, a, b, n in pares))
    res = dict(precision_dp=acc, precision_uniforme=acc_u, azar=azar, tipos=tipos,
               anchos=dict(med), aciertos={c: conf[(c, c)] / tot[c] for c in tipos}, n={c: tot[c] for c in tipos},
               confusiones=[dict(transcrito=a, parece=b, frac=round(p, 4), n=n) for p, a, b, n in pares],
               glifos=[dict(folio=m[0], linea=m[1], palabra=m[2], k=m[3], x0=int(m[4]), x1=int(m[5]), transcrito=yy, parece=str(pp))
                       for m, yy, pp in zip(meta, y, pred)])
    (OUT / "glifos.json").write_text(json.dumps(res, ensure_ascii=False))
    print("guardado", OUT / "glifos.json")


if __name__ == "__main__":
    main()
