"""E60 · Glifos que no valen nada, clave única (ver voynich/nulos.py). Reanudable: results/nulos.jsonl.
Esquema × sección (B|A) × dirección × lengua; real + wshuf + markov. Criterio: `ac2` (acuerdo entre los dos mejores
arranques; ~1 si hay solución) Y puntuación claramente > 0 (control positivo +0,33; < 0 = peor que no leer nada): el
acuerdo solo no basta, con tan pocos símbolos puede converger a un óptimo falso.
Uso: nice -n 5 .venv/bin/python -W ignore scripts/nulos.py [--schemes glyph^,verbose] [--directions fwd]
"""
import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from voynich import langmodel, nulos, pareja as p  # noqa: E402
from voynich import derivadas  # noqa: E402
from voynich.gpu.safety import CpuGuard  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--schemes", default="glyph^,verbose")
ap.add_argument("--sections", default="B,A")
ap.add_argument("--directions", default="fwd,rev,wordrev")
ap.add_argument("--threads", type=int, default=8)
ap.add_argument("--iters", type=int, default=50_000)
ap.add_argument("--max-n", type=int, default=60_000, help="recorta el texto (a 60.000 glifos el control va al 100 %%)")
ap.add_argument("--langs", help="lista, o 'derivadas' (abreviadas y sin vocales, E64)")
a = ap.parse_args()
LANGS = derivadas.TODAS if a.langs == "derivadas" else a.langs.split(",") if a.langs else derivadas.BASE
OUT = ROOT / "results" / "nulos.jsonl"
done = {json.loads(x)["id"] for x in OUT.read_text().splitlines()} if OUT.exists() else set()
guard = CpuGuard(yaml.safe_load((ROOT / "config/search.yaml").read_text()).get("cpu_safety"), aux=True)
for d in a.directions.split(","):
    for sch in a.schemes.split(","):
        for sec in a.sections.split(","):
            seq, voc, ws = nulos.build(p.voynich_lines(sec), sch, d)
            cut = int(np.searchsorted(np.cumsum([len(w) for w in ws]), a.max_n)); ws = ws[:cut]; seq = np.concatenate(ws)
            for lang in LANGS:
                cid = f"{sch}/{sec}/{d}/{lang}"
                if cid in done:
                    continue
                if (ROOT / "state" / "EMERGENCIA").exists():
                    sys.exit("state/EMERGENCIA: parada")
                lm, t = p.lang_model(lang), time.time()
                rec = {"id": cid, "n": len(seq), "nsym": len(voc)}
                for kind in ("real", "wshuf", "markov"):
                    s = seq if kind == "real" else p.control_seq(seq, ws, kind, 1)
                    res = nulos.solve(s, len(voc), lm, threads=a.threads, iters=a.iters)
                    x = s[s >= 0]; k0, k1 = res[0][1], res[1][1]
                    rec[kind] = {"sc": round(res[0][0], 4), "sc2": round(res[1][0], 4), "ac2": round(float((k0[x] == k1[x]).mean()), 3),
                                 "nulo": round(float((k0[x] == 24).mean()), 3)}
                    if kind == "real":
                        rec["nulos"] = [voc[i] for i in np.flatnonzero(k0 == 24)]; rec["texto"] = nulos.text(s, k0)[:200]
                        rec["clave"] = {v: (langmodel.ALPHABET + "-")[k] for v, k in zip(voc, k0)}
                with OUT.open("a") as fh:
                    fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
                r, w, m = rec["real"], rec["wshuf"], rec["markov"]
                print(f"{cid:22s} n={rec['n']} sym={rec['nsym']} ac2 {r['ac2']:.2f} (w {w['ac2']:.2f} m {m['ac2']:.2f}) sc {r['sc']:.3f} "
                      f"(w {w['sc']:.3f} m {m['sc']:.3f}) nulo {r['nulo']:.2f} {time.time()-t:.0f}s {rec['texto'][:40]}", flush=True)
                guard.after_launch(time.time() - t, lambda: False)
