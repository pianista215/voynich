"""Bucle común de los ataques de clave única (E65-E66): real + 2 controles, reanudable en un .jsonl, con guardián térmico."""
import json
import sys
import time

import numpy as np
import yaml

from . import langmodel, pareja as p
from .gpu.safety import CpuGuard


def ataca(out, configs, threads=8, restarts=8, iters=1_500_000):
    """configs: iterador de (id, seq, ws, cls, vocab, lang). ws = trozos (arrays) que baraja el control wshuf."""
    f = p.ROOT / "results" / out
    done = {json.loads(x)["id"] for x in f.read_text().splitlines()} if f.exists() else set()
    guard = CpuGuard(yaml.safe_load((p.ROOT / "config/search.yaml").read_text()).get("cpu_safety"))
    for cid, seq, ws, cls, voc, lang in configs:
        if cid in done:
            continue
        if (p.ROOT / "state" / "EMERGENCIA").exists():
            sys.exit("state/EMERGENCIA: parada")
        lm, t = p.lang_model(lang), time.time(); n = int((seq >= 0).sum()); rec = {"id": cid, "n": n, "nsym": len(voc)}
        for kind in ("real", "wshuf", "markov"):
            s = seq if kind == "real" else p.control_seq(seq, ws, kind, 1)
            r = p.solve(s, cls, lm, threads=threads, restarts=restarts, iters=iters); x = s[s >= 0]
            rec[kind] = {"sc": round(r[0][0] / n, 4), "leg": round(p.leg(s, r[0][1], lm), 3),
                         "ac2": round(float((r[0][1][x] == r[1][1][x]).mean()), 3), "ac4": round(p.agreement(s, r), 3)}
            if kind == "real":
                rec["texto"] = p.text(s, r[0][1])[:200]
                rec["clave"] = {str(v): langmodel.ALPHABET[k] for v, k in list(zip(voc, r[0][1]))[:200]}
        rec["delta"] = round(rec["real"]["leg"] - max(rec["wshuf"]["leg"], rec["markov"]["leg"]), 3)
        with f.open("a") as fh:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
        a, b, c = rec["real"], rec["wshuf"], rec["markov"]
        print(f"{cid:34s} n={n} sym={len(voc)} ac2 {a['ac2']:.2f} (w {b['ac2']:.2f} m {c['ac2']:.2f}) leg {a['leg']:.2f} (w {b['leg']:.2f} m {c['leg']:.2f}) "
              f"sc {a['sc']:.3f} (w {b['sc']:.3f} m {c['sc']:.3f}) {time.time()-t:.0f}s {rec['texto'][:40]}", flush=True)
        guard.after_launch(time.time() - t, lambda: False)
