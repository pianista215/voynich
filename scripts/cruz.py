"""E66 · Corte cruzado: los espacios caen DENTRO de las letras (E62: el final de una palabra condiciona el principio de la
siguiente, y el enlace se corta en cada línea). Dos variantes, clave única por sección:
  cruz  = una letra por [final de palabra + principio de la siguiente] (principio inicial y final último de línea, sueltos)
  union = grupos de glifos normales (verbose), pero el último de una palabra y el primero de la siguiente forman UN símbolo
Control positivo "cp": texto real con los símbolos del Voynich (cada uno una letra). -> results/cruz.jsonl
"""
import argparse
import sys
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from voynich import derivadas, langmodel, pareja as p, unica  # noqa: E402
from voynich.tokenize import tokenize  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--variantes", default="cruz,union")
ap.add_argument("--sections", default="todo,B,A")
ap.add_argument("--directions", default="fwd,rev")
ap.add_argument("--langs")
ap.add_argument("--threads", type=int, default=8)
ap.add_argument("--cp", action="store_true", help="control positivo")
a = ap.parse_args()
LANGS = derivadas.TODAS if a.langs == "derivadas" else a.langs.split(",") if a.langs else derivadas.BASE


def trozos(ln, var):
    """Línea (palabras o None) -> lista de trozos (listas de símbolos)."""
    out, prev = [], "^"                                   # prev = final pendiente de unir
    for w in ln:
        if w is None:
            out.append([None]); prev = "^"; continue
        if var == "cruz":
            s = p.split_par(w); h = s[0][1] if s[0][0] == 0 else ""; r = s[-1][1] if s[-1][0] != 0 else ""
            out.append([f"{prev}|{h}"]); prev = r
        else:
            t = tokenize(w, "verbose"); out.append([f"{prev}|{t[0]}"] + t[1:-1]); prev = t[-1] if len(t) > 1 else ""
    out.append([f"{prev}|$"])
    return out


def configs():
    for var in a.variantes.split(","):
        for sec in a.sections.split(","):
            L = p.voynich_lines(sec)
            for d in a.directions.split(","):
                T = [t for ln in L for t in trozos(ln, var)]
                if d == "rev": T = [t[::-1] for t in T[::-1]]
                for mc in (3, 8) if var == "cruz" else (8,):
                    cnt = Counter(x for t in T for x in t if x); voc = [x for x, c in cnt.most_common() if c >= mc]; ix = {x: i for i, x in enumerate(voc)}
                    ws = [np.array([ix.get(x, -1) for x in t], np.int32) for t in T]; seq = np.concatenate(ws)
                    for lang in LANGS:
                        yield f"{var}/{sec}/{d}/{mc}/{lang}", seq, ws, np.zeros(len(voc), np.int32), voc, lang


def control():
    rng = np.random.default_rng(1)
    for cid, seq, ws, cls, voc, lang in configs():
        lm = p.lang_model(lang); n = len(seq); fr = np.bincount(seq[seq >= 0], minlength=len(voc)).astype(float)
        w = (ROOT / "data/lang" / lang / "corpus.txt").read_text().split(); x = langmodel.to_ids("".join(w[int(len(w) * .8):])).astype(int)[:n]
        f = np.bincount(x, minlength=24).astype(float); need = f / f.sum() * fr.sum(); let = np.zeros(len(voc), int)
        for i in np.argsort(-fr): let[i] = np.argmax(need * (rng.random(24) < .6)); need[let[i]] -= fr[i]
        pool = {l: (np.flatnonzero(let == l), fr[let == l]) for l in range(24)}
        s = np.array([rng.choice(pool[l][0], p=pool[l][1] / pool[l][1].sum()) if len(pool[l][0]) else -1 for l in x], np.int32)
        s[rng.random(len(s)) < (seq < 0).mean()] = -1
        r = p.solve(s, cls, lm, threads=a.threads, iters=1_500_000 if len(voc) > 400 else 600_000); y = s[s >= 0]
        print(f"CONTROL {cid} n={len(s)} sym={len(voc)} cobertura {(seq>=0).mean():.2f} acierto {[round(float((k[y]==let[y]).mean()),2) for _,k in r][:6]}", flush=True)


if a.cp:
    control()
else:
    unica.ataca("cruz.jsonl", configs(), threads=a.threads, iters=1_000_000)
