"""E105: NOMENCLÁTOR sobre todo el manuscrito con clave única (palabras-código + deletreo homofónico). Solo CPU, reanudable.

Configuración = esquema de deletreo × T (nº de palabras-código: las T más frecuentes) × sección (B|A) × lengua; por cada una el texto
real y 2 controles (wshuf: palabras barajadas; markov). Una línea por configuración en results/nomen<sufijo>.jsonl (lo hecho se salta).
VMS_SIN_MAYUS=1 -> sin la letra alta inicial (decisión 16; sufijo _sm). Se detiene si aparece state/EMERGENCIA.
Indicio de verdad (control positivo, E105): acuerdo ~0,97 entre arranques y legibilidad del deletreo ~0,95-0,98; los controles deben
quedarse lejos. Uso: nice -n 5 .venv/bin/python -W ignore scripts/nomen.py [--threads 6]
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
from voynich import nomen as N  # noqa: E402
from voynich import pareja as P  # noqa: E402
from voynich.gpu.safety import CpuGuard  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--esquemas", default="glyph_i,verbose,glyph")
ap.add_argument("--T", default="60,30,120")
ap.add_argument("--sections", default="B,A")
ap.add_argument("--langs", default="la,it,la_rit,osp_xv,ca,fr,oc,gmh,dum,enm,osp_med,gp,gl_pt_xv,nl_xv,gml,pcd")
ap.add_argument("--threads", type=int, default=6)
ap.add_argument("--iters", type=int, default=2_000_000)
ap.add_argument("--restarts", type=int, default=4)
a = ap.parse_args()
OUT = ROOT / "results" / f"nomen{P.sufijo_fusion()}.jsonl"
done = set()
if OUT.exists():
    done = {json.loads(ln)["id"] for ln in OUT.read_text().splitlines() if ln.strip()}
guard = CpuGuard(yaml.safe_load((ROOT / "config/search.yaml").read_text()).get("cpu_safety"), aux=True)
D_cache = {}
for T in map(int, a.T.split(",")):
    for esq in a.esquemas.split(","):
        for sec in a.sections.split(","):
            lines = P.voynich_lines(sec)
            seq, isw, vocab, ws = N.construye(lines, T=T, esquema=esq)
            for lang in a.langs.split(","):
                cid = f"{esq}/T{T}/{sec}/{lang}"
                if cid in done:
                    continue
                if (ROOT / "state" / "EMERGENCIA").exists():
                    sys.exit("state/EMERGENCIA: parada")
                lm = P.lang_model(lang)
                D = D_cache.setdefault(lang, N.diccionario(lang, M=300))
                t = time.time()
                rec = {"id": cid, "n": int(len(seq)), "nsym": int(len(isw)), "codigos": int(isw.sum()),
                       "cobertura": round(float((seq >= 0).mean()), 3)}
                for kind in ("real", "wshuf", "markov"):
                    s = seq if kind == "real" else N.controles(seq, ws, kind, 1)
                    res = N.solve(s, isw, D, lm, iters=a.iters, restarts=a.restarts, threads=a.threads)
                    k = res[0][1]
                    rec[kind] = {"leg": round(N.legibilidad(s, isw, k, D, lm), 4), "acuerdo": round(N.acuerdo(s, isw, res), 3),
                                 "sc": round(res[0][0] / int((s >= 0).sum()), 5)}
                    if kind == "real":
                        rec["texto"] = N.texto(s[:300], isw, k, D)[:400]
                        rec["clave"] = {f"{c}:{x}": (D["words"][kk] if c == "W" else P.langmodel.ALPHABET[kk])
                                        for (c, x), kk in zip(vocab, k)}
                rec["delta"] = round(rec["real"]["leg"] - max(rec["wshuf"]["leg"], rec["markov"]["leg"]), 4)
                rec["delta_acuerdo"] = round(rec["real"]["acuerdo"] - max(rec["wshuf"]["acuerdo"], rec["markov"]["acuerdo"]), 3)
                with OUT.open("a") as fh:
                    fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
                print(f"{cid:28s} n={rec['n']} sym={rec['nsym']} leg {rec['real']['leg']:.3f} (w {rec['wshuf']['leg']:.3f} "
                      f"m {rec['markov']['leg']:.3f}) acuerdo {rec['real']['acuerdo']:.2f}/{rec['wshuf']['acuerdo']:.2f}/"
                      f"{rec['markov']['acuerdo']:.2f} {time.time()-t:.0f}s {rec['texto'][:70]}", flush=True)
                guard.after_launch(time.time() - t, lambda: False)
