"""E65 · Una clave por BIFOLIO (hoja doblada = 4 páginas) y por mano de escriba (E62: el ajuste cambia por bifolio).
Homofónico, grupo de glifos = letra (verbose | glyph | apr_todo). Control positivo: 100 % con 1.000 símbolos (36 homófonos).
Cada bifolio × esquema × dirección × lengua: real + wshuf + markov -> results/bifolio.jsonl. Además del caso suelto, mirar la
media por lengua sobre los 52 bifolios (real − controles): una lengua correcta destacaría en casi todos.
Uso: nice -n 5 .venv/bin/python -W ignore scripts/bifolio.py [--directions fwd] [--langs la,it]
"""
import argparse
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from voynich import derivadas, unica  # noqa: E402
from voynich.search import pages  # noqa: E402
from voynich.tokenize import tokenize  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--schemes", default="verbose,glyph,apr_todo")
ap.add_argument("--directions", default="fwd,rev,wordrev")
ap.add_argument("--langs")
ap.add_argument("--threads", type=int, default=8)
a = ap.parse_args()
LANGS = derivadas.TODAS if a.langs == "derivadas" else a.langs.split(",") if a.langs else derivadas.BASE
U = defaultdict(list)
for pg in pages().values():
    if pg.illustration == "combo":
        continue
    W = [w if re.fullmatch("[a-z]+", w) else None for t in pg.lines for w in re.split("[.,]", t) if w]
    if pg.vars.get("B"):
        U[f"bif_{pg.vars['Q']}{pg.vars['B']}"] += W
    if pg.vars.get("H") in set("2345"):
        U[f"mano_{pg.vars['H']}"] += W


def configs():
    for d in a.directions.split(","):
        for sch in a.schemes.split(","):
            for u, W in U.items():
                x = [tokenize(w, sch) if w else [None] for w in W]
                if d != "fwd": x = [y[::-1] for y in x]
                if d == "rev": x = x[::-1]
                cnt = Counter(t for y in x for t in y if t); n = sum(cnt.values())
                if n < 600:
                    continue
                voc = [t for t, c in cnt.most_common() if c >= max(4, n // 1000)]; ix = {t: i for i, t in enumerate(voc)}
                ws = [np.array([ix.get(t, -1) for t in y], np.int32) for y in x]
                for lang in LANGS:
                    yield f"{u}/{sch}/{d}/{lang}", np.concatenate(ws), ws, np.zeros(len(voc), np.int32), voc, lang


unica.ataca("bifolio.jsonl", configs(), threads=a.threads, iters=80_000)
