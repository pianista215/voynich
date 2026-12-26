"""I2 (E104): ritmo de pluma. Oscuridad de la tinta a lo largo de cada línea: al mojar la pluma la tinta sale oscura y se va aclarando hasta
la siguiente recarga (diente de sierra). Paso 1: perfil de oscuridad del NÚCLEO del trazo por columna (media del 30 % de píxeles de tinta más
oscuros en la franja del cuerpo), líneas en orden de lectura; comparación Voynich / control latino (Lewis E 246).

Uso: .venv/bin/python scripts/analisis/pluma.py [--dibuja]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "scripts/analisis"))
import imagen as I  # noqa: E402

CORRIGE_FONDO = True   # oscuridad = fondo local − núcleo del trazo (quita gradientes de iluminación)
SCR = Path("/tmp/claude-1000/s/881351691983/scratchpad")
VMS = [RAIZ / f"data/raw/imagenes/ia_fhd/{f}.jpg" for f in I.FOLIOS]
CTL = sorted((RAIZ / "data/raw/imagenes/control_lewis_e_246").glob("r*.jpg"))


def ndi_dilata(m):
    from scipy import ndimage as ndi
    return ndi.binary_dilation(m, iterations=3)


def lineas_rectas(ink, caja):
    """Control (página pautada, líneas rectas): ángulo global que hace más nítido el perfil horizontal de la tinta y picos del perfil."""
    from scipy import ndimage as ndi
    from scipy.signal import find_peaks
    x0, x1, y0, y1 = caja
    ys, xs = np.nonzero(ink[y0:y1, x0:x1])
    xc = (x1 - x0) / 2
    best = None
    for t in np.tan(np.radians(np.arange(-2, 2.01, 0.1))):
        yy = (ys - t * (xs - xc)).astype(int) - int(ys.min()) + 200
        h = np.bincount(yy, minlength=y1 - y0 + 400).astype(float)
        v = (ndi.gaussian_filter1d(h, 3) ** 2).sum()
        if best is None or v > best[0]:
            best = (v, t, h)
    _, t, h = best
    p = h - h.mean(); ac = np.correlate(p, p, "full")[len(p) - 1:]
    paso = 30 + int(np.argmax(ac[30:250]))
    hs = ndi.gaussian_filter1d(h, paso / 8)
    pk, _ = find_peaks(hs, distance=int(0.6 * paso), prominence=hs.max() * 0.1)
    off = int(ys.min()) - 200
    lins = []
    for k in pk:
        c = k + off + y0                                    # y en x = x0 + xc
        lins.append({"yp": float(c), "xa": float(x0), "xb": float(x1), "t": float(t), "xc": float(x0 + xc),
                     "y_de": (lambda xx, ypk, t=t, xcc=x0 + xc: ypk + t * (np.asarray(xx, float) - xcc))})
    hcu = 0.35 * paso
    return lins, paso, hcu


def perfiles(ruta, recta=False):
    im = np.asarray(Image.open(ruta).convert("RGB")).astype(np.float32)
    ink, g = I.tinta(im)
    lab, comps = I.componentes(ink)
    caja = I.bloque(ink, comps)
    # tinta ROJA fuera (centros de las estrellas del Voynich, rúbricas y calderones del control): R-G por encima del p95 de la página + 12
    # fondo local (pergamino): mediana de los píxeles SIN tinta en ventanas de ~150 px, para quitar la iluminación desigual de la foto
    from scipy import ndimage as ndi
    gb = np.where(ink, np.nan, g)[::8, ::8]
    fondo_peq = ndi.generic_filter(gb, np.nanmedian, size=19, mode="nearest")
    fondo = np.kron(np.nan_to_num(fondo_peq, nan=float(np.nanmedian(gb))), np.ones((8, 8)))[: g.shape[0], : g.shape[1]]
    fondo = np.pad(fondo, ((0, g.shape[0] - fondo.shape[0]), (0, g.shape[1] - fondo.shape[1])), mode="edge")
    rg = im[..., 0] - im[..., 1]
    rojo = rg > (np.percentile(rg[ink], 95) + 12)
    ink_osc = ink & ~ndi_dilata(rojo)
    if recta:
        lins, paso, hcu = lineas_rectas(ink, caja)
    else:
        lins, paso, Dxy, hcu = I.lineas(ink, caja, comps)
    out = []
    for L in lins:
        xs = np.arange(int(L["xa"]), int(L["xb"]) + 1)
        yc = L["y_de"](xs.astype(float), L["yp"])
        v = np.full(len(xs), np.nan); n = np.zeros(len(xs))
        for k, x in enumerate(xs):
            t = int(yc[k] - 0.6 * hcu); b = int(yc[k] + 0.6 * hcu)
            col = g[t:b, x][ink_osc[t:b, x]]
            if len(col) >= 2:
                q = np.sort(col)[: max(1, int(0.3 * len(col)))]
                v[k] = (fondo[int(yc[k]), x] if CORRIGE_FONDO else 255) - q.mean(); n[k] = len(col)
        out.append(dict(xs=xs, osc=v, n=n, hcu=hcu, yc=yc))
    return out, hcu


def suaviza(v, w):
    m = np.isfinite(v)
    a = np.convolve(np.where(m, v, 0), np.ones(w), "same"); b = np.convolve(m.astype(float), np.ones(w), "same")
    return np.where(b > 0.3 * w, a / np.maximum(b, 1e-9), np.nan)


def dibuja(perf, hcu, ruta, nlin=8, desde=5):
    W = 1800; H = 110 * nlin
    img = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(img)
    for i, p in enumerate(perf[desde:desde + nlin]):
        s = suaviza(p["osc"], int(hcu))
        x = (p["xs"] - p["xs"][0]) * (W / max(len(p["xs"]), 1))
        ok = np.isfinite(s)
        lo, hi = np.nanpercentile(s, 5), np.nanpercentile(s, 95)
        y = i * 110 + 100 - (s - lo) / (hi - lo + 1e-9) * 90
        pts = [(xx, yy) for xx, yy, o in zip(x, y, ok) if o]
        for a, b in zip(pts[:-1], pts[1:]):
            if b[0] - a[0] < 30:
                d.line([a, b], fill=(0, 0, 0), width=2)
        d.line([(0, i * 110 + 105), (W, i * 110 + 105)], fill=(200, 200, 200))
    img.save(ruta)


def palabras_osc(perf, hcu, hueco=0.5, min_px=None):
    """Palabras por huecos de tinta a lo largo de la línea; oscuridad media del núcleo de cada palabra."""
    lineas = []
    for p in perf:
        tinta = p["n"] > 0
        runs, i, N = [], 0, len(tinta)
        while i < N:
            if tinta[i]:
                j = i
                while j < N and tinta[j]:
                    j += 1
                runs.append([i, j]); i = j
            else:
                i += 1
        pal = []
        for a, b in runs:
            if pal and a - pal[-1][1] <= hueco * hcu:
                pal[-1][1] = b
            else:
                pal.append([a, b])
        vals = [float(np.nanmean(p["osc"][a:b])) for a, b in pal if b - a >= (min_px or 0.8 * hcu)]
        if len(vals) >= 3:
            lineas.append(vals)
    return lineas


def palabras_e99(perf, folio, min_px=0):
    """Voynich: oscuridad de las palabras de ZL colocadas en E99 (sin estrellas ni restos del margen)."""
    d = json.load(open(RAIZ / "results/imagenes/palabras.json"))["paginas"][folio]["palabras"]
    por = {}
    for w in d:
        if not (0.75 <= w["ancho_rel"] <= 1.33) or w["x1"] - w["x0"] < min_px:
            continue
        por.setdefault(w["linea_img"], []).append(w)
    lineas = []
    for li in sorted(por):
        p = perf[li - 1]
        ws = sorted(por[li], key=lambda w: w["x0"])
        vals = [float(np.nanmean(p["osc"][max(0, w["x0"] - p["xs"][0]):max(0, w["x1"] - p["xs"][0])])) for w in ws]
        vals = [v for v in vals if np.isfinite(v)]
        if len(vals) >= 3:
            lineas.append(vals)
    return lineas


def asimetria(lineas, sin_final=False):
    """Asimetría de las diferencias entre palabras seguidas. sin_final: sin el último salto de cada línea (adornos finos de final de línea: una
    bajada brusca sin subida detrás, porque la línea se acaba; hundía el control)."""
    d = np.concatenate([np.diff(l[:-1] if sin_final else l) for l in lineas if len(l) >= (4 if sin_final else 3)])
    d = d[np.isfinite(d)]
    m = d.mean(); sd = d.std()
    return float(((d - m) ** 3).mean() / sd ** 3), d


def main():
    res = {}
    for nombre, rutas in (("voynich", VMS), ("control", CTL)):
        for r in rutas:
            perf, hcu = perfiles(r, recta=(nombre == "control"))
            allv = np.concatenate([suaviza(p["osc"], int(hcu)) for p in perf])
            # variación dentro de la línea frente a entre líneas
            dentro = np.nanmean([np.nanstd(suaviza(p["osc"], int(hcu))) for p in perf])
            medias = [np.nanmean(suaviza(p["osc"], int(hcu))) for p in perf]
            print(f"{nombre} {r.stem}: líneas {len(perf)}, oscuridad media {np.nanmean(allv):.1f}, sd dentro de línea {dentro:.1f}, sd entre medias de línea {np.nanstd(medias):.1f}")
            if "--dibuja" in sys.argv:
                dibuja(perf, hcu, SCR / f"pluma_{nombre}_{r.stem}.png")
            L = palabras_e99(perf, r.stem) if nombre == "voynich" else palabras_osc(perf, hcu, hueco=0.12)  # umbral que da el nº de palabras real (Voynich ≈ ZL; control ≈ 9-10 por línea)
            sk, d = asimetria(L)
            # nulo: asimetría de las diferencias con las palabras barajadas dentro de cada línea
            rng = np.random.default_rng(0); nul = []
            for _ in range(500):
                nul.append(asimetria([list(rng.permutation(l)) for l in L])[0])
            nul = np.array(nul)
            # primera palabra de línea frente al resto; salto última->primera de la línea siguiente
            # variante robusta: sin el último salto de cada línea y sin "palabras" muy cortas (signos, adornos)
            if nombre == "voynich":
                L2 = palabras_e99(perf, r.stem, min_px=1.5 * hcu)
            else:
                L2 = palabras_osc(perf, hcu, hueco=0.12, min_px=1.5 * hcu)
            sk2, _ = asimetria(L2, sin_final=True)
            nul2 = np.array([asimetria([list(rng.permutation(l)) for l in L2], sin_final=True)[0] for _ in range(500)])
            print(f"   ROBUSTA (sin último salto, palabras ≥ 1,5 cuerpos; {sum(len(l) for l in L2)}): asimetría {sk2:+.2f} (barajado {nul2.mean():+.2f} ± {nul2.std():.2f})")
            prim = np.nanmean([l[0] for l in L]); resto = np.nanmean([v for l in L for v in l[1:]])
            salto = np.nanmean([L[i + 1][0] - L[i][-1] for i in range(len(L) - 1)])
            dentro_m = np.nanmean(np.abs(d))
            print(f"   {sum(len(l) for l in L)} palabras: asimetría de diferencias {sk:+.2f} (barajado {nul.mean():+.2f} ± {nul.std():.2f}); "
                  f"1.ª palabra {prim:.1f} vs resto {resto:.1f}; salto fin→inicio de línea {salto:+.1f} (|dif| media dentro {dentro_m:.1f})")
            res[f"{nombre}/{r.stem}"] = dict(palabras=sum(len(l) for l in L), asim=sk, asim_nulo=float(nul.mean()), asim_nulo_sd=float(nul.std()),
                                            primera=float(prim), resto=float(resto), salto_linea=float(salto),
                                            asim_robusta=sk2, asim_robusta_nulo=float(nul2.mean()), asim_robusta_nulo_sd=float(nul2.std()))
    (RAIZ / "results/imagenes/pluma.json").write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
