"""E61 · "Cada palabra del Voynich es un NÚMERO y cada número una letra" (idea aceptada por el usuario, 2026-12-10).

No hace falta suponer cómo se forma el número: cada palabra distinta es un símbolo y varias palabras pueden valer la misma
letra (homófonos). Si fuera cierto, sea cual sea la regla del número, saldría aquí. Clave única por sección; solver de E54.
Variantes: sección (B|A|todo) × dirección × mínimo de apariciones (3|6) × espacios dudosos (sep: la coma de la
transcripción separa | une). Cada configuración lleva real + wshuf (palabras barajadas) + markov; y por lengua y sección un
control positivo "cp/..." (texto real de la lengua escrito con las palabras del Voynich). Criterio: `ac2` = acuerdo entre
los dos mejores arranques (~1 si hay solución). Reanudable: results/numeros.jsonl.
Uso: nice -n 5 .venv/bin/python -W ignore scripts/numeros.py [--threads 8]
"""
import argparse
import json
import os
import re
import sys
import time
from collections import Counter
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from voynich import langmodel, limpia, pareja as p  # noqa: E402
from voynich import derivadas  # noqa: E402
from voynich.gpu.safety import CpuGuard  # noqa: E402
from voynich.search import pages  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--threads", type=int, default=8)
ap.add_argument("--restarts", type=int, default=16)
ap.add_argument("--solo", help="filtro (regex) de identificadores")
ap.add_argument("--langs", help="lista, o 'derivadas' (abreviadas y sin vocales, E64)")
a = ap.parse_args()
LANGS = derivadas.TODAS if a.langs == "derivadas" else a.langs.split(",") if a.langs else derivadas.BASE
OUT = ROOT / "results" / f"numeros{p.sufijo_fusion()}.jsonl"  # VMS_FUSION -> numeros_fus.jsonl (E69)
done = {json.loads(x)["id"] for x in OUT.read_text().splitlines()} if OUT.exists() else set()
guard = CpuGuard(yaml.safe_load((ROOT / "config/search.yaml").read_text()).get("cpu_safety"), aux=True)
NL = langmodel.NL


def palabras(sec, sep):
    out = []; prim = limpia.primeras() if os.environ.get("VMS_SIN_MAYUS") else {}   # decisión 16: sin la letra alta inicial de párrafo
    for pg in pages().values():
        if pg.illustration == "combo" or (sec in "AB" and pg.currier != sec):
            continue
        for k, ln in enumerate(pg.lines):
            ws = [w for w in ln.replace(",", "." if sep else "").split(".") if w]
            if ws and k in prim.get(pg.folio, ()):
                ws[0] = limpia.sin_mayuscula(ws[0])
            out += [p.fusiona(w) if re.fullmatch("[a-z]+", w) else None for w in ws]
    return out


def ids(words, mc):
    v = [w for w, c in Counter(w for w in words if w).most_common() if c >= mc]
    ix = {w: i for i, w in enumerate(v)}
    return np.array([ix.get(w, -1) for w in words], np.int32), v


def positivo(words, lang, rng):
    """Texto real no visto: cada palabra distinta del Voynich recibe una letra al azar (según frecuencia) y cada letra del
    claro se escribe con una de sus palabras, elegida según su frecuencia real."""
    txt = (ROOT / "data/lang" / lang / "corpus.txt").read_text().split()
    x = langmodel.to_ids("".join(txt[int(len(txt) * 0.8):])).astype(int)[:len(words)]
    c = Counter(w for w in words if w); ws = np.array(list(c)); fr = np.array([c[w] for w in ws], float)
    f = np.bincount(x, minlength=NL).astype(float); need = f / f.sum() * fr.sum(); let = np.zeros(len(ws), int)
    for i in np.argsort(-fr):                       # reparto voraz: cada palabra a la letra a la que más masa le falta
        l = int(np.argmax(need * (rng.random(NL) < 0.6))); let[i] = l; need[l] -= fr[i]
    pool = {l: (np.flatnonzero(let == l), fr[let == l]) for l in range(NL)}
    out, tr = [], []
    for l in x:
        o, q = pool[l]
        out.append(ws[rng.choice(o, p=q / q.sum())] if len(o) else None)
    return [None if rng.random() < 0.02 else w for w in out], dict(zip(ws, let))


def corre(seq, nv, lm):
    r = p.solve(seq, np.zeros(nv, np.int32), lm, threads=a.threads, restarts=a.restarts, iters=1_500_000)
    s = seq[seq >= 0]
    return r, {"sc": round(r[0][0] / len(s), 4), "sc2": round(r[1][0] / len(s), 4), "leg": round(p.leg(seq, r[0][1], lm), 3),
               "ac2": round(float((r[0][1][s] == r[1][1][s]).mean()), 3), "ac4": round(p.agreement(seq, r), 3)}


def guarda(rec):
    with OUT.open("a") as fh:
        fh.write(json.dumps(rec, ensure_ascii=False) + "\n")


for mc in (3, 6):
    for sep in (True, False):
        for sec in ("todo", "B", "A"):
            W = palabras(sec, sep)
            for d in ("cp", "fwd", "rev"):
                if d == "cp" and not sep:
                    continue
                for lang in LANGS:
                    cid = f"{d}/{sec}/{'sep' if sep else 'une'}/{mc}/{lang}"
                    if cid in done or (a.solo and not re.match(a.solo, cid)):
                        continue
                    if (ROOT / "state" / "EMERGENCIA").exists():
                        sys.exit("state/EMERGENCIA: parada")
                    lm, t = p.lang_model(lang), time.time(); rng = np.random.default_rng(1)
                    if d == "cp":
                        w2, let = positivo(W, lang, rng); seq, v = ids(w2, mc)
                        r, m = corre(seq, len(v), lm); tr = np.array([let[w] for w in v]); s = seq[seq >= 0]
                        rec = {"id": cid, "n": len(s), "tipos": len(v), "acierto": round(float((r[0][1][s] == tr[s]).mean()), 3), "real": m}
                        print(f"{cid:24s} CONTROL POSITIVO acierto {rec['acierto']:.2f} ac2 {m['ac2']:.2f} sc {m['sc']:.3f} {time.time()-t:.0f}s", flush=True)
                    else:
                        seq, v = ids(W[::-1] if d == "rev" else W, mc)
                        r, m = corre(seq, len(v), lm)
                        rec = {"id": cid, "n": int((seq >= 0).sum()), "tipos": len(v), "real": m, "texto": p.text(seq, r[0][1])[:200],
                               "clave": {w: langmodel.ALPHABET[k] for w, k in zip(v[:200], r[0][1])}}
                        one = [np.array([x], np.int32) for x in seq]
                        for k in ("wshuf", "markov"):
                            rec[k] = corre(p.control_seq(seq, one, k, 1), len(v), lm)[1]
                        print(f"{cid:24s} n={rec['n']} tipos={len(v)} ac2 {m['ac2']:.2f} (w {rec['wshuf']['ac2']:.2f} m {rec['markov']['ac2']:.2f}) "
                              f"sc {m['sc']:.3f} (w {rec['wshuf']['sc']:.3f} m {rec['markov']['sc']:.3f}) {time.time()-t:.0f}s {rec['texto'][:50]}", flush=True)
                    guarda(rec)
                    guard.after_launch(time.time() - t, lambda: False)
