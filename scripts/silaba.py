#!/usr/bin/env python3
"""E112: SÍLABA POR PARTES. Controles positivos (--controles) y campaña sobre el Voynich (--voynich, más adelante).

Controles (decisión 15: varias semillas, largo real, errores): cada uno se guarda en results/silaba_control.jsonl (reanudable).
Uso: .venv/bin/python scripts/silaba.py --controles [--threads 6 --iters 3000000 --restarts 4]
"""
import argparse, json, sys, time
from pathlib import Path
import yaml
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from voynich import silaba as S  # noqa: E402
from voynich.gpu.safety import CpuGuard  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--controles", action="store_true")
ap.add_argument("--voynich", action="store_true")
ap.add_argument("--sections", default="todo,B")
ap.add_argument("--cabeza", default="si", help="si|no|si,no (no = la cabeza qo-/o-/y-... se ignora)")
ap.add_argument("--langs", default="la,it,la_rit,osp_xv,ca,fr,oc,gmh,dum,enm,osp_med,gp,gl_pt_xv,nl_xv,gml,pcd")
ap.add_argument("--min-count", type=int, default=5)
ap.add_argument("--solo", default="", help="ids de control separados por comas")
ap.add_argument("--threads", type=int, default=6)
ap.add_argument("--iters", type=int, default=3_000_000)
ap.add_argument("--restarts", type=int, default=4)
a = ap.parse_args()
guard = CpuGuard(yaml.safe_load((ROOT / "config/search.yaml").read_text()).get("cpu_safety"), aux=True)

# Voynich: todo ≈ 34.900 palabras (379 principios y 99 rimas con ≥ 5 apariciones, 95 % visible); A ≈ 11.200; B ≈ 23.100.
CONTROLES = [
    ("la_voy_s1", dict(lang="la", nsil=34000, nsim=(1300, 170), min_count=5, seed=1)),
    ("la_voy_s2", dict(lang="la", nsil=34000, nsim=(1300, 170), min_count=5, seed=2)),
    ("la_voy_err5", dict(lang="la", nsil=34000, nsim=(1300, 170), min_count=5, err=0.05, seed=3)),
    ("la_A", dict(lang="la", nsil=11000, nsim=(600, 120), min_count=5, seed=4)),
    ("la_coda", dict(lang="la", nsil=34000, nsim=(1300, 170), min_count=5, seed=5, modo="coda")),
    ("it_voy", dict(lang="it", nsil=34000, nsim=(1300, 170), min_count=5, seed=1)),
    ("osp_xv_voy", dict(lang="osp_xv", nsil=34000, nsim=(1300, 170), min_count=5, seed=1)),
    ("gmh_voy", dict(lang="gmh", nsil=34000, nsim=(1300, 170), min_count=5, seed=1)),
    ("fr_voy", dict(lang="fr", nsil=34000, nsim=(1300, 170), min_count=5, seed=1)),
]
if a.controles:
    OUT = ROOT / "results/silaba_control.jsonl"
    hechos = {json.loads(l)["id"] for l in OUT.open()} if OUT.exists() else set()
    for cid, cfg in CONTROLES:
        if cid in hechos or (a.solo and cid not in a.solo.split(",")):
            continue
        if (ROOT / "state" / "EMERGENCIA").exists():
            sys.exit("state/EMERGENCIA: parada")
        t = time.time()
        r = S.control(**cfg, iters=a.iters, restarts=a.restarts, threads=a.threads)
        r = {"id": cid, "cfg": {k: v for k, v in cfg.items()}, **r, "segundos": round(time.time() - t)}
        with OUT.open("a") as fh:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
        print(f"{cid:12s} acierto {r['acierto']:.3f} letras {r['acierto_letras']:.3f} {r['por_clase']} acuerdo {r['acuerdo']:.3f} "
              f"leg {r['leg']:.3f} (verdad {r['leg_verdad']:.3f}) sim {r['simbolos']} vis {r['visibles']:.3f} {r['segundos']}s", flush=True)
        print("   ", r["texto"][:90]); print("   ", r["verdad"][:90], flush=True)
        guard.after_launch(time.time() - t, lambda: False)

if a.voynich:
    from voynich import pareja as P
    OUT = ROOT / f"results/silaba{P.sufijo_fusion()}.jsonl"           # VMS_SIN_MAYUS=1 -> _sm, VMS_FUSION -> _fus
    hechos = {json.loads(l)["id"] for l in OUT.open()} if OUT.exists() else set()
    for cab in a.cabeza.split(","):
        for sec in a.sections.split(","):
            lines = P.voynich_lines(sec)
            seq, cls, vocab, ws = S.construye(lines, cabeza=(cab == "si"), min_count=a.min_count)
            for lang in a.langs.split(","):
                cid = f"cab{cab}/{sec}/{lang}"
                if cid in hechos:
                    continue
                if (ROOT / "state" / "EMERGENCIA").exists():
                    sys.exit("state/EMERGENCIA: parada")
                lm = P.lang_model(lang)
                inv = S.inventario(lang, "ar")
                t = time.time()
                rec = {"id": cid, "n": int(len(seq)), "nsym": int(len(cls)), "cobertura": round(float((seq >= 0).mean()), 3)}
                for kind in ("real", "wshuf", "markov"):
                    sq = seq if kind == "real" else P.control_seq(seq, ws, kind, 1)
                    res = S.solve(sq, cls, inv, lm, iters=a.iters, restarts=a.restarts, threads=a.threads)
                    k = res[0][1]
                    rec[kind] = {"leg": round(S.legibilidad(sq, k, inv, lm), 4), "acuerdo": round(S.acuerdo(sq, res, inv), 3),
                                 "sc": round(res[0][0] / int((sq >= 0).sum()), 5),
                                 "largas": round(S.largas_por_1000(S.texto(sq[:20000], k, inv), lang), 2)}   # E114
                    if kind == "real":
                        rec["texto"] = S.texto(sq[:400], k, inv, sep="")[:400]
                        rec["clave"] = {f"{c}:{x}": inv["units"][kk] for (c, x), kk in zip(vocab, k)}
                rec["delta"] = round(rec["real"]["leg"] - max(rec["wshuf"]["leg"], rec["markov"]["leg"]), 4)
                rec["delta_acuerdo"] = round(rec["real"]["acuerdo"] - max(rec["wshuf"]["acuerdo"], rec["markov"]["acuerdo"]), 3)
                rec["segundos"] = round(time.time() - t)
                with OUT.open("a") as fh:
                    fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
                print(f"{cid:22s} n={rec['n']} sym={rec['nsym']} leg {rec['real']['leg']:.3f} (w {rec['wshuf']['leg']:.3f} "
                      f"m {rec['markov']['leg']:.3f}) acuerdo {rec['real']['acuerdo']:.2f}/{rec['wshuf']['acuerdo']:.2f}/"
                      f"{rec['markov']['acuerdo']:.2f} largas {rec['real']['largas']:.1f}/{rec['wshuf']['largas']:.1f}/{rec['markov']['largas']:.1f} "
                      f"{rec['segundos']}s {rec['texto'][:70]}", flush=True)
                guard.after_launch(time.time() - t, lambda: False)
