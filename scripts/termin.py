"""Campaña "final de palabra = terminación abreviada" (E55; idea del usuario: el "9"). Igual que scripts/pareja.py:
texto entero, clave única, real frente a wshuf y markov, reanudable (results/termin.jsonl).
Uso: nice -n 5 .venv/bin/python -W ignore scripts/termin.py [--directions fwd]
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
from voynich import termin as tm  # noqa: E402
from voynich.gpu.safety import CpuGuard  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--kinds", default="rima,ult")
ap.add_argument("--sections", default="A,B")
ap.add_argument("--directions", default="fwd,rev,wordrev")
ap.add_argument("--threads", type=int, default=8)
ap.add_argument("--iters", type=int, default=300_000)
a = ap.parse_args()
LANGS = list(yaml.safe_load((ROOT / "config/languages.yaml").read_text()))
OUT = ROOT / "results" / "termin.jsonl"
done = {json.loads(x)["id"] for x in OUT.read_text().splitlines()} if OUT.exists() else set()
guard = CpuGuard(yaml.safe_load((ROOT / "config/search.yaml").read_text()).get("cpu_safety"), aux=True)
for d in a.directions.split(","):
    for sec in a.sections.split(","):
        for kind in a.kinds.split(","):
            seq, cls, vocab, ws = tm.build(p.voynich_lines(sec), kind, d)
            for lang in LANGS:
                cid = f"{kind}/{sec}/{d}/{lang}"
                if cid in done:
                    continue
                if (ROOT / "state" / "EMERGENCIA").exists():
                    sys.exit("state/EMERGENCIA: parada")
                t = time.time()
                U, lists = tm.units(lang, ini=d != "fwd")
                if cls.max() < 2:
                    lists = lists[: cls.max() + 1]
                N = int((seq >= 0).sum())
                rec = {"id": cid, "n": len(seq), "nsym": len(vocab)}
                for k in ("real", "wshuf", "markov"):
                    s = seq if k == "real" else p.control_seq(seq, ws, k, 1)
                    res = tm.solve(s, cls, lang, U, lists, iters=a.iters, threads=a.threads)
                    rec[k] = {"sc": round(res[0][0] / N, 5), "acuerdo": round(p.agreement(s, res), 3)}
                    if k == "real":
                        rec["texto"] = tm.text(s, res[0][1], U)[:250]
                        rec["clave"] = {f"{c}:{x}": U[q] for (c, x), q in zip(vocab, res[0][1])}
                rec["delta"] = round(rec["real"]["sc"] - max(rec["wshuf"]["sc"], rec["markov"]["sc"]), 5)
                with OUT.open("a") as fh:
                    fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
                print(f"{cid:24s} n={N} sym={rec['nsym']} sc {rec['real']['sc']:.3f} (w {rec['wshuf']['sc']:.3f} "
                      f"m {rec['markov']['sc']:.3f}) acuerdo {rec['real']['acuerdo']:.2f}/{rec['wshuf']['acuerdo']:.2f} "
                      f"{time.time()-t:.0f}s {rec['texto'][:60]}", flush=True)
                guard.after_launch(time.time() - t, lambda: False)
