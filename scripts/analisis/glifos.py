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
            for nw, (w, (x0, x1, i, j)) in enumerate(zip(ws, cortes)):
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
                                linea=b_ + 1, nw=nw, ancho_rel=None))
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
            X.append(v); y.append(tok); g.append(t["f"]); meta.append((t["f"], t["linea"], t["palabra"], k, t["x0"] + cuts[k], t["x0"] + cuts[k + 1], t["nw"]))
    X = np.array(X); y = np.array(y); g = np.array(g)
    cnt = Counter(y)
    tipos = sorted([c for c, n in cnt.items() if n >= minimo])
    m = np.isin(y, tipos)
    X, y, g = X[m], y[m], g[m]
    meta = [mm for mm, k in zip(meta, m) if k]
    folios = sorted(set(g))
    pliegues = [folios[i::3] for i in range(3)]
    pred = np.empty(len(y), dtype=object)
    SC = np.zeros((len(y), len(tipos)))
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
        SC[te] = sc
    acc = float((pred == y).mean())
    azar = max(cnt[c] for c in tipos) / m.sum()
    clasifica.SC = SC
    return acc, azar, tipos, y, pred, meta


def lecturas(ruta, alt):
    """Líneas limpias de cada folio con la lectura alternativa `alt` (mismo orden que ivtff.parse con alt 0)."""
    from voynich import ivtff
    return {f: p.lines for f, p in ivtff.parse(ruta, alt_index=alt).items()}


def validar(tipos, y, meta, SC):
    """I0: donde los transcriptores dudan (lecturas [a:b] de ZL; ZL frente a Takahashi), ¿la imagen es más ambigua entre las dos
    lecturas que en los glifos sin duda del mismo par? Margen = puntuación(lectura usada) − puntuación(la otra)."""
    from voynich import ivtff  # noqa
    zl0 = lecturas(RAIZ / "data/raw/voynich/ZL3b-n.txt", 0)
    zl1 = lecturas(RAIZ / "data/raw/voynich/ZL3b-n.txt", 1)
    it = lecturas(RAIZ / "data/raw/voynich/IT2a-n.txt", 0)
    ti = {c: i for i, c in enumerate(tipos)}
    pos = {(m[0], m[1], m[6], m[3]): i for i, m in enumerate(meta)}
    disputas = {"ZL [a:b]": [], "ZL vs IT2a": []}
    for nombre, otra in (("ZL [a:b]", zl1), ("ZL vs IT2a", it)):
        for f in set(m[0] for m in meta):
            A = zl0.get(f, []); B = otra.get(f, [])
            if nombre == "ZL vs IT2a" and len(A) != len(B):
                continue
            for li in range(min(len(A), len(B))):
                wa = [w for w in A[li].replace(",", ".").split(".") if w]
                wb = [w for w in B[li].replace(",", ".").split(".") if w]
                if len(wa) != len(wb):
                    continue
                for nw, (u, v) in enumerate(zip(wa, wb)):
                    if u == v or "?" in u or "?" in v:
                        continue
                    tu, tv = tokenize(u, "glyph"), tokenize(v, "glyph")
                    if len(tu) != len(tv):
                        continue
                    dif = [k for k in range(len(tu)) if tu[k] != tv[k]]
                    if len(dif) != 1:
                        continue
                    k = dif[0]
                    i = pos.get((f, li + 1, nw, k))
                    if i is None or tu[k] not in ti or tv[k] not in ti:
                        continue
                    disputas[nombre].append((i, tu[k], tv[k]))
    res = {}
    for nombre, L in disputas.items():
        if not L:
            print(f"I0 {nombre}: sin casos"); continue
        dm, bm, pref, npar = [], [], 0, Counter()
        for (i, a, b) in L:
            dm.append(SC[i, ti[a]] - SC[i, ti[b]]); npar[(a, b)] += 1
            pref += SC[i, ti[b]] > SC[i, ti[a]]
        # línea base: glifos SIN disputa del mismo tipo a, frente al mismo b (mismo reparto de pares)
        disp = set(i for i, _, _ in L)
        for (a, b), n in npar.items():
            idx = [j for j in range(len(y)) if y[j] == a and j not in disp]
            mm = SC[idx, ti[a]] - SC[idx, ti[b]]
            bm.extend(list(np.random.default_rng(0).choice(mm, size=min(len(mm), 50 * n), replace=False)) if len(mm) else [])
        dm, bm = np.array(dm), np.array(bm)
        # permutación: ¿la mediana del margen disputado es menor que la de la base?
        rng = np.random.default_rng(1); todos = np.r_[dm, bm]; obs = np.median(bm) - np.median(dm); cnt = 0
        for _ in range(2000):
            rng.shuffle(todos)
            cnt += (np.median(todos[len(dm):]) - np.median(todos[:len(dm)])) >= obs
        p = (cnt + 1) / 2001
        print(f"I0 {nombre}: {len(L)} glifos en disputa; margen mediano disputados {np.median(dm):.2f} vs sin disputa {np.median(bm):.2f} "
              f"(p = {p:.4f}); la imagen prefiere la OTRA lectura en {pref / len(L):.0%} (sin disputa: {np.mean(bm < 0):.0%}). Pares: "
              + ", ".join(f"{a}/{b} {n}" for (a, b), n in npar.most_common(8)))
        res[nombre] = dict(n=len(L), margen_disputa=float(np.median(dm)), margen_base=float(np.median(bm)), p=p,
                           prefiere_otra=pref / len(L), base_otra=float(np.mean(bm < 0)), pares={f"{a}/{b}": n for (a, b), n in npar.items()})
    return res


def pipeline(folios=None):
    """Palabras -> tiras -> cortes de glifo reajustados. Devuelve (T, segs, med)."""
    datos, anch, A, yv, sol = I.procesa(folios or I.FOLIOS, dibujar=False, guardar_tinta=True)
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
    return T, segs, med


def main():
    T, segs, med = pipeline()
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
    res["validacion_I0"] = validar(tipos, y, meta, clasifica.SC)
    (OUT / "glifos.json").write_text(json.dumps(res, ensure_ascii=False))
    print("guardado", OUT / "glifos.json")


if __name__ == "__main__":
    main()
