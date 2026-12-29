"""E117 · CIFRA AGRUPADA sobre el Voynich (ver voynich/agrupada.py): glifo -> GRUPO de letras (o nulo), clave única para la sección,
y lectura con Viterbi en la lengua original. Reanudable: results/agrupada{sufijo}.jsonl (VMS_SIN_MAYUS=1 -> _sm).
Para cada configuración: real + wshuf + markov (mismo motor, misma lectura). Criterios (los del control positivo):
  - ac2 (acuerdo entre los dos mejores arranques) alto Y puntuación claramente por encima de sus controles;
  - DECISIVO: palabras largas por 1000 letras en la lectura (E114) muy por encima de las de sus controles (el optimizador no las ve).
Uso: nice -n 5 .venv/bin/python -W ignore scripts/agrupada.py --controles
     nice -n 5 .venv/bin/python -W ignore scripts/agrupada.py --voynich [--langs la,it] [--fams f] [--ks 14,12] [--directions fwd,rev]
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
from voynich import agrupada as g, nulos, pareja as p, silaba  # noqa: E402
from voynich.gpu.safety import CpuGuard  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--controles", action="store_true")
ap.add_argument("--voynich", action="store_true")
ap.add_argument("--langs", default=",".join(yaml.safe_load((ROOT / "config/languages.yaml").read_text())))
ap.add_argument("--fams", default="f,d")
ap.add_argument("--ks", default="14,12,10")
ap.add_argument("--schemes", default="glyph^,verbose")
ap.add_argument("--sections", default="B,A")
ap.add_argument("--directions", default="fwd,rev,wordrev")
ap.add_argument("--threads", type=int, default=6)
ap.add_argument("--iters", type=int, default=50_000)
ap.add_argument("--max-n", type=int, default=60_000)
ap.add_argument("--control-langs", default="la,it,gmh,cs_old")
ap.add_argument("--cv-control", action="store_true", help="E120: control positivo con validación cruzada (lee el 20 %% apartado)")
ap.add_argument("--tokerr", default="0", help="E119: fracciones de troceo equivocado en el control, p.ej. 0.1,0.2")
ap.add_argument("--sin-cv", action="store_true", help="sin validación cruzada (por defecto: clave con el 80 %%, se lee el 20 %% apartado)")
ap.add_argument("--tag", default="", help="E119: '_apilada' -> results/agrupada_apilada_control.jsonl y agrupada_apilada*.jsonl")
a = ap.parse_args()
cfg = yaml.safe_load((ROOT / "config/search.yaml").read_text())
guard = CpuGuard(cfg.get("cpu_safety"), aux=True)
LANGS, FAMS, KS = a.langs.split(","), a.fams.split(","), [int(k) for k in a.ks.split(",")]


def bloques(wsx, B=50):
    """Validación cruzada: bloques de B palabras seguidas (~5 líneas); 1 de cada 5 se aparta para LEER con la clave aprendida en los
    otros 4. Corte (-1) entre bloques para no inventar vecindades."""
    tr, te = [], []
    for b in range(0, len(wsx), B):
        dst = te if (b // B) % 5 == 4 else tr
        dst.extend(wsx[b:b + B]); dst.append(np.array([-1], np.int32))
    return np.concatenate(tr).astype(np.int32), np.concatenate(te).astype(np.int32)


def trocea(flat, lens):
    """Corta una secuencia plana en 'palabras' con los largos dados (control markov con la misma estructura de bloques)."""
    out, i = [], 0
    for L in lens:
        out.append(np.asarray(flat[i:i + L], np.int32)); i += L
    return out


def para():
    if (ROOT / "state" / "EMERGENCIA").exists():
        sys.exit("state/EMERGENCIA: parada")


if a.controles:
    OUT = ROOT / "results" / f"agrupada{a.tag}_control.jsonl"
    done = {json.loads(x)["id"] for x in OUT.read_text().splitlines()} if OUT.exists() else set()
    CASOS = [(lang, fam, K, seed, te) for lang in a.control_langs.split(",") for te in map(float, a.tokerr.split(","))
             for fam in FAMS for K in KS for seed in (1, 2)]
    for lang, fam, K, seed, te in CASOS:
        cid = f"{lang}/{fam}{K}/s{seed}" + (f"/te{te}" if te else "") + ("/cv" if a.cv_control else "")
        if cid in done:
            continue
        para(); t = time.time()
        r = g.control(lang, fam, K, seed=seed, threads=a.threads, iters=a.iters, tokerr=te, cv=a.cv_control)
        r["id"], r["s"] = cid, round(time.time() - t)
        with OUT.open("a") as fh:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
        print(f"{cid:16s} grupo {r['acierto_grupo']:.3f} letra {r['acierto_letra']:.3f} (techo {r['techo_lectura']:.3f}) "
              f"largas {r['largas']} (techo {r['largas_techo']}, original {r['largas_original']}) {r['s']}s  {r['leido'][:60]}", flush=True)
        guard.after_launch(time.time() - t, lambda: False)

if a.voynich:
    OUT = ROOT / "results" / f"agrupada{a.tag}{p.sufijo_fusion()}.jsonl"
    done = {json.loads(x)["id"] for x in OUT.read_text().splitlines()} if OUT.exists() else set()
    g.construye(LANGS, ks=KS, familias=FAMS)
    for d in a.directions.split(","):
        for sch in a.schemes.split(","):
            for sec in a.sections.split(","):
                seq, voc, ws = nulos.build(p.voynich_lines(sec), sch, d)
                cut = int(np.searchsorted(np.cumsum([len(w) for w in ws]), a.max_n)); ws = ws[:cut]; seq = np.concatenate(ws)
                for K in KS:
                    for fam in FAMS:
                        for lang in LANGS:
                            lid = g.nombre(lang, fam, K)
                            cid = f"{sch}/{sec}/{d}/{lid}"
                            if cid in done:
                                continue
                            para()
                            lm, grs, t = p.lang_model(lid), g.grupos(lid)["grupos"], time.time()
                            rec = {"id": cid, "n": len(seq), "nsym": len(voc), "grupos": grs, "cv": not a.sin_cv}
                            for kind in ("real", "wshuf", "markov"):
                                if kind == "real":
                                    wsk = ws
                                elif kind == "wshuf":
                                    wsk = [ws[i] for i in np.random.default_rng(1).permutation(len(ws))]
                                else:
                                    wsk = trocea(p.control_seq(seq, ws, "markov", 1), [len(w) for w in ws])
                                if a.sin_cv:
                                    s, st = np.concatenate(wsk), None
                                else:
                                    s, st = bloques(wsk)
                                res = nulos.solve(s, len(voc), lm, threads=a.threads, iters=a.iters)
                                x = s[s >= 0]; k0, k1 = res[0][1], res[1][1]
                                gq = k0[s[s >= 0]]; gq = gq[gq < nulos.NUL].astype(int)
                                leido = g.lee(gq, lang, grs).replace("·", "")
                                rec[kind] = {"sc": round(res[0][0], 4), "sc2": round(res[1][0], 4),
                                             "ac2": round(float((k0[x] == k1[x]).mean()), 3), "nulo": round(float((k0[x] == nulos.NUL).mean()), 3),
                                             "largas": round(silaba.largas_por_1000(leido, lang), 2)}
                                if st is not None:          # lectura del 20 % APARTADO con la misma clave
                                    gt = k0[st[st >= 0]]; gt = gt[gt < nulos.NUL].astype(int)
                                    lt = g.lee(gt, lang, grs).replace("·", "")
                                    rec[kind]["largas_test"] = round(silaba.largas_por_1000(lt, lang), 2)
                                    if kind == "real":
                                        rec["texto_test"] = lt[:200]
                                if kind == "real":
                                    rec["texto"] = leido[:200]
                                    rec["clave"] = {v: (grs[k] if k < len(grs) else "-") for v, k in zip(voc, k0)}
                            r, w, m = rec["real"], rec["wshuf"], rec["markov"]
                            rec["delta"] = round(r["sc"] - max(w["sc"], m["sc"]), 4)
                            rec["delta_largas"] = round(r["largas"] - max(w["largas"], m["largas"]), 2)
                            if "largas_test" in r:
                                rec["delta_largas_test"] = round(r["largas_test"] - max(w["largas_test"], m["largas_test"]), 2)
                            rec["s"] = round(time.time() - t)
                            with OUT.open("a") as fh:
                                fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
                            print(f"{cid:28s} ac2 {r['ac2']:.2f} (w {w['ac2']:.2f} m {m['ac2']:.2f}) sc {r['sc']:.3f} Δ {rec['delta']:+.3f} "
                                  f"largas {r['largas']} (w {w['largas']} m {m['largas']}) apartado {r.get('largas_test')} "
                                  f"(w {w.get('largas_test')} m {m.get('largas_test')}) {rec['s']}s {rec['texto'][:50]}", flush=True)
                            guard.after_launch(time.time() - t, lambda: False)
