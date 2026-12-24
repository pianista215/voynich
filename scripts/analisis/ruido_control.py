"""Control positivo CON ERRORES DE TRANSCRIPCIÓN (decisión 17, usuario 2026-12-24).

¿Recupera el motor la clave si la transcripción tiene glifos mal leídos? Texto conocido (10 % final del corpus, no
visto), cifrado homofónico como en `selftest.positive_control`, y DESPUÉS se estropea el cifrado:
  sust     un % de glifos cambiados por otro cualquiera
  parejas  5 parejas de glifos "parecidos" (al azar); un % de las apariciones de cada uno se lee como su pareja
           (lo realista: a/o, e/c, r/s, k/t…)
  indel    un % de glifos borrados o duplicados (el número de `i` en aiin/aiiin, trazos perdidos)
Medidas:
  clave    % del texto LIMPIO que la clave encontrada descifra bien (¿se recupera la clave aunque haya errores?)
  leg      legibilidad del descifrado del texto CON errores y la de su control markov1 (mismo motor) → ¿pasaría el
           umbral de hallazgo (leg ≥ control + 0,15)?
  palabras word_z exacto del descifrado, y palabras de ≥ 5 letras a UNA letra de una del diccionario (tolerante)
Corre en CPU (VOYNICH_BACKEND=cpu) para no tocar la GPU de la cola.
Uso: VOYNICH_BACKEND=cpu OMP_NUM_THREADS=8 .venv/bin/python scripts/analisis/ruido_control.py [--rapido]
→ results/ruido_control.md (+ .jsonl reanudable)
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from voynich import langmodel, scoring  # noqa: E402
from voynich.ciphers import substitution  # noqa: E402
from voynich.gpu.engine import Batch, JobSpec  # noqa: E402
from voynich.search import markov_surrogate  # noqa: E402

OUT = ROOT / "results" / "ruido_control.jsonl"
MD = ROOT / "results" / "ruido_control.md"
CFG = yaml.safe_load((ROOT / "config" / "search.yaml").read_text())


def estropea(ct: np.ndarray, ntok: int, kind: str, p: float, rng) -> np.ndarray:
    if p <= 0:
        return ct.copy()
    ct = ct.copy()
    if kind == "sust":
        m = rng.random(len(ct)) < p
        ct[m] = (ct[m] + rng.integers(1, ntok, m.sum())) % ntok          # siempre OTRO glifo
        return ct
    if kind == "parejas":
        # 5 parejas entre los 16 glifos más frecuentes (los errores reales afectan a glifos comunes)
        top = np.argsort(-np.bincount(ct, minlength=ntok))[:16]
        sel = rng.permutation(top)[:10]
        par = {}
        for a, b in zip(sel[0::2], sel[1::2]):
            par[int(a)], par[int(b)] = int(b), int(a)
        afect = np.array([int(c) in par for c in ct])
        # p = fracción del TEXTO cambiada (comparable con sust): se reparte entre las apariciones de las parejas
        q = min(1.0, p * len(ct) / max(1, afect.sum()))
        m = afect & (rng.random(len(ct)) < q)
        ct[m] = [par[int(c)] for c in ct[m]]
        return ct
    if kind == "indel":
        out = []
        for c in ct:
            r = rng.random()
            if r < p / 2:
                continue                       # glifo perdido
            out.append(c)
            if r > 1 - p / 2:
                out.append(c)                  # glifo duplicado (aiin → aiiin)
        return np.array(out, dtype=np.uint8)
    raise ValueError(kind)


def tolerantes(text_words: list[str], dic: set[str], por_largo: dict) -> int:
    """Palabras distintas de ≥ 5 letras que están a UNA sustitución de una palabra del diccionario (o son exactas)."""
    n = 0
    for w in set(text_words):
        if len(w) < 5:
            continue
        if w in dic:
            n += 1; continue
        for d in por_largo.get(len(w), ()):
            if sum(a != b for a, b in zip(w, d)) == 1:
                n += 1; break
    return n


def resolver(ct, ntok, lm, seed, iters, blocks):
    hp = CFG["modes_params"]["homo"]
    spec = JobSpec(job_id=0, ct=ct, ntok=ntok, lang=lm["_lang"], mode="homo", period=1, iters=iters,
                   t0=hp["t0"], max_null_types=0, max_null_frac=1.0, seed=seed,
                   kl_weight=CFG["engine"]["kl_weight"], scorer="quad", multi_prob=0.0,
                   kl2_weight=CFG["engine"].get("kl2_weight", 0.0), nunits=25)
    b = Batch([spec], {lm["_lang"]: lm}, blocks)
    b.init_state()
    while not b.done():
        b.step(2000)
    return b.results()[0]


def caso(lang, kind, p, seed, length=2000, nsym=30, iters=20000, blocks=8):
    lm = langmodel.load(ROOT / "data" / "lang" / lang); lm["_lang"] = lang
    lm["words"] = scoring.load_words(lang)
    klw, k2 = CFG["engine"]["kl_weight"], CFG["engine"].get("kl2_weight", 0.0)
    corpus = (ROOT / "data" / "lang" / lang / "corpus.txt").read_text().split()
    hold = corpus[int(len(corpus) * 0.9):]
    rng = np.random.default_rng(1000 + seed)
    # texto con sus palabras (para medir palabras tolerantes) y continuo para cifrar
    st = int(rng.integers(0, len(hold) - 1500))
    words, tot = [], 0
    for w in hold[st:]:
        words.append(w); tot += len(w)
        if tot >= length:
            break
    text = "".join(words)
    plain = langmodel.to_ids(text)
    ct0, key_true, _ = substitution.encrypt_homophonic(plain, nsym, rng, 1)
    ct = estropea(ct0, nsym, kind, p, np.random.default_rng(2000 + seed))
    # como el pipeline real: símbolos reordenados por frecuencia del texto (con errores)
    order = np.argsort(-np.bincount(ct, minlength=nsym), kind="stable")
    remap = np.empty(nsym, dtype=np.uint8); remap[order] = np.arange(nsym)
    ctr, ct0r = remap[ct], remap[ct0]
    t = time.time()
    res = resolver(ctr, nsym, lm, seed, iters, blocks)
    key = np.asarray(res["key"])
    dec_clean = key[ct0r]
    clave = float((dec_clean == plain).mean())
    dec = key[ctr]
    ev = scoring.evaluate(dec.astype(np.uint8), lm, klw, k2)
    # control markov1 del texto CON errores, mismo motor
    mc = markov_surrogate(ctr, nsym, 7 + seed)
    rc = resolver(mc, nsym, lm, seed, iters, blocks)
    evc = scoring.evaluate(np.asarray(rc["key"])[mc].astype(np.uint8), lm, klw, k2)
    # palabras: cortar el descifrado del texto limpio por las longitudes de las palabras originales
    # (el Voynich trae sus espacios); con indel solo se puede medir sobre el texto limpio
    dtxt = substitution.ids_to_str(dec_clean if kind == "indel" else dec)
    out_words, i = [], 0
    for w in words:
        out_words.append(dtxt[i:i + len(w)]); i += len(w)
    dic = set(lm["words"]) | set(w for w in corpus[:int(len(corpus) * 0.9)] if len(w) >= 5)   # SIN el texto de prueba
    por_largo: dict = {}
    for d in dic:
        if len(d) >= 5:
            por_largo.setdefault(len(d), []).append(d)
    exactas = len({w for w in out_words if len(w) >= 5 and w in dic})
    tol = tolerantes(out_words, dic, por_largo)
    verdad = len({w for w in words if len(w) >= 5 and w in dic})
    ctxt = substitution.ids_to_str(np.asarray(rc["key"])[mc].astype(np.uint8))
    cw, i = [], 0
    for w in words:
        cw.append(ctxt[i:i + len(w)]); i += len(w)
    exactas_c = len({w for w in cw if len(w) >= 5 and w in dic})
    tol_c = tolerantes(cw, dic, por_largo)
    return {"lang": lang, "kind": kind, "p": p, "seed": seed, "clave": round(clave, 3),
            "leg": round(ev["legibility"], 3), "leg_ctrl": round(evc["legibility"], 3),
            "delta": round(ev["legibility"] - evc["legibility"], 3), "word_z": round(ev["word_z"], 2),
            "word_z_ctrl": round(evc["word_z"], 2), "exactas5": exactas, "tolerantes5": tol, "verdad5": verdad, "exactas5_ctrl": exactas_c, "tolerantes5_ctrl": tol_c,
            "s": round(time.time() - t, 1), "muestra": dtxt[:90]}


def informe():
    R = [json.loads(l) for l in OUT.read_text().splitlines()] if OUT.exists() else []
    o = ["# Control positivo con errores de transcripción (decisión 17)", "",
         "Homofónico de 30 símbolos, 2000 letras, 20.000 iteraciones × 1024 cadenas (como las campañas), CPU. "
         "`clave` = % del texto limpio que descifra bien la clave encontrada. `Δ` = legibilidad − control markov1 "
         "(umbral de hallazgo +0,15). `palabras ≥5` = distintas exactas / a una letra (tolerantes) / las que hay de verdad; diccionario SIN el texto de prueba. Con `indel` las palabras se miden sobre el texto limpio (solo cuenta la clave).", "",
         "| lengua | error | % | semilla | clave | leg | control | Δ | ¿pasa? | word_z (ctrl) | palabras ≥5 exactas / tolerantes / verdad | control: exactas / tolerantes | muestra |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in sorted(R, key=lambda r: (r["lang"], r["kind"], r["p"], r["seed"])):
        pasa = "sí" if r["delta"] >= 0.15 else "NO"
        o.append(f"| {r['lang']} | {r['kind']} | {int(r['p']*100)} | {r['seed']} | {r['clave']:.0%} | {r['leg']} | {r['leg_ctrl']} | "
                 f"{r['delta']:+.3f} | {pasa} | {r['word_z']} ({r['word_z_ctrl']}) | {r['exactas5']} / {r['tolerantes5']} / {r['verdad5']} | "
                 f"{r.get('exactas5_ctrl')} / {r.get('tolerantes5_ctrl')} | `{r['muestra'][:60]}` |")
    MD.write_text("\n".join(o) + "\n")


def main():
    rapido = "--rapido" in sys.argv
    if "--informe" in sys.argv:
        informe(); return
    hechos = set()
    if OUT.exists():
        for l in OUT.read_text().splitlines():
            r = json.loads(l); hechos.add((r["lang"], r["kind"], r["p"], r["seed"]))
    plan = []
    langs = ["la"] if rapido else ["la", "it"]
    seeds = [0] if rapido else [0, 1, 2]
    for lang in langs:
        for seed in seeds:
            plan.append((lang, "sust", 0.0, seed))
            for kind in ("sust", "parejas", "indel"):
                for p in ((0.05,) if rapido else (0.02, 0.05, 0.10)):
                    plan.append((lang, kind, p, seed))
    for c in plan:
        if c in hechos:
            continue
        r = caso(*c, iters=(4000 if rapido else 20000))
        if not rapido:
            with OUT.open("a") as f:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
        print(json.dumps(r, ensure_ascii=False), flush=True)
    if not rapido:
        informe()


if __name__ == "__main__":
    main()
