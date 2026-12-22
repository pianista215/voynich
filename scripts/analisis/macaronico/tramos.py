import json, os, sys, numpy as np
sys.path.insert(0, "/home/pianista/mios/voynich")
from voynich import pareja as p, langmodel as L, macaronico as M
W = 30
def leg_win(ids, lm):
    q = lm["quad"]; NL = L.NL
    v = q[((ids[:-3] * NL + ids[1:-2]) * NL + ids[2:-1]) * NL + ids[3:]]
    n = len(v) // W
    return np.array([L.legibility(v[i*W:(i+1)*W].mean(), lm) for i in range(n)])
def stat(ids, a, b):
    d = leg_win(ids, p.lang_model(a)) - leg_win(ids, p.lang_model(b))
    d = d - d.mean()
    ac = float((d[:-1] * d[1:]).sum() / (d * d).sum())
    return ac, len(d)
def corpus_ids(lid, n=60000):
    w = (M.ROOT / "data/lang" / lid / "corpus.txt").read_text().split()
    return L.to_ids("".join(w[int(len(w) * 0.9):]))[:n].astype(np.int64)
print("CONTROLES (texto verdadero, ventanas de 30 letras): autocorrelación de (leg la - leg vulgar)")
for v in ["fr", "oc", "gmh", "it"]:
    print(f"  mixto mx_{v}: {stat(corpus_ids('mx_'+v), 'la', v)[0]:.2f}   puro la: {stat(corpus_ids('la'), 'la', v)[0]:.2f}   puro {v}: {stat(corpus_ids(v), 'la', v)[0]:.2f}")
# Voynich: las claves que más suben
os.environ.pop("VMS_LIMPIO", None); os.environ.pop("VMS_FUSION", None)
res = []; cache = {}
for fich, env in {"pareja": {}, "pareja_lim": {"VMS_LIMPIO": "1"}, "pareja_fus": {"VMS_FUSION": "k=t,ch=sh,l=r,a=o,e+"}}.items():
    for k in ("VMS_LIMPIO", "VMS_FUSION"): os.environ.pop(k, None)
    os.environ.update(env); cache = {}
    for ln in open(f"/home/pianista/mios/voynich/results/{fich}.jsonl"):
        r = json.loads(ln); split, sec, d, lang = r["id"].split("/")
        if lang not in ("la", "la_rit") or "clave" not in r: continue
        ck = (split, sec, d)
        if ck not in cache: cache[ck] = p.build(p.voynich_lines(sec), split, d)
        seq, cls, vocab, ws = cache[ck]
        try: key = np.array([L.A2I[r["clave"][f"{c}:{x}"]] for c, x in vocab])
        except KeyError: continue
        ids = key[seq[seq >= 0]].astype(np.int64)[:60000]
        for v in ["fr", "oc", "dum", "it", "gmh"]:
            ac, n = stat(ids, "la", v); res.append((ac, fich, r["id"], v, n))
ac = np.array([x[0] for x in res])
print(f"VOYNICH: {len(res)} (claves la/la_rit × 5 vulgares): autocorrelación mediana {np.median(ac):.2f}, p95 {np.percentile(ac,95):.2f}, máx {ac.max():.2f}")
for x in sorted(res, reverse=True)[:8]: print("  ", round(x[0], 2), x[1:])
json.dump(res, open("/home/pianista/mios/voynich/state/macaronico_tramos.json", "w"))
