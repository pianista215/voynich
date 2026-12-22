"""E89 (usuario 2026-12-22: "ideas que pudiera usar un monje o alguien culto del s. XV"). Tres comprobaciones baratas, sin GPU -> results/monje.md
 2) Lengua de juego: jerigonza (sílaba + "p" + vocal) y farfallino (vocal + "f" + vocal) aplicadas a los corpus. ¿Se acercan al Voynich en
    predictibilidad (h1-h2, medida que no cambia con la sustitución), repeticiones seguidas, largo de palabra y variedad de palabras?
 5) Notarikon: cada signo = inicial de una palabra. Mismas medidas sobre la sucesión de iniciales.
 4) Vocabulario inventado con sufijo por tema (Lingua Ignota): ¿la terminación de la palabra depende de la sección del dibujo más que el comienzo?
    Información mutua sección-comienzo y sección-final (2 últimos/primeros signos), menos la que da el azar (secciones barajadas entre páginas).
    Dentro de cada dialecto (A y B por separado). Referencia: obras distintas de una misma lengua troceadas en "páginas" de 300 palabras.
Decisión 16: el Voynich con y sin la letra alta inicial de párrafo."""
import math
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT))
from voynich import ivtff  # noqa: E402
from voynich.tokenize import tokenize  # noqa: E402
RAW = ROOT / "data/raw/voynich/ZL3b-n.txt"
rng = np.random.default_rng(0)
N_SIM = 150_000; NPERM = 200; CH = 300; V = "aeiouy"

def voynich(sin_alta=False):
    """[(folio, currier, ilustración, [palabras])] solo párrafos; sin palabras con '?'."""
    P = ivtff.parse(RAW); out = {}
    with open(RAW, encoding="latin-1") as fh:
        for raw in fh:
            m = ivtff.LINE_RE.match(raw.rstrip("\n"))
            if not m or len(m.group(3)) < 2 or m.group(3)[1] != "P":
                continue
            f = m.group(1); ws = [w for w in ivtff.clean_line(m.group(4)).replace(",", ".").split(".") if w]
            nuevo = "<%>" in m.group(4) or f not in out
            pg = out.setdefault(f, (P[f].currier, P[f].illustration, []))
            if ws and nuevo and sin_alta and len(ws[0]) > 1 and ws[0][0] in "ptkf":
                ws[0] = ws[0][1:]
            pg[2].extend(ws)
    return [(f, c, i, [w for w in ws if "?" not in w]) for f, (c, i, ws) in out.items()]

def letras(s):
    s = unicodedata.normalize("NFKD", s.lower()); s = "".join(ch for ch in s if not unicodedata.combining(ch))
    return re.findall(r"[a-z]+", s.replace("j", "i").replace("v", "u"))

def h1h2(sym):
    sym = sym[:N_SIM]; c1 = Counter(sym); c2 = Counter(zip(sym, sym[1:])); n1 = len(sym); n2 = n1 - 1
    H1 = -sum(v / n1 * math.log2(v / n1) for v in c1.values()); H12 = -sum(v / n2 * math.log2(v / n2) for v in c2.values())
    return H1 - (H12 - H1)

def medidas(words, sym=None):
    sym = sym if sym is not None else [ch for w in words for ch in w]
    rep = sum(a == b for a, b in zip(words, words[1:])) / len(words) * 1000
    return h1h2(sym), rep, np.mean([len(w) for w in words]), len(set(words[:10000]))

def silabas(w):
    return re.findall(rf"[^{V}]*[{V}]+(?:[^{V}]+$)?", w) or [w]

def jerigonza(w):
    return "".join(s + "p" + re.findall(rf"[{V}]", s)[-1] if re.search(rf"[{V}]", s) else s for s in silabas(w))

def farfallino(w):
    return re.sub(rf"([{V}])", r"\1f\1", w)

def mi(labels, toks):
    n = len(toks); cl = Counter(labels); ct = Counter(toks); cj = Counter(zip(labels, toks))
    return sum(v / n * math.log2(v * n / (cl[a] * ct[b])) for (a, b), v in cj.items())

def afijos(pags, k):
    """pags: [(tema, [palabras])]. Devuelve exceso de IM (sobre barajar los temas entre páginas) para comienzo y final, y su z."""
    res = {}
    for lado in ("pre", "suf"):
        lab, tok, pid = [], [], []
        for j, (t, ws) in enumerate(pags):
            for w in ws:
                if len(w) >= k + 1:
                    lab.append(t); tok.append(w[:k] if lado == "pre" else w[-k:]); pid.append(j)
        real = mi(lab, tok); temas = np.array([t for t, _ in pags]); pid = np.array(pid); nul = []
        for _ in range(NPERM):
            pt = rng.permutation(temas); nul.append(mi(list(pt[pid]), tok))
        nul = np.array(nul); res[lado] = (real - nul.mean(), (real - nul.mean()) / (nul.std() + 1e-12))
    return res

def trocea(obras, maxp=40):
    out = []
    for t, ws in obras.items():
        for i in range(0, min(len(ws), CH * maxp) - CH + 1, CH):
            out.append((t, ws[i:i + CH]))
    return out

