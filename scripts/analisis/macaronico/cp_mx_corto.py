import sys, json
sys.path.insert(0, "/home/pianista/mios/voynich")
from voynich import pareja as P
out = open("/home/pianista/mios/voynich/state/macaronico_cp.jsonl", "a")
for v, n in (("gmh", 2500), ("gmh", 6000), ("it", 2500)):
    for seed in (1, 2, 3):
        for mod in (f"mx_{v}", v, "la"):
            # homofónico letra a letra (como los troceos esq:), 30 signos, largo de 1-2 páginas
            r = P.control(lang=f"mx_{v}", solve_lang=mod, nword=n, seed=seed, npre=0, nsuf=0, nuni=30, noise=0.0, iters=200_000, threads=6)
            rec = {"texto": f"mx_{v}", "tipo": "homofonico_corto", "letras": n, "modelo": mod, "semilla": seed, "acierto_mejor": r["acc"][0],
                   "acuerdo": r["agree"], "leg": r["leg"], "descifrado": r["text"][:60]}
            out.write(json.dumps(rec, ensure_ascii=False) + "\n"); out.flush()
            print(rec["texto"], n, mod, seed, round(rec["acierto_mejor"], 3), round(rec["acuerdo"], 2), rec["descifrado"][:40], flush=True)
