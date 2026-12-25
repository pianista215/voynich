"""Imágenes del MS 408: tinta, bloque de texto, líneas y palabras, emparejadas con la transcripción ZL.

Paso 3 del plan de imágenes (BITACORA, tarea "IMÁGENES"): posición x-y de cada línea y palabra, y después de cada glifo.
Imágenes: data/raw/imagenes/ia_fhd/<folio>.jpg (fotos Beinecke 2014, ~2650x3750 px).

Uso: .venv/bin/python scripts/analisis/imagen.py [folio ...] [--dibuja]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from scipy.signal import find_peaks
from skimage.filters import threshold_sauvola

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ))
from voynich import ivtff  # noqa: E402

IMG = RAIZ / "data/raw/imagenes/ia_fhd"
OUT = RAIZ / "results/imagenes"
SCR = Path("/tmp/claude-1000/s/881351691983/scratchpad")
FOLIOS = ["f58r", "f58v", "f104v", "f105r", "f106r", "f106v", "f107r", "f111r", "f112v"]


def carga(folio):
    im = np.asarray(Image.open(IMG / f"{folio}.jpg").convert("RGB")).astype(np.float32)
    return im


def tinta(im):
    g = im.mean(2)
    t = threshold_sauvola(g, window_size=51, k=0.2)
    # pergamino (sin fondo negro ni bordes): a 1/8 de escala, rellenar los huecos de la tinta ANTES de erosionar
    peq = g[::8, ::8] > 110
    peq = ndi.binary_fill_holes(ndi.binary_closing(peq, iterations=3))
    lab, n = ndi.label(peq)
    if n:
        peq = lab == (1 + int(np.argmax(ndi.sum(peq, lab, range(1, n + 1)))))
    peq = ndi.binary_erosion(peq, iterations=5)
    perg = np.kron(peq, np.ones((8, 8), bool))[: g.shape[0], : g.shape[1]]
    perg = np.pad(perg, ((0, g.shape[0] - perg.shape[0]), (0, g.shape[1] - perg.shape[1])))
    ink = (g < t) & (g < 165) & perg
    ink = ndi.binary_opening(ink, structure=np.ones((2, 2)))
    return ink, g


def componentes(ink):
    lab, n = ndi.label(ink, structure=np.ones((3, 3)))
    objs = ndi.find_objects(lab)
    area = ndi.sum(ink, lab, index=np.arange(1, n + 1))
    comps = []
    for i, sl in enumerate(objs):
        h = sl[0].stop - sl[0].start
        w = sl[1].stop - sl[1].start
        comps.append((i + 1, sl[0].start, sl[0].stop, sl[1].start, sl[1].stop, int(area[i]), h, w))
    return lab, comps


def bloque(ink, comps):
    """Rectángulo del texto principal: zona densa de componentes de tamaño de glifo."""
    H, W = ink.shape
    m = np.zeros_like(ink)
    for (_, y0, y1, x0, x1, a, h, w) in comps:
        if 25 <= a <= 6000 and h < 160 and w < 400:
            m[y0:y1, x0:x1] = True
    colx = ndi.uniform_filter1d(m.mean(0), 40)
    rowy = ndi.uniform_filter1d(m.mean(1), 40)

    def tramo(p):
        u = ndi.binary_closing(p > 0.15 * p.max(), structure=np.ones(161))  # huecos de párrafo < 160 px no cortan
        lab, n = ndi.label(u)
        best = max(range(1, n + 1), key=lambda k: p[lab == k].sum())
        idx = np.where(lab == best)[0]
        return idx[0], idx[-1]

    x0, x1 = tramo(colx)
    y0, y1 = tramo(rowy)
    return max(0, x0 - 30), min(W, x1 + 30), max(0, y0 - 40), min(H, y1 + 40)


def lineas(ink, caja, comps, ancho=260, banda=450):
    """Líneas con la página ENDEREZADA: inclinación local del texto en ventanas (ángulo que hace más nítido el perfil de los
    centros del cuerpo de los glifos), integrada de izquierda a derecha -> desplazamiento D(x, y); con y' = y - D el texto queda
    horizontal y las líneas son los picos del perfil de y'. Devuelve las líneas y una función para pasar de y a y'."""
    x0, x1, y0, y1 = caja
    dentro = [c for c in comps if x0 <= c[3] and c[4] <= x1 and y0 <= c[1] and c[2] <= y1 and 40 <= c[5] <= 8000]
    hcu = float(np.median([c[6] for c in dentro]))
    cu = [c for c in dentro if c[6] <= 1.7 * hcu and c[7] <= 6 * hcu]
    P = np.array([((c[3] + c[4]) / 2, (c[1] + c[2]) / 2, c[5]) for c in cu], float)
    H = y1 - y0
    pr = ndi.gaussian_filter1d(np.bincount((P[:, 1] - y0).astype(int), minlength=H)[:H].astype(float), 4)
    q = pr - pr.mean(); ac = np.correlate(q, q, "full")[len(q) - 1:]
    paso = 35 + int(np.argmax(ac[35:150]))
    nx = max(2, int(round((x1 - x0) / ancho))); ny = max(1, int(round(H / banda)))
    xe = np.linspace(x0, x1, nx + 1); ye = np.linspace(y0, y1, ny + 1)
    pend = np.zeros((ny, nx))
    angs = np.tan(np.radians(np.arange(-6, 6.01, 0.25)))
    for iy in range(ny):
        for ix in range(nx):
            m = (P[:, 0] >= xe[ix]) & (P[:, 0] < xe[ix + 1]) & (P[:, 1] >= ye[iy] - 60) & (P[:, 1] < ye[iy + 1] + 60)
            if m.sum() < 15:
                pend[iy, ix] = np.nan; continue
            xc = (xe[ix] + xe[ix + 1]) / 2
            best = None
            for t in angs:
                yy = P[m, 1] - t * (P[m, 0] - xc)
                h = np.bincount((yy - yy.min()).astype(int), weights=P[m, 2])
                h = ndi.gaussian_filter1d(h, 3)
                v = (h ** 2).sum()
                if best is None or v > best[0]:
                    best = (v, t)
            pend[iy, ix] = best[1]
    # huecos -> media de la banda (o 0); suavizado ligero
    for iy in range(ny):
        r = pend[iy]; med = np.nanmedian(r) if np.isfinite(r).any() else 0.0
        r[~np.isfinite(r)] = med
    pend = ndi.uniform_filter(pend, size=(1, 3), mode="nearest")
    # D(x) por banda: integral de la pendiente desde el centro del bloque
    xs = np.arange(x0, x1 + 1)
    D = np.zeros((ny, len(xs)))
    xcs = (xe[:-1] + xe[1:]) / 2
    xm = (x0 + x1) / 2
    for iy in range(ny):
        sx = np.interp(xs, xcs, pend[iy])
        cum = np.cumsum(sx)
        D[iy] = cum - cum[int(xm - x0)]
    ycs = (ye[:-1] + ye[1:]) / 2

    def Dxy(x, y):
        x = np.clip(np.asarray(x, float), x0, x1); y = np.asarray(y, float)
        xi = (x - x0).astype(int)
        if ny == 1:
            return D[0, xi]
        cols = D[:, xi]                               # ny x N
        out = np.empty(len(xi))
        for k in range(len(xi)):
            out[k] = np.interp(y[k], ycs, cols[:, k])
        return out

    yp = P[:, 1] - Dxy(P[:, 0], P[:, 1])
    lo = int(yp.min()) - 5
    h = ndi.gaussian_filter1d(np.bincount((yp - lo).astype(int), weights=P[:, 2]).astype(float), paso / 8)
    pk, props = find_peaks(h, distance=int(paso * 0.6), prominence=h.max() * 0.04)
    out = []
    for k in pk:
        yk = k + lo
        sel = np.abs(yp - yk) < paso * 0.35
        if sel.sum() < 4:
            continue
        out.append({"yp": float(yk), "xa": float(P[sel, 0].min()), "xb": float(P[sel, 0].max()), "n": int(sel.sum()),
                    "masa": float(P[sel, 2].sum())})
    def y_de(x, ypk):   # curva de la línea en coordenadas de la página (dos iteraciones)
        x = np.asarray(x, float); y = ypk + Dxy(x, np.full(len(x), ypk))
        return ypk + Dxy(x, y)
    for L in out:
        L["y_de"] = y_de
    return out, paso, Dxy, hcu


def palabras(comps, lins, paso, Dxy, hcu, caja):
    """Asigna cada trazo a la línea con la que más solapa su franja del CUERPO (las letras altas sobresalen por arriba y las
    patas por abajo, pero el cuerpo cae en su línea) y parte la línea en grupos por los huecos horizontales."""
    x0, x1, y0, y1 = caja
    yps = np.array([L["yp"] for L in lins])
    grupos = [[] for _ in lins]
    for c in comps:
        _, cy0, cy1, cx0, cx1, a, h, w = c
        if a < 15 or not (x0 <= cx0 and cx1 <= x1 and y0 <= cy0 and cy1 <= y1) or h > 5 * hcu or w > 12 * hcu:
            continue
        xm = (cx0 + cx1) / 2
        d = Dxy(np.array([xm]), np.array([(cy0 + cy1) / 2]))[0]
        t, b = cy0 - d, cy1 - d
        sol = np.minimum(b, yps + 0.5 * hcu) - np.maximum(t, yps - 0.5 * hcu)
        k = int(np.argmax(sol))
        if sol[k] <= 0:
            continue
        if a < 60 and sol[k] < 0.3 * hcu:   # puntos sueltos fuera del cuerpo
            continue
        grupos[k].append((cx0, cx1, a))
    res = []
    for k, g in enumerate(grupos):
        g.sort()
        iv = []
        for (a_, b_, ar) in g:
            if iv and a_ <= iv[-1][1] + 1:
                iv[-1][1] = max(iv[-1][1], b_); iv[-1][2] += ar
            else:
                iv.append([a_, b_, ar])
        huecos = [iv[i + 1][0] - iv[i][1] for i in range(len(iv) - 1)]
        res.append({"iv": iv, "huecos": huecos})
    return res


def corta(res, umbral):
    out = []
    for r in res:
        iv = r["iv"]
        if not iv:
            out.append([]); continue
        pal = [[iv[0][0], iv[0][1]]]
        for i in range(1, len(iv)):
            if iv[i][0] - pal[-1][1] > umbral:
                pal.append([iv[i][0], iv[i][1]])
            else:
                pal[-1][1] = max(pal[-1][1], iv[i][1])
        out.append(pal)
    return out


def empareja_lineas(res, zl):
    """Emparejamiento monótono líneas de imagen <-> líneas ZL por longitud (ancho de tinta frente a nº de glifos EVA),
    permitiendo saltar líneas sobrantes de un lado u otro (números de folio, líneas perdidas)."""
    wi = np.array([(r["iv"][-1][1] - r["iv"][0][0]) if r["iv"] else 0 for r in res], float)
    nz = np.array([len(l.replace(".", "").replace(",", "")) for l in zl], float)
    r = np.median(wi[wi > 0]) / np.median(nz)
    for _ in range(3):
        n, m = len(wi), len(nz)
        INF = 1e18
        C = np.full((n + 1, m + 1), INF); B = np.zeros((n + 1, m + 1), int)
        C[0, :] = np.arange(m + 1) * 1.5; C[:, 0] = np.arange(n + 1) * 1.5
        for i in range(1, n + 1):
            for j in range(1, m + 1):
                cm = C[i - 1, j - 1] + (np.log(max(wi[i - 1], 1) / (r * nz[j - 1]))) ** 2 * 4
                ci = C[i - 1, j] + 1.5; cj = C[i, j - 1] + 1.5
                C[i, j], B[i, j] = min((cm, 0), (ci, 1), (cj, 2))
        i, j, pares = n, m, []
        while i > 0 and j > 0:
            if B[i, j] == 0:
                pares.append((i - 1, j - 1)); i -= 1; j -= 1
            elif B[i, j] == 1:
                i -= 1
            else:
                j -= 1
        pares = pares[::-1]
        r = np.median([wi[a] / nz[b] for a, b in pares])
    return pares, r


def corta_dp(iv, pred, hcu, alfa=4.0, beta=1.0):
    """Elige n-1 huecos entre los m intervalos de tinta de la línea: premia huecos grandes y anchos de palabra cercanos a los
    previstos (pred[k], px). Devuelve lista de (x0, x1) por palabra, o None si hay menos intervalos que palabras."""
    m, n = len(iv), len(pred)
    if m < n or n == 0:
        return None
    INF = 1e18
    F = np.full((m + 1, n + 1), INF); Bk = np.zeros((m + 1, n + 1), int)
    F[0, 0] = 0.0
    for j in range(1, m + 1):
        for k in range(1, min(n, j) + 1):
            best, bi = INF, -1
            for i in range(k - 1, j):
                if F[i, k - 1] >= INF:
                    continue
                w = iv[j - 1][1] - iv[i][0]
                c = F[i, k - 1] + alfa * np.log(max(w, 1) / pred[k - 1]) ** 2
                if i > 0:
                    c -= beta * (iv[i][0] - iv[i - 1][1]) / hcu
                if c < best:
                    best, bi = c, i
            F[j, k], Bk[j, k] = best, bi
    out, j = [], m
    for k in range(n, 0, -1):
        i = Bk[j, k]
        out.append((iv[i][0], iv[j - 1][1], i, j))
        j = i
    return out[::-1], F[m, n]


def zl_lineas(folio):
    pages = ivtff.parse(RAIZ / "data/raw/voynich/ZL3b-n.txt")
    return pages[folio].lines


def dibuja(im, caja, lins, paso, ruta):
    img = Image.fromarray(im.astype(np.uint8))
    d = ImageDraw.Draw(img)
    x0, x1, y0, y1 = caja
    d.rectangle([x0, y0, x1, y1], outline=(0, 0, 255), width=4)
    for k, L in enumerate(lins):
        xx = np.linspace(L["xa"], L["xb"], 30)
        d.line(list(zip(xx, L["y_de"](xx, L["yp"]))), fill=(255, 0, 0), width=4)
        d.text((L["xa"] - 50, L["y_de"](np.array([L["xa"]]), L["yp"])[0] - 10), str(k + 1), fill=(255, 0, 0))
    img.resize((img.width // 3, img.height // 3)).save(ruta)


ALFA = "acdefghiklmnopqrsty?"


def procesa(folios, dibujar=False, iters=3, guardar_tinta=False):
    """Pipeline completo: líneas, emparejamiento con ZL, cortes de palabra con anchos por glifo EVA reajustados (mínimos
    cuadrados no negativos sobre todas las páginas)."""
    from scipy.optimize import nnls
    datos = {}
    for f in folios:
        im = carga(f)
        ink, g = tinta(im)
        lab, comps = componentes(ink)
        caja = bloque(ink, comps)
        lins, paso, Dxy, hcu = lineas(ink, caja, comps)
        res = palabras(comps, lins, paso, Dxy, hcu, caja)
        zl = zl_lineas(f)
        pares, r = empareja_lineas(res, zl)
        datos[f] = dict(im=im if dibujar else None, ink=ink if guardar_tinta else None, lins=lins, res=res, zl=zl, pares=pares, r=r, hcu=hcu, Dxy=Dxy, caja=caja, paso=paso)
        print(f"{f}: líneas imagen {len(lins)} ZL {len(zl)} emparejadas {len(pares)}  {r:.1f} px/glifo EVA", flush=True)
    anch = {c: 1.0 for c in ALFA}     # en unidades de r (px/glifo de cada página)
    for it in range(iters):
        filas, obj, todos = [], [], []
        for f, D in datos.items():
            D["pal"] = []
            for (a_, b_) in D["pares"]:
                ws = [w for w in D["zl"][b_].replace(",", ".").split(".") if w]
                pred = [D["r"] * sum(anch.get(c, 1.0) for c in w) for w in ws]
                out = corta_dp(D["res"][a_]["iv"], pred, D["hcu"])
                if out is None:
                    continue
                cortes, coste = out
                D["pal"].append((a_, b_, ws, cortes))
                for w, (x0, x1, i, j) in zip(ws, cortes):
                    filas.append([w.count(c) for c in ALFA]); obj.append((x1 - x0) / D["r"]); todos.append((f, w, x1 - x0))
        A = np.array(filas, float); y = np.array(obj)
        sol, _ = nnls(A, y)
        anch = {c: float(v) if A[:, k].sum() >= 5 else 1.0 for k, (c, v) in enumerate(zip(ALFA, sol))}
        resid = y - A @ sol
        print(f"iter {it}: {len(y)} palabras, error medio {np.sqrt(np.mean(resid ** 2)):.2f} glifos; anchos " +
              " ".join(f"{c}:{anch[c]:.2f}" for c in ALFA if A[:, ALFA.index(c)].sum() >= 5), flush=True)
    # control: mismo modelo de anchos con las palabras DESPLAZADAS una posición dentro de cada línea (alineación falsa)
    sh_obs, sh_A = [], []
    for f, D in datos.items():
        for (a_, b_, ws, cortes) in D["pal"]:
            if len(ws) < 3:
                continue
            for w, (x0, x1, i, j) in zip(ws[1:] + ws[:1], cortes):
                sh_A.append([w.count(c) for c in ALFA]); sh_obs.append((x1 - x0) / D["r"])
    sA = np.array(sh_A, float); so = np.array(sh_obs)
    print(f"control desplazado: error medio {np.sqrt(np.mean((so - sA @ sol) ** 2)):.2f} glifos (real {np.sqrt(np.mean((y - A @ sol) ** 2)):.2f}); "
          f"correlación ancho-predicho real {np.corrcoef(y, A @ sol)[0, 1]:.3f} desplazado {np.corrcoef(so, sA @ sol)[0, 1]:.3f}")
    # misma palabra, distintos sitios: dispersión del ancho
    from collections import defaultdict
    porpal = defaultdict(list)
    for f, D in datos.items():
        for (a_, b_, ws, cortes) in D["pal"]:
            for w, (x0, x1, i, j) in zip(ws, cortes):
                porpal[w].append((x1 - x0) / D["r"])
    rep = {w: v for w, v in porpal.items() if len(v) >= 6}
    print("palabras repetidas (ancho en glifos-EVA, media ± sd, n):", ", ".join(f"{w} {np.mean(v):.1f}±{np.std(v):.1f} ({len(v)})" for w, v in sorted(rep.items(), key=lambda kv: -len(kv[1]))[:12]))
    return datos, anch, A, y, sol


def guarda(datos, anch, sol):
    """results/imagenes/palabras.json: caja de cada palabra ZL en la foto (px de data/raw/imagenes/ia_fhd/<folio>.jpg)."""
    OUT.mkdir(parents=True, exist_ok=True)
    out = {"anchos_glifo_eva": {c: round(v, 3) for c, v in anch.items()}, "paginas": {}}
    for f, D in datos.items():
        lins = D["lins"]; pal = []
        for (a_, b_, ws, cortes) in D["pal"]:
            L = lins[a_]
            for k, (w, (x0, x1, i, j)) in enumerate(zip(ws, cortes)):
                yc = float(L["y_de"](np.array([(x0 + x1) / 2]), L["yp"])[0])
                pred = D["r"] * sum(anch.get(c, 1.0) for c in w)
                pal.append({"linea_zl": b_ + 1, "linea_img": a_ + 1, "n": k + 1, "palabra": w, "x0": int(x0), "x1": int(x1),
                            "y": round(yc, 1), "ancho_rel": round((x1 - x0) / pred, 3)})
        out["paginas"][f] = {"px_por_glifo": round(D["r"], 2), "cuerpo_px": round(D["hcu"], 1), "lineas_img": len(lins),
                             "lineas_zl": len(D["zl"]), "lineas_emparejadas": len(D["pares"]), "palabras": pal}
    (OUT / "palabras.json").write_text(json.dumps(out, ensure_ascii=False, indent=0))
    print("guardado", OUT / "palabras.json", sum(len(v["palabras"]) for v in out["paginas"].values()), "palabras")


def dibuja_palabras(f, D, ruta):
    img = Image.fromarray(D["im"].astype(np.uint8))
    d = ImageDraw.Draw(img)
    lins = D["lins"]
    for (a_, b_, ws, cortes) in D["pal"]:
        L = lins[a_]
        for w, (x0, x1, i, j) in zip(ws, cortes):
            yc = L["y_de"](np.array([(x0 + x1) / 2]), L["yp"])[0]
            d.rectangle([x0, yc - 0.8 * D["hcu"], x1, yc + 0.8 * D["hcu"]], outline=(255, 0, 0), width=2)
            d.text((x0, yc + 0.9 * D["hcu"]), w, fill=(0, 0, 255))
    img.save(ruta)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    folios = args or FOLIOS
    if "--palabras" in sys.argv:
        datos, anch, A, y, sol = procesa(folios, dibujar="--dibuja" in sys.argv)
        guarda(datos, anch, sol)
        if "--dibuja" in sys.argv:
            for f, D in datos.items():
                dibuja_palabras(f, D, SCR / f"pal_{f}.png")
            for f in ("f58r", "f105r"):
                if f in datos:
                    im = Image.open(SCR / f"pal_{f}.png").convert("RGB")
                    im.resize((im.width // 2, im.height // 2)).save(OUT / f"palabras_{f}.jpg", quality=80)
        return
    for f in folios:
        im = carga(f)
        ink, g = tinta(im)
        lab, comps = componentes(ink)
        caja = bloque(ink, comps)
        zl = zl_lineas(f)
        lins, paso, Dxy, hcu = lineas(ink, caja, comps)
        print(f"{f}: caja {caja} paso {paso}px cuerpo {hcu:.0f}px líneas {len(lins)} | ZL {len(zl)}")
        res = palabras(comps, lins, paso, Dxy, hcu, caja)
        hs = np.array([h for r in res for h in r["huecos"]])
        nzl = [len([w for w in l.replace(",", ".").split(".") if w]) for l in zl]
        for u in (0.6, 0.8, 1.0, 1.2, 1.5):
            pals = corta(res, u * hcu)
            ni = [len(p) for p in pals]
            tot = sum(ni)
            exact = sum(a == b for a, b in zip(ni, nzl)) if len(ni) == len(nzl) else -1
            print(f"   umbral {u:.1f}*cuerpo: palabras imagen {tot} | ZL {sum(nzl)} | líneas con igual nº {exact}")
        if "--dibuja" in sys.argv:
            dibuja(im, caja, lins, paso, SCR / f"lin_{f}.png")


if __name__ == "__main__":
    main()
