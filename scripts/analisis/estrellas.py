"""E126c · ESTRELLAS DE LAS RECETAS (f103-f116): ¿el tipo de estrella del margen marca algo del párrafo? (idea de imagen, usuario 2026-12-30)
Cada párrafo de la sección de recetas lleva una estrella en el margen izquierdo; unas tienen el centro pintado de ROJO y otras no (claras o sin pintar).
Si la estrella fuera una marca de clave (alfabeto distinto), de tipo de receta o de capítulo, el texto de los párrafos con estrella roja diferiría del de los
otros más que por azar. Detección automática en las fotos (archive.org, ya descargadas): manchas rojas (tono < 14° o > 335°, saturación > 0,38, también el rojo oscuro casi marrón) en la franja izquierda,
asignadas a la 1.ª línea de párrafo más cercana (posiciones de E118b, `results/imagenes/palabras_ampliado.json`). Pruebas, con permutaciones de las etiquetas
DENTRO de cada página (quita lo que comparte la página; no supone orden de páginas, decisión 14): divergencia de glifos y de palabras entre clases, letra alta
inicial (p/t/k/f) y largo del párrafo; rachas (¿alternan?). Con y sin letra alta (decisión 16).
Revisión a ojo (tiras del margen, 2026-12-30): en f104r, f108r, f111r, f111v, f112r y f114r las posiciones de línea de E118b no casan con la foto y se
quedan fuera; hay un tercer tipo raro (centro oscuro, f113r) que cuenta como "sin rojo"; las rojas pueden ser solo el centro o la estrella entera. Las
estrellas ALTERNAN roja/clara (f103v y f105r de forma estricta): el adorno habitual de la época (colores alternos en calderones e iniciales).
Uso: .venv/bin/python scripts/analisis/estrellas.py [--muestra] -> results/estrellas.md (y results/imagenes/estrellas.json)
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from voynich import limpia  # noqa: E402
from voynich.search import pages  # noqa: E402
from voynich.tokenize import tokenize  # noqa: E402

IMG = ROOT / "data/raw/imagenes/ia_fhd"
SCR = Path("/tmp/claude-1000/s/881351691983/scratchpad")


def manchas_rojas(im, xmax):
    a = np.asarray(im.convert("HSV")).astype(float)
    H, S, V = a[..., 0] * 360 / 255, a[..., 1] / 255, a[..., 2] / 255
    m = ((H < 14) | (H > 335)) & (S > 0.38) & (V < 0.8) & (V > 0.2)
    m[:, int(xmax):] = False
    m = ndimage.binary_opening(m, iterations=1)
    lab, n = ndimage.label(m)
    out = []
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        tam = int((lab[sl] == i).sum())
        if tam >= 60:
            cy, cx = ndimage.center_of_mass(lab == i)
            out.append((cx, cy, tam))
    return out


def detecta(muestra=False):
    geo = json.load(open(ROOT / "results/imagenes/palabras_ampliado.json"))["paginas"]
    pr = limpia.primeras()
    P = pages()
    res = {}
    for f in sorted(geo, key=lambda x: (int(re.sub(r"\D", "", x)), x)):
        n = int(re.sub(r"\D", "", f))
        if not (103 <= n <= 116) or not (IMG / f"{f}.jpg").exists() or f not in pr:
            continue
        g = geo[f]
        cuerpo = g["cuerpo_px"]
        first = {w["linea_zl"]: (w["x0"], w["y"]) for w in g["palabras"] if w["n"] == 1}
        im = Image.open(IMG / f"{f}.jpg").convert("RGB")
        x0s = [x for x, _ in first.values()]
        if np.median(x0s) / im.size[0] < 0.05:      # posiciones de línea mal emparejadas en E118b (caen en la página vecina): fuera
            print("sin geometría fiable:", f)
            continue
        xmax = np.median(x0s) + 2 * cuerpo
        rojas = manchas_rojas(im, xmax)
        starts = [k for k in sorted(pr[f]) if k + 1 in first]
        usadas = set()
        filas = []
        for k in starts:
            x0, y = first[k + 1]
            cand = [(abs(cy - (y - 1.0 * cuerpo)), j) for j, (cx, cy, t) in enumerate(rojas)
                    if -9 * cuerpo <= cy - y <= 2.5 * cuerpo and x0 - 12 * cuerpo <= cx <= x0 + 5 * cuerpo and j not in usadas]
            if cand:
                j = min(cand)[1]
                usadas.add(j)
                filas.append({"k": k, "clase": "roja", "x": rojas[j][0], "y": rojas[j][1], "tam": rojas[j][2]})
            else:
                filas.append({"k": k, "clase": "no_roja", "x": x0, "y": y})
        # párrafos: de cada primera línea a la siguiente
        ks = sorted(pr[f])
        for fi in filas:
            k = fi["k"]
            sig = [x for x in ks if x > k]
            fin = sig[0] if sig else len(P[f].lines)
            fi["texto"] = " ".join(P[f].lines[k:fin])
        if not any(fi["clase"] == "roja" for fi in filas):   # ninguna roja = detección fallida (a ojo todas las páginas tienen rojas)
            print("sin rojas detectadas (fallo):", f)
            continue
        res[f] = filas
        if muestra:
            d = ImageDraw.Draw(im)
            for fi in filas:
                c = "red" if fi["clase"] == "roja" else "blue"
                d.ellipse((fi["x"] - 40, fi["y"] - 40, fi["x"] + 40, fi["y"] + 40), outline=c, width=6)
            im.resize((im.size[0] // 3, im.size[1] // 3)).save(SCR / f"estrellas_{f}.jpg")
    return res


def palabras(t, sm):
    ws = [w for w in re.split(r"[.,\s]+", t) if re.fullmatch("[a-z]+", w)]
    if sm and ws:
        ws[0] = limpia.sin_mayuscula(ws[0])
    return ws


def js(a, b):
    keys = set(a) | set(b)
    pa = np.array([a.get(k, 0) for k in keys], float); pb = np.array([b.get(k, 0) for k in keys], float)
    pa /= pa.sum(); pb /= pb.sum(); m = (pa + pb) / 2
    kl = lambda p, q: float((p[p > 0] * np.log2(p[p > 0] / q[p > 0])).sum())  # noqa: E731
    return (kl(pa, m) + kl(pb, m)) / 2


def medidas(pars, lab, sm):
    G = {c: Counter() for c in (0, 1)}; Wd = {c: Counter() for c in (0, 1)}; alta = {c: Counter() for c in (0, 1)}; largo = {c: [] for c in (0, 1)}
    for (t, _), c in zip(pars, lab):
        ws = palabras(t, sm)
        for w in ws:
            G[c].update(tokenize(w, "glyph")); Wd[c][w] += 1
        alta[c][ws[0][0] if ws and ws[0][0] in "ptkf" else "-"] += 1
        largo[c].append(len(ws))
    return {"glifos": js(G[0], G[1]), "palabras": js(Wd[0], Wd[1]), "alta": js(alta[0], alta[1]),
            "largo": abs(np.mean(largo[0]) - np.mean(largo[1])) if largo[0] and largo[1] else 0.0}


def rachas(seqs):
    r = sum(1 + sum(a != b for a, b in zip(s, s[1:])) for s in seqs if s)
    return r


def main():
    muestra = "--muestra" in sys.argv
    res = detecta(muestra)
    json.dump(res, open(ROOT / "results/imagenes/estrellas.json", "w"), ensure_ascii=False, indent=0)
    pars, lab, pag = [], [], []
    for f, filas in res.items():
        for fi in filas:
            pars.append((fi["texto"], f)); lab.append(1 if fi["clase"] == "roja" else 0); pag.append(f)
    lab = np.array(lab); pag = np.array(pag)
    rng = np.random.default_rng(0)
    o = ["# E126c · Estrellas de las recetas: ¿el centro rojo marca algo del párrafo?", "",
         f"{len(lab)} párrafos en {len(res)} páginas; estrella roja {int(lab.sum())}, sin rojo {int((1 - lab).sum())} (detección automática).", "",
         "| página | secuencia (R = roja, · = sin rojo) |", "|---|---|"]
    for f, filas in res.items():
        o.append(f"| {f} | {''.join('R' if x['clase'] == 'roja' else '·' for x in filas)} |")
    seqs = [[fi["clase"] for fi in filas] for filas in res.values()]
    r0 = rachas(seqs)
    rn = []
    for _ in range(2000):
        rn.append(rachas([list(rng.permutation(s)) for s in seqs]))
    rn = np.array(rn)
    o += ["", f"Rachas dentro de cada página: {r0} (al azar {rn.mean():.1f} ± {rn.std():.1f}; p(menos) = {np.mean(rn <= r0):.3f}, p(más) = {np.mean(rn >= r0):.3f}).", "",
          "| medida | sin/con letra alta | real | al azar (media ± desv.) | p | al azar con alternancia (giro) | p |", "|---|---|---|---|---|---|---|"]
    for sm in (False, True):
        real = medidas(pars, lab, sm)
        nul = {k: [] for k in real}
        for _ in range(500):
            perm = lab.copy()
            for f in set(pag):
                ix = np.where(pag == f)[0]
                perm[ix] = rng.permutation(perm[ix])
            m = medidas(pars, perm, sm)
            for k in m:
                nul[k].append(m[k])
        nul2 = {k: [] for k in real}     # nulo que CONSERVA la alternancia: secuencia de cada página girada k pasos (o leída al revés)
        for _ in range(500):
            perm = lab.copy()
            for f in set(pag):
                ix = np.where(pag == f)[0]
                q = np.roll(lab[ix], rng.integers(1, len(ix))) if len(ix) > 1 else lab[ix]
                perm[ix] = q[::-1] if rng.random() < 0.5 else q
            m = medidas(pars, perm, sm)
            for k in m:
                nul2[k].append(m[k])
        for k in real:
            a = np.array(nul[k]); b = np.array(nul2[k])
            o.append(f"| {k} | {'sin' if sm else 'con'} | {real[k]:.4f} | {a.mean():.4f} ± {a.std():.4f} | {np.mean(a >= real[k]):.3f} | {b.mean():.4f} | {np.mean(b >= real[k]):.3f} |")
    (ROOT / "results/estrellas.md").write_text("\n".join(o) + "\n")
    print("\n".join(o))


if __name__ == "__main__":
    main()
