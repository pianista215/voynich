"""E67 · Mensaje escondido en UNA PARTE del texto (idea 4 de E62): el resto sería relleno y el mensaje iría en
  ini_linea   primer glifo de cada línea de párrafo (acróstico)      fin_linea   último glifo de cada línea de párrafo
  ini_palabra primer glifo de cada palabra                           fin_palabra último glifo de cada palabra
  altas       letras altas (k t p f cth ckh cph cfh), por PAREJAS no solapadas (8 tipos solos no bastan para 24 letras)
Clave única homofónica (símbolo -> letra) por sección; real frente a wshuf (orden barajado) y markov.
Control positivo --cp: texto real cifrado con el mismo nº de símbolos y largo. -> results/parte.jsonl
"""
import argparse
import sys
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from voynich import derivadas, unica  # noqa: E402
from voynich.search import pages  # noqa: E402
from voynich.tokenize import tokenize  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--partes", default="ini_linea,fin_linea,altas,ini_palabra,fin_palabra")
ap.add_argument("--sections", default="todo,B,A")
ap.add_argument("--directions", default="fwd,rev")
ap.add_argument("--langs")
ap.add_argument("--threads", type=int, default=8)
ap.add_argument("--cp", action="store_true", help="control positivo")
ap.add_argument("--repite", action="store_true", help="repite solo lo atascado, sin premio a las rachas -> parte_bis.jsonl")
a = ap.parse_args()
LANGS = derivadas.TODAS if a.langs == "derivadas" else a.langs.split(",") if a.langs else derivadas.BASE
ALTAS = {"k", "t", "p", "f", "ckh", "cth", "cph", "cfh"}


def lineas(sec):
    """Líneas de PÁRRAFO (sin etiquetas ni textos circulares) como listas de palabras en glifos."""
    for pg in pages().values():
        if pg.illustration == "combo" or (sec in "AB" and pg.currier != sec):
            continue
        for tipo, ln in pg.items:
            ws = [tokenize(w, "glyph") for w in ln.replace(",", ".").split(".") if w and "?" not in w]
            if tipo == "P" and ws:
                yield ws


def simbolos(parte, sec):
    L = list(lineas(sec))
    if parte == "ini_linea": return [ws[0][0] for ws in L]
    if parte == "fin_linea": return [ws[-1][-1] for ws in L]
    if parte == "ini_palabra": return [w[0] for ws in L for w in ws]
    if parte == "fin_palabra": return [w[-1] for ws in L for w in ws]
    g = [x for ws in L for w in ws for x in w if x in ALTAS]
    return [g[i] + "+" + g[i + 1] for i in range(0, len(g) - 1, 2)]


def configs():
    for parte in a.partes.split(","):
        for sec in a.sections.split(","):
            S0 = simbolos(parte, sec)
            for d in a.directions.split(","):
                S = S0[::-1] if d == "rev" else S0
                voc = [x for x, c in Counter(S).most_common() if c >= 3]; ix = {x: i for i, x in enumerate(voc)}
                seq = np.array([ix.get(x, -1) for x in S], np.int32); ws = [seq[i:i + 1] for i in range(len(seq))]
                for lang in LANGS:
                    yield f"{parte}/{sec}/{d}/{lang}", seq, ws, np.zeros(len(voc), np.int32), voc, lang


def atascadas():
    """Configuraciones de parte.jsonl cuya letra más usada supera en > 0,10 a la de la lengua, sin que lo obligue el recuento
    (si UN símbolo ya supera a toda letra de la lengua en > 0,10, la configuración es imposible y no se repite)."""
    import json
    n = {}
    for x in (ROOT / "results/parte.jsonl").read_text().splitlines():
        r = json.loads(x); parte, sec, _, lang = r["id"].split("/")
        if (parte, sec) not in n:
            n[parte, sec] = Counter(simbolos(parte, sec))
        c = n[parte, sec]; tot = sum(c.values()); u = Counter()
        for g, l in r["clave"].items():
            u[l] += c[g] / tot
        tope = float(unica.p.lang_model(lang)["u"].max()) + .10
        if max(u.values()) > tope >= max(c.values()) / tot:
            yield r["id"]


if a.repite:
    ids = set(atascadas()); print(len(ids), "configuraciones atascadas", flush=True)
    unica.ataca("parte_bis.jsonl", (c for c in configs() if c[0] in ids), threads=a.threads, iters=600_000,
                modelo=unica.modelo_sin_rachas)
elif a.cp:
    for cid, seq, ws, cls, voc, lang in configs():
        unica.control_positivo(cid, seq, voc, lang, threads=a.threads)
else:
    unica.ataca("parte.jsonl", configs(), threads=a.threads)
