import json, os, sys, numpy as np
sys.path.insert(0, "/home/pianista/mios/voynich")
exec(open("/home/pianista/mios/voynich/scripts/analisis/macaronico/tramos2.py").read().split("print(\"CONTROLES")[0])
for k in ("VMS_LIMPIO", "VMS_FUSION"): os.environ.pop(k, None)
casos = [("esq:glyph", "B", "wordrev", "la", "it", {}), ("esq:glyph_i", "B", "wordrev", "la_rit", "dum", {"VMS_LIMPIO": "1"})]
for split, sec, d, lang, v, env in casos:
    for k in ("VMS_LIMPIO", "VMS_FUSION"): os.environ.pop(k, None)
    os.environ.update(env)
    seq, cls, vocab, ws = p.build(p.voynich_lines(sec), split, d)
    for kind in ("real", "wshuf", "markov"):
        for semilla in (0,):
            if kind == "real" and split == "esq:glyph": continue
            s = seq if kind == "real" else p.control_seq(seq, ws, kind, 1 + semilla)
            res = p.solve(s, cls, p.lang_model(lang), threads=6, iters=200_000, seed=semilla)
            ids = res[0][1][s[s >= 0]].astype(np.int64)[:60000]
            ac = stat(ids, lang, v)[0]; m = mejor(ids, lang, v)
            print(f"{split}/{sec}/{d}/{lang}{' lim' if env else ''} + {v} | {kind:6s} sem {semilla}: leg {p.leg(s, res[0][1], p.lang_model(lang)):.2f} "
                  f"mixta {p.leg(s, res[0][1], p.lang_model('mx_' + v)):.2f} | tramos {ac:.2f} | mejor {m[0]:.2f} / {m[1]:.0%}", flush=True)
