"""Bucle común de los ataques de clave única (E65-E66): real + 2 controles, reanudable en un .jsonl, con guardián térmico."""
import json
import sys
import time

import numpy as np
import yaml

from . import langmodel, pareja as p
from .gpu.safety import CpuGuard


_SR: dict = {}


def modelo_sin_rachas(lang):
    """Modelo de la lengua sin premio a 4 letras iguales seguidas: los números romanos del corpus ("iiii", "cccc") hacían
    que el solver se atascara repitiendo una letra (E67, 2026-12-20)."""
    if lang not in _SR:
        lm = dict(p.lang_model(lang)); c = lm["cond"].copy()
        for a in range(24):
            c[((a * 24 + a) * 24 + a) * 24 + a] = -5.0
        lm["cond"] = np.ascontiguousarray(c, np.float32); _SR[lang] = lm
    return _SR[lang]


def ataca(out, configs, threads=8, restarts=8, iters=1_500_000, modelo=p.lang_model):
    """configs: iterador de (id, seq, ws, cls, vocab, lang). ws = trozos (arrays) que baraja el control wshuf."""
    f = p.ROOT / "results" / out
    done = {json.loads(x)["id"] for x in f.read_text().splitlines()} if f.exists() else set()
    guard = CpuGuard(yaml.safe_load((p.ROOT / "config/search.yaml").read_text()).get("cpu_safety"), aux=True)
    for cid, seq, ws, cls, voc, lang in configs:
        if cid in done:
            continue
        if (p.ROOT / "state" / "EMERGENCIA").exists():
            sys.exit("state/EMERGENCIA: parada")
        lm, t = modelo(lang), time.time(); n = int((seq >= 0).sum()); rec = {"id": cid, "n": n, "nsym": len(voc)}
        for kind in ("real", "wshuf", "markov"):
            s = seq if kind == "real" else p.control_seq(seq, ws, kind, 1)
            r = p.solve(s, cls, lm, threads=threads, restarts=restarts, iters=iters); x = s[s >= 0]
            rec[kind] = {"sc": round(r[0][0] / n, 4), "leg": round(p.leg(s, r[0][1], lm), 3),
                         "ac2": round(float((r[0][1][x] == r[1][1][x]).mean()), 3), "ac4": round(p.agreement(s, r), 3)}
            if kind == "real":
                rec["texto"] = p.text(s, r[0][1])[:200]
                rec["clave"] = {str(v): langmodel.ALPHABET[k] for v, k in list(zip(voc, r[0][1]))[:200]}
        rec["delta"] = round(rec["real"]["leg"] - max(rec["wshuf"]["leg"], rec["markov"]["leg"]), 3)
        with f.open("a") as fh:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
        a, b, c = rec["real"], rec["wshuf"], rec["markov"]
        print(f"{cid:34s} n={n} sym={len(voc)} ac2 {a['ac2']:.2f} (w {b['ac2']:.2f} m {c['ac2']:.2f}) leg {a['leg']:.2f} (w {b['leg']:.2f} m {c['leg']:.2f}) "
              f"sc {a['sc']:.3f} (w {b['sc']:.3f} m {c['sc']:.3f}) {time.time()-t:.0f}s {rec['texto'][:40]}", flush=True)
        guard.after_launch(time.time() - t, lambda: False)


def control_positivo(cid, seq, voc, lang, threads=8, iters=None, seed=1):
    """Cifra texto real de `lang` (20 % final del corpus) con tantos símbolos y del mismo largo y reparto que `seq`
    (homófonos repartidos según la frecuencia de las letras) y mide cuántos recupera el solver. Devuelve el acierto."""
    rng = np.random.default_rng(seed)
    lm = p.lang_model(lang); n = len(seq); fr = np.bincount(seq[seq >= 0], minlength=len(voc)).astype(float)
    w = (p.ROOT / "data/lang" / lang / "corpus.txt").read_text().split()
    x = langmodel.to_ids("".join(w[int(len(w) * .8):])).astype(int)[:n]
    f = np.bincount(x, minlength=24).astype(float); need = f / f.sum() * fr.sum(); let = np.zeros(len(voc), int)
    for i in np.argsort(-fr):
        let[i] = np.argmax(need * (rng.random(24) < .6)); need[let[i]] -= fr[i]
    pool = {l: (np.flatnonzero(let == l), fr[let == l]) for l in range(24)}
    s = np.array([rng.choice(pool[l][0], p=pool[l][1] / pool[l][1].sum()) if len(pool[l][0]) else -1 for l in x], np.int32)
    s[rng.random(len(s)) < (seq < 0).mean()] = -1
    r = p.solve(s, np.zeros(len(voc), np.int32), lm, threads=threads,
                iters=iters or (1_500_000 if len(voc) > 400 else 600_000)); y = s[s >= 0]
    ac = [round(float((k[y] == let[y]).mean()), 2) for _, k in r][:6]
    print(f"CONTROL {cid} n={len(s)} sym={len(voc)} acierto {ac}", flush=True)
    return ac
