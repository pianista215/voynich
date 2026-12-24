"""E84 · Fijar `daiin` como palabra de enlace (et, e, y, de, in, und...) y resolver el resto (idea del usuario, 2026-12-20).
Homofónico de clave única por sección. `daiin` = 2 grupos en `verbose` (d+aiin) -> palabras de 2 letras; 3 en `glyph_i` (d+a+iin) -> de 3 letras;
entera como un solo símbolo (`verbose` + daiin) -> de 1 letra. CONTROL: fijar a la MISMA palabra otras palabras del Voynich con el mismo número de
grupos e igual o parecida frecuencia. Cuenta el puesto de `daiin` por puntuación y cuánto pierde frente al solver libre. No usa párrafos ni orden de
páginas. --cp: control positivo (lengua cifrada; la fijada es la palabra verdadera). -> results/bisagra.jsonl (reanudable)"""
import argparse
import json
import sys
import time
from collections import Counter
from pathlib import Path
import numpy as np
import yaml
ROOT = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ROOT))
from voynich import epoca, frase, langmodel, pareja as p, unica  # noqa: E402
from voynich.gpu.safety import CpuGuard  # noqa: E402
from voynich.tokenize import tokenize  # noqa: E402
ap = argparse.ArgumentParser(); ap.add_argument("--cp", action="store_true"); ap.add_argument("--threads", type=int, default=6); ap.add_argument("--iters", type=int, default=60_000)
ap.add_argument("--otras", type=int, default=20); a = ap.parse_args()
ENL = dict(la="et de in ad ut non", it="e di la in che non", fr="et de le la en que", osp_med="e de la en que non", osp_xv="y de la en que por", ca="e de la en que per", gp="e de en que non", gl_pt_xv="e de em que nom",
           enm="of to in and the", gmh="er in ze und der daz", la_rit="et de in ad non", oc="e de la en que per", dum="en in of dat die ende")

def prepara(W, sch, n):
    """W: palabras (listas de grupos o None). -> seq, nsym, {palabra: símbolos}."""
    C = Counter(t for w in W if w for t in w); v = [t for t, c in C.most_common() if c >= 15]; ix = {t: i for i, t in enumerate(v)}
    seq = np.array([ix.get(t, -1) for w in W for t in (w or [None])], np.int32); K = Counter(tuple(w) for w in W if w and len(w) == n and all(t in ix for t in w))
    return seq, len(v), [(w, c, [ix[t] for t in w]) for w, c in K.most_common()]

def prueba(seq, nsym, cand, foco, txt, lang):
    """Puntuación fijando cada candidata a la palabra txt. Mismo patrón de letras: una letra por símbolo."""
    lm = unica.modelo_sin_rachas(lang); L = langmodel.to_ids(txt); N = int((seq >= 0).sum())
    def crece(fija):
        sc, k = epoca.solve(seq, nsym, lm, "libre", iters=a.iters, restarts=6, threads=a.threads, fija=fija, pswap=.35)[0]
        return (sc + N * np.log10(N)) / N, k                  # misma escala que frase.crece
    libre = crece(None)[0]; val = lambda s: len(dict(zip(s, L))) == len(set(zip(s, L)))  # noqa: E731
    cf = next((c for w, c, s in cand if w == foco), None); ok = [x for x in cand if x[0] != foco and val(x[2])]
    otras = sorted(ok, key=lambda x: abs(np.log(x[1] / cf)))[:a.otras]; R = {}
    for w, c, s in [x for x in cand if x[0] == foco] + otras:
        sc, key = crece(dict(zip(s, map(int, L)))); R["+".join(w)] = (round(float(sc - libre), 4), int(c))
        if w == foco: texto, leg = p.text(seq, key)[:160], p.leg(seq, key, lm)
    g = R["+".join(foco)][0]; return {"libre": round(float(libre), 4), "gan": g, "puesto": 1 + sum(v[0] > g for k, v in R.items() if k != "+".join(foco)), "de": len(R), "mejor_otra": max(v[0] for k, v in R.items() if k != "+".join(foco)), "leg": round(float(leg), 3), "texto": texto, "todas": R}

if a.cp:
    for lang, txt, n in (("la", "et", 12000), ("la", "in", 12000), ("it", "che", 12000), ("osp_xv", "de", 12000), ("fr", "et", 12000), ("gmh", "und", 12000), ("it", "e", 12000)):
        rng = np.random.default_rng(len(txt) + n); ws = (ROOT / "data/lang" / lang / "corpus.txt").read_text().split(); ws = ws[int(len(ws) * .9):][:n]
        x = langmodel.to_ids("".join(ws)).astype(int); s, ver = frase.cifra(x, 34, rng); W, k = [], 0
        for w in ws: W.append([f"s{q}" for q in s[k:k + len(w)]]); k += len(w)
        for i in np.flatnonzero(rng.random(len(W)) < .03): W[i] = None
        foco = Counter(tuple(q) for q, w in zip(W, ws) if q and w == txt).most_common(1)[0][0]
        if len(txt) == 1: W = [["ENT"] if q and tuple(q) == foco else q for q in W]; foco = ("ENT",)
        t = time.time(); seq, ns, cand = prepara(W, None, len(txt)); r = prueba(seq, ns, cand, foco, txt, lang)
        print(f"CONTROL {lang} {txt}: puesto {r['puesto']} de {r['de']}, pérdida {r['gan']}, mejor otra {r['mejor_otra']}, leg {r['leg']} {time.time()-t:.0f}s {r['texto'][:60]}", flush=True)
    sys.exit()
OUT = ROOT / f"results/bisagra{p.sufijo_fusion()}.jsonl"  # VMS_SIN_MAYUS=1 -> bisagra_sm.jsonl
done = {json.loads(x)["id"] for x in OUT.read_text().splitlines()} if OUT.exists() else set()
guard = CpuGuard(yaml.safe_load((ROOT / "config/search.yaml").read_text()).get("cpu_safety"), aux=True); SCH = {1: "verbose", 2: "verbose", 3: "glyph_i"}
for sec in "AB":
    flat = [w for ln in p.voynich_lines(sec) for w in ln]
    for lang in ENL:
        for txt in ENL[lang].split():
            n = len(txt); cid = f"{sec}/{lang}/{txt}"
            if cid in done or n not in SCH: continue
            if (ROOT / "state/EMERGENCIA").exists(): sys.exit("EMERGENCIA")
            t = time.time(); W = [None if w is None else ["daiin"] if n == 1 and w == "daiin" else tokenize(w, SCH[n]) for w in flat]
            foco = ("daiin",) if n == 1 else tuple(tokenize("daiin", SCH[n])); seq, ns, cand = prepara(W, SCH[n], n); r = {"id": cid, **prueba(seq, ns, cand, foco, txt, lang)}
            with OUT.open("a") as fh: fh.write(json.dumps(r, ensure_ascii=False, default=float) + "\n")
            print(f"{cid:18s} puesto {r['puesto']}/{r['de']} pérdida {r['gan']} mejor otra {r['mejor_otra']} leg {r['leg']} {time.time()-t:.0f}s {r['texto'][:50]}", flush=True); guard.after_launch(time.time() - t, lambda: False)
