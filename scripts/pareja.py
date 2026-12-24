"""Campaña "cada palabra = 1-3 letras" sobre TODO el manuscrito con clave única (E54). Solo CPU, reanudable.

Configuración = troceo (par|tri|apr|palabra) × sección (B|A|todo) × dirección × lengua; por cada una, el texto real y
2 controles (wshuf: palabras barajadas; markov). Cada resultado es una línea de results/pareja.jsonl (lo ya hecho se
salta). Se detiene si aparece state/EMERGENCIA. Indicio de verdad = legibilidad MUY por encima de los controles y
acuerdo ~1 entre arranques. La legibilidad sola NO decide (los controles falsos llegan a ~0,5); decide el ACUERDO:
1,00 en los controles positivos (hasta con 30 % de errores) y 0,1-0,4 cuando no hay nada.
Uso: nice -n 5 .venv/bin/python -W ignore scripts/pareja.py [--splits par,tri] [--threads 8]
"""
import argparse
import json
import sys
import time
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from voynich import pareja as p  # noqa: E402
from voynich import derivadas  # noqa: E402
from voynich.gpu.safety import CpuGuard  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--splits", default="par,tri,apr,palabra")
ap.add_argument("--sections", default="B,A,todo")
ap.add_argument("--directions", default="fwd,rev,wordrev")
ap.add_argument("--threads", type=int, default=8)
ap.add_argument("--langs", help="lista, o 'derivadas' (abreviadas y sin vocales, E64)")
a = ap.parse_args()
LANGS = derivadas.TODAS if a.langs == "derivadas" else a.langs.split(",") if a.langs else derivadas.BASE
OUT = ROOT / "results" / f"pareja{p.sufijo_fusion()}.jsonl"  # VMS_FUSION -> pareja_fus.jsonl (E69)
done = set()
if OUT.exists():
    for ln in OUT.read_text().splitlines():
        done.add(json.loads(ln)["id"])
guard = CpuGuard(yaml.safe_load((ROOT / "config/search.yaml").read_text()).get("cpu_safety"), aux=True)
for split in a.splits.split(","):
    for sec in a.sections.split(","):
        lines = p.voynich_lines(sec)
        for d in a.directions.split(","):
            seq, cls, vocab, ws = p.build(lines, split, d)
            for lang in LANGS:
                cid = f"{split}/{sec}/{d}/{lang}"
                if cid in done:
                    continue
                if (ROOT / "state" / "EMERGENCIA").exists():
                    sys.exit("state/EMERGENCIA: parada")
                lm, t = p.lang_model(lang), time.time()
                rec = {"id": cid, "n": len(seq), "nsym": len(vocab), "cobertura": round(float((seq >= 0).mean()), 3)}
                for kind in ("real", "wshuf", "markov"):
                    s = seq if kind == "real" else p.control_seq(seq, ws, kind, 1)
                    res = p.solve(s, cls, lm, threads=a.threads, iters=200_000 if split.startswith("esq:") else 1_500_000)
                    rec[kind] = {"leg": round(p.leg(s, res[0][1], lm), 4), "acuerdo": round(p.agreement(s, res), 3),
                                 "sc": round(res[0][0] / int((s >= 0).sum()), 5)}
                    if kind == "real":
                        rec["texto"] = p.text(s, res[0][1])[:200]
                        rec["clave"] = {f"{c}:{x}": p.langmodel.ALPHABET[k] for (c, x), k in zip(vocab, res[0][1])}
                rec["delta"] = round(rec["real"]["leg"] - max(rec["wshuf"]["leg"], rec["markov"]["leg"]), 4)
                with OUT.open("a") as fh:
                    fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
                print(f"{cid:24s} n={rec['n']} sym={rec['nsym']} cob={rec['cobertura']} leg {rec['real']['leg']:.3f} "
                      f"(w {rec['wshuf']['leg']:.3f} m {rec['markov']['leg']:.3f}) acuerdo {rec['real']['acuerdo']:.2f}/"
                      f"{rec['wshuf']['acuerdo']:.2f} {time.time()-t:.0f}s {rec['texto'][:60]}", flush=True)
                guard.after_launch(time.time() - t, lambda: False)