def referencias():
    R = {}
    L = (ROOT / "data/raw/corpus/la/vulgata.txt").read_text(errors="replace").split("\n")
    libros = {"genesis": "GENESIS", "exodo": "EXODUS", "mateo": "EVANGELIUM SECUNDUM MATTHAEUM", "juan": "EVANGELIUM SECUNDUM IOANNEM", "salmos": "LIBER PSALMORUM"}
    idx = sorted((next(k for k, x in enumerate(L) if x.strip() == h), n) for n, h in libros.items())
    ob = {}
    for (a, n), (b, _) in zip(idx, idx[1:] + [(len(L), None)]):
        ob[n] = [w for w in letras(" ".join(re.sub(r"\d+", " ", x) for x in L[a + 1:b]))]
    R["latín (Vulgata: 5 libros)"] = ob
    # control positivo: la misma Vulgata con un sufijo de 2 letras propio de cada libro en el 30 % / 10 % de las palabras de 4+ letras
    for frac in (0.3, 0.1):
        r2 = np.random.default_rng(1); suf = dict(zip(ob, ["qz", "xk", "zw", "kq", "wx"]))
        R[f"CONTROL latín + sufijo por tema en el {int(frac*100)} %"] = {n: [w + suf[n] if len(w) >= 4 and r2.random() < frac else w for w in ws] for n, ws in ob.items()}
    d = ROOT / "data/raw/corpus"
    R["francés (Ménagier, Froissart, La Tour Landry, Villon)"] = {f: letras((d / "fr" / f).read_text(errors="replace")) for f in ["menagier1_p.txt", "froissart_p.txt", "tour_landry.txt", "villon_p.txt"]}
    R["neerlandés (Naturen Bloeme, Reynaerde, Elegast)"] = {f: letras((d / "dum" / f).read_text(errors="replace")) for f in ["naturen_bloeme.txt", "reynaerde.txt", "elegast.txt"]}
    return R

def main():
    out = ["# E89 · Ideas de un monje del s. XV: lengua de juego, notarikon y sufijos por tema", "",
           "Script: `scripts/analisis/monje.py`. h1-h2 = cuánto predice cada signo al siguiente (no cambia con la sustitución; E19). "
           f"Primeros {N_SIM:,} signos sin espacios. Repes = palabras repetidas seguidas por 1000. Variedad = palabras distintas en las primeras 10.000.", ""]
    # --- 2 y 5 ---
    out += ["## Ideas 2 y 5: lengua de juego y notarikon", "", "| texto | h1-h2 | repes/1000 | largo palabra | variedad |", "|---|---|---|---|---|"]
    for sa in (False, True):
        VW = voynich(sa); wa = [w for _, _, _, ws in VW for w in ws]
        tag = " sin letra alta" if sa else ""
        m = medidas(wa); out.append(f"| **Voynich EVA{tag}** | **{m[0]:.2f}** | **{m[1]:.1f}** | **{m[2]:.2f}** | **{m[3]}** |")
        g = tokenize("".join(wa), "glyph"); gw = [tokenize(w, "glyph") for w in wa]
        m = medidas(["".join(x) for x in wa], g); out.append(f"| **Voynich glifos{tag}** | **{m[0]:.2f}** | **{m[1]:.1f}** | **{np.mean([len(x) for x in gw]):.2f}** | **{m[3]}** |")
    ej = []
    for lg in ["la", "it", "osp_xv", "ca", "fr", "oc", "gmh"]:
        ws = (ROOT / f"data/lang/{lg}/corpus.txt").read_text().split()[:60000]
        m = medidas(ws); out.append(f"| {lg} tal cual | {m[0]:.2f} | {m[1]:.1f} | {m[2]:.2f} | {m[3]} |")
        for nom, fn in (("jerigonza", jerigonza), ("farfallino", farfallino)):
            t = [fn(w) for w in ws]; m = medidas(t); out.append(f"| {lg} {nom} | {m[0]:.2f} | {m[1]:.1f} | {m[2]:.2f} | {m[3]} |")
            if lg in ("osp_xv", "it"):
                ej.append(f"- {lg} {nom}: `{' '.join(ws[100:108])}` → `{' '.join(t[100:108])}`")
        ini = [w[0] for w in ws]; out.append(f"| {lg} notarikon (iniciales) | {h1h2(ini):.2f} | – | – | – |")
    out += ["", "Comprobación de las transformaciones (a ojo):", *ej, ""]
    # --- 4 ---
    out += ["## Idea 4: ¿la terminación marca el tema? (Lingua Ignota)", "",
            "Exceso de información mutua (bits ×1000) entre tema y 2 primeros / 2 últimos signos, sobre la media con los temas barajados entre páginas "
            f"({NPERM} barajados); entre paréntesis, z. Cociente = final / comienzo: en una lengua el tema va sobre todo en la raíz (cociente < 1); con sufijos por tema, > 1.", "",
            "| texto | temas (páginas) | comienzo | final | final / comienzo |", "|---|---|---|---|---|"]
    filas = []
    for sa in (False, True):
        VW = voynich(sa); tag = " sin letra alta" if sa else ""
        for dia, secs in (("A", ("H", "P")), ("B", ("H", "S", "B"))):
            pags = [(i, ws) for _, c, i, ws in VW if c == dia and i in secs and len(ws) >= 30]
            filas.append((f"**Voynich {dia}{tag}**", ", ".join(f"{s} {sum(t == s for t, _ in pags)}" for s in secs), afijos(pags, 2)))
    for nom, ob in referencias().items():
        pags = trocea(ob); filas.append((nom, ", ".join(f"{t} {sum(x == t for x, _ in pags)}" for t in ob), afijos(pags, 2)))
    for nom, temas, r in filas:
        p, s = r["pre"], r["suf"]
        out.append(f"| {nom} | {temas} | {p[0]*1000:.1f} ({p[1]:.0f}) | {s[0]*1000:.1f} ({s[1]:.0f}) | {s[0]/p[0]:.2f} |")
    (ROOT / "results/monje.md").write_text("\n".join(out) + "\n")
    print("\n".join(out))

if __name__ == "__main__":
    main()
