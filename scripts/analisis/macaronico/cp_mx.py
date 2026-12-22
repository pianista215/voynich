import sys, json, time
sys.path.insert(0, "/home/pianista/mios/voynich")
from voynich import pareja as P
out = open("/home/pianista/mios/voynich/state/macaronico_cp.jsonl", "a")
for v in ["it", "gmh", "osp_xv"]:
    for seed in (1, 2, 3):
        for mod in (f"mx_{v}", v, "la"):
            t = time.time()
            r = P.control(lang=f"mx_{v}", solve_lang=mod, nword=24000, seed=seed, threads=6)
            rec = {"texto": f"mx_{v}", "modelo": mod, "semilla": seed, "acierto": max(r["acc"]), "acierto_mejor": r["acc"][0],
                   "acuerdo": r["agree"], "leg": r["leg"], "seg": round(time.time() - t), "descifrado": r["text"][:80], "verdad": r["truth"][:80]}
            out.write(json.dumps(rec, ensure_ascii=False) + "\n"); out.flush()
            print(rec["texto"], mod, seed, round(rec["acierto_mejor"], 3), round(rec["acuerdo"], 2), rec["seg"], "s", flush=True)
