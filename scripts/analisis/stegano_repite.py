"""Repetición de los casos altos de E76 (Steganographia) con más semillas (usuario 2026-12-22, decisión 15).
Para cada configuración: el real con 2 semillas del solver más (0 = la original) y los controles wshuf y markov con 3 semillas nuevas (2, 3, 4).
Mismos parámetros que scripts/ocultos.py (200.000 iteraciones, 8 reinicios, modelo sin rachas). -> results/stegano_repite.md"""
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT))
from voynich import ocultos as oc, pareja as p, unica  # noqa: E402
from collections import Counter  # noqa: E402

CASOS = ["todas/linea/0/A/fr", "todas/parrafo/0/A/gl_pt_xv", "todas/parrafo/1/A/gmh", "todas/linea/1/A/gmh", "todas/linea/0/A/la", "todas/parrafo/1/B/fr"]
TH = int(sys.argv[1]) if len(sys.argv) > 1 else 6


def indexa(S, minimo=5):  # copia de scripts/ocultos.py
    voc = [x for x, c in Counter(x for x in S if x is not None).most_common() if c >= minimo]
    ix = {x: i for i, x in enumerate(voc)}
    return np.array([ix.get(x, -1) for x in S], np.int32), voc


o = ["# E76 · Steganographia: repetición de los casos altos con más semillas", "",
     "Original: real con la semilla 0 del solver y controles con la semilla 1. Aquí: real con semillas 0, 1 y 2; wshuf y markov con 2, 3 y 4.", "",
     "| configuración | real (semillas 0/1/2) | wshuf (2/3/4) | markov (2/3/4) | real − mejor control (peor caso) | texto (semilla 1) |", "|---|---|---|---|---|---|"]
for cid in CASOS:
    letras, un, d, sec, lang = cid.split("/"); d = int(d)
    T = oc.texto(sec)
    seq, voc = indexa(oc.steganographia(oc.unidades(T, un), d, letras))
    ws = [seq[i:i + 1] for i in range(len(seq))]
    cls = np.zeros(len(voc), np.int32); lm = unica.modelo_sin_rachas(lang)
    R, txt = [], ""
    for sd in (0, 1, 2):
        r = p.solve(seq, cls, lm, threads=TH, iters=200_000, seed=sd); R.append(round(p.leg(seq, r[0][1], lm), 3))
        if sd == 1: txt = p.text(seq, r[0][1])[:80]
    C = {}
    for kind in ("wshuf", "markov"):
        C[kind] = []
        for sd in (2, 3, 4):
            s = p.control_seq(seq, ws, kind, sd)
            r = p.solve(s, cls, lm, threads=TH, iters=200_000, seed=sd); C[kind].append(round(p.leg(s, r[0][1], lm), 3))
    peor = round(min(R) - max(C["wshuf"] + C["markov"]), 3)
    o.append(f"| {cid} | {' / '.join(map(str, R))} | {' / '.join(map(str, C['wshuf']))} | {' / '.join(map(str, C['markov']))} | {peor} | `{txt}` |")
    print(o[-1], flush=True)
(ROOT / "results/stegano_repite.md").write_text("\n".join(o) + "\n")
