import json, os, sys, numpy as np
sys.path.insert(0, "/home/pianista/mios/voynich")
exec(open("/home/pianista/mios/voynich/scripts/analisis/macaronico/ganancia.py").read().split("print(\"ganancia")[0])
casos = [("pareja_lim", "esq:apr_todo/B/wordrev/la_rit"), ("pareja", "esq:apr_todo/B/rev/la_rit"), ("pareja_lim", "esq:apr_todo/A/wordrev/la_rit")]
for fich, cid in casos:
    for k in ("VMS_LIMPIO", "VMS_FUSION"): os.environ.pop(k, None)
    if fich == "pareja_lim": os.environ["VMS_LIMPIO"] = "1"
    r = next(json.loads(l) for l in open(f"/home/pianista/mios/voynich/results/{fich}.jsonl") if json.loads(l)["id"] == cid)
    split, sec, d, lang = cid.split("/")
    seq, cls, vocab, ws = p.build(p.voynich_lines(sec), split, d)
    key = np.array([L.A2I[r["clave"][f"{c}:{x}"]] for c, x in vocab]); ids = key[seq[seq >= 0]].astype(np.int64)[:60000]
    print(fich, cid, " | ".join(f"+{b}: {gan(ids, 'la_rit', b)[2]:+.3f}" for b in ["la", "oc", "fr", "it", "gmh"]))
print("control: latín general puro con la_rit + la:", f"{gan(corpus_ids('la'), 'la_rit', 'la')[2]:+.3f}", " | latín ritual puro + oc:", f"{gan(corpus_ids('la_rit'), 'la_rit', 'oc')[2]:+.3f}")
