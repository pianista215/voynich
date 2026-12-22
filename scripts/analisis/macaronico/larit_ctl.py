import json, os, sys, numpy as np
sys.path.insert(0, "/home/pianista/mios/voynich")
exec(open("/home/pianista/mios/voynich/scripts/analisis/macaronico/ganancia.py").read().split("print(\"ganancia")[0])
for k in ("VMS_LIMPIO", "VMS_FUSION"): os.environ.pop(k, None)
seq, cls, vocab, ws = p.build(p.voynich_lines("B"), "esq:apr_todo", "rev")
for kind in ("real", "wshuf", "markov"):
    for sem in (0, 1):
        s = seq if kind == "real" else p.control_seq(seq, ws, kind, 1 + sem)
        res = p.solve(s, cls, p.lang_model("la_rit"), threads=6, iters=200_000, seed=sem)
        ids = res[0][1][s[s >= 0]].astype(np.int64)[:60000]
        g = {b: gan(ids, "la_rit", b) for b in ("oc", "fr", "la", "it")}
        print(f"esq:apr_todo/B/rev/la_rit {kind:6s} sem {sem}: solo {g['oc'][0]:.2f} | " + " ".join(f"+{b} {v[2]:+.3f} (mejor {v[1]:.2f})" for b, v in g.items())
              + f" | {''.join(L.ALPHABET[i] for i in ids[:50])}", flush=True)
