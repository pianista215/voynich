"""E72 · "Bolsa de palabras" sobre TODO el manuscrito (clave única, sin mirar el orden de las palabras). Solo CPU, reanudable.

Configuración = troceo (esq:<esquema>, par, tri) × sección (B|A) × dirección (fwd|rev; sin orden, rev = wordrev) × lengua.
Por cada una: texto real y 2 controles (markov1 y markov2 DENTRO de la palabra). Cada resultado = una línea de
results/bolsa{_fus}.jsonl (lo hecho se salta). Indicio de verdad: palabras del diccionario y legibilidad MUY por encima
de los dos controles y acuerdo alto entre arranques (control positivo: ver state/bolsa_cp.log y BITACORA E72).
Uso: nice -n 5 .venv/bin/python -W ignore scripts/bolsa.py [--splits esq:verbose,par] [--threads 8]
"""
import argparse
import json
import sys
import time
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from voynich import bolsa as b  # noqa: E402
from voynich import pareja as p  # noqa: E402
from voynich import derivadas  # noqa: E402
from voynich.gpu.safety import CpuGuard  # noqa: E402
from voynich.tokenize import tokenize  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--splits", default="esq:verbose,esq:glyph_i,esq:glyph,esq:apr_todo,par,tri")
ap.add_argument("--sections", default="B,A")
ap.add_argument("--directions", default="fwd,rev")
ap.add_argument("--threads", type=int, default=8)
ap.add_argument("--langs")
a = ap.parse_args()
LANGS = a.langs.split(",") if a.langs else derivadas.BASE
OUT = ROOT / "results" / f"bolsa{p.sufijo_fusion()}.jsonl"
done = {json.loads(x)["id"] for x in OUT.read_text().splitlines()} if OUT.exists() else set()
guard = CpuGuard(yaml.safe_load((ROOT / "config/search.yaml").read_text()).get("cpu_safety"), aux=True)


def trocea(words, split):
    if split.startswith("esq:"):
        return [tokenize(w, split[4:]) for w in words]
    f = p._splitter(split, words)
    return [[f"{c}:{x}" for c, x in f(w)] for w in words]


for split in a.splits.split(","):
    for sec in a.sections.split(","):
        words = [w for ln in p.voynich_lines(sec) for w in ln if w]
        tok = trocea(words, split)
        for d in a.directions.split(","):
            wt = [t[::-1] for t in tok] if d == "rev" else tok
            _, vocab, ws = b.build(wt)
            if len(vocab) < 20:
                continue
            for lang in LANGS:
                cid = f"{split}/{sec}/{d}/{lang}"
                if cid in done:
                    continue
                if (ROOT / "state" / "EMERGENCIA").exists():
                    sys.exit("state/EMERGENCIA: parada")
                lm, t = b.lang_model(lang), time.time()
                rec = {"id": cid, "palabras": len(ws), "nsym": len(vocab)}
                for kind in ("real", "markov1", "markov2"):
                    w2 = ws if kind == "real" else b.control_ws(ws, len(vocab), int(kind[-1]), 1)
                    r, key = b.evalua(w2, len(vocab), lm, threads=a.threads)
                    rec[kind] = r if kind == "real" else {k: v for k, v in r.items() if k != "texto"}
                    if kind == "real":
                        rec["clave"] = {x: b.ALF[k] for x, k in zip(vocab, key)}
                ctl = max(("markov1", "markov2"), key=lambda k: rec[k]["leg"])
                rec["delta"] = round(rec["real"]["leg"] - rec[ctl]["leg"], 4)
                rec["delta_tok3"] = round(rec["real"]["tok3"] - max(rec["markov1"]["tok3"], rec["markov2"]["tok3"]), 4)
                with OUT.open("a") as fh:
                    fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
                print(f"{cid:28s} pal={len(ws)} sym={len(vocab)} leg {rec['real']['leg']:.3f} (m1 {rec['markov1']['leg']:.3f} "
                      f"m2 {rec['markov2']['leg']:.3f}) dic {rec['real']['tok3']:.3f} (m2 {rec['markov2']['tok3']:.3f}) "
                      f"tipos4 {rec['real']['tipos4']} acuerdo {rec['real']['acuerdo']:.2f} {time.time()-t:.0f}s "
                      f"{rec['real']['texto'][:60]}", flush=True)
                guard.after_launch(time.time() - t, lambda: False)
