import json, os, sys, numpy as np
sys.path.insert(0, "/home/pianista/mios/voynich")
exec(open("/home/pianista/mios/voynich/scripts/analisis/macaronico/tramos.py").read().split("print(\"CONTROLES")[0])
W2 = 60
def mejor(ids, a, b):
    global W
    W = W2
    la, lv = leg_win(ids, p.lang_model(a)), leg_win(ids, p.lang_model(b))
    W = 30
    m = np.maximum(la, lv)
    return float(np.mean(m)), float(np.mean(m >= 0.8))
print("CONTROLES (ventanas de 60 letras): media del mejor de los dos modelos / % ventanas >= 0,8")
for v in ["fr", "oc", "gmh", "it"]:
    a = mejor(corpus_ids('mx_' + v), 'la', v); b = mejor(corpus_ids(v), 'la', v)
    print(f"  mixto mx_{v}: {a[0]:.2f} / {a[1]:.0%}    puro {v}: {b[0]:.2f} / {b[1]:.0%}")
res = json.load(open("/home/pianista/mios/voynich/state/macaronico_tramos.json"))
top = sorted(res, reverse=True)[:12]
cache = {}
print("VOYNICH, las 12 con más autocorrelación:")
for ac, fich, cid, v, n in top:
    env = {"pareja": {}, "pareja_lim": {"VMS_LIMPIO": "1"}, "pareja_fus": {"VMS_FUSION": "k=t,ch=sh,l=r,a=o,e+"}}[fich]
    for k in ("VMS_LIMPIO", "VMS_FUSION"): os.environ.pop(k, None)
    os.environ.update(env)
    r = next(json.loads(l) for l in open(f"/home/pianista/mios/voynich/results/{fich}.jsonl") if json.loads(l)["id"] == cid)
    split, sec, d, lang = cid.split("/")
    seq, cls, vocab, ws = p.build(p.voynich_lines(sec), split, d)
    key = np.array([L.A2I[r["clave"][f"{c}:{x}"]] for c, x in vocab])
    ids = key[seq[seq >= 0]].astype(np.int64)[:60000]
    m = mejor(ids, "la", v)
    print(f"  {ac:.2f} {fich} {cid} + {v}: mejor {m[0]:.2f} / {m[1]:.0%}   texto {''.join(L.ALPHABET[i] for i in ids[:60])}")
