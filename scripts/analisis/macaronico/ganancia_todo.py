import json, os, sys, numpy as np
sys.path.insert(0, "/home/pianista/mios/voynich")
exec(open("/home/pianista/mios/voynich/scripts/analisis/macaronico/ganancia.py").read().split("print(\"ganancia")[0])
out = []
for fich, env in {"pareja": {}, "pareja_lim": {"VMS_LIMPIO": "1"}, "pareja_fus": {"VMS_FUSION": "k=t,ch=sh,l=r,a=o,e+"}}.items():
    for k in ("VMS_LIMPIO", "VMS_FUSION"): os.environ.pop(k, None)
    os.environ.update(env); cache = {}
    for ln in open(f"/home/pianista/mios/voynich/results/{fich}.jsonl"):
        r = json.loads(ln); split, sec, d, lang = r["id"].split("/")
        pares = [(lang, v) for v in M.VULGARES] if lang in ("la", "la_rit") else [(lang, "la")] if lang in M.VULGARES else []
        if not pares or "clave" not in r: continue
        ck = (split, sec, d)
        if ck not in cache: cache[ck] = p.build(p.voynich_lines(sec), split, d)
        seq, cls, vocab, ws = cache[ck]
        try: key = np.array([L.A2I[r["clave"][f"{c}:{x}"]] for c, x in vocab])
        except KeyError: continue
        ids = key[seq[seq >= 0]].astype(np.int64)[:60000]
        for a, b in pares:
            g = gan(ids, a, b); out.append({"fichero": fich, "id": r["id"], "segunda": b, "solo": round(g[0], 3), "mejor": round(g[1], 3), "ganancia": round(g[2], 3)})
json.dump(out, open("/home/pianista/mios/voynich/results/macaronico_ganancia.json", "w"), ensure_ascii=False)
g = np.array([x["ganancia"] for x in out])
print(f"{len(out)} comparaciones: ganancia mediana {np.median(g):+.3f}, p95 {np.percentile(g, 95):+.3f}, p99 {np.percentile(g, 99):+.3f}, máx {g.max():+.3f}")
for x in sorted(out, key=lambda x: -x["ganancia"])[:10]: print("  ", x)
