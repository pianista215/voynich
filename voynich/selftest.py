"""Control positivo: si el motor no recupera un cifrado conocido, no sirve para el Voynich.

Toma un fragmento del corpus de validación (no usado... el corpus completo se usa
para entrenar, así que se toma del 10% final = held-out), lo cifra sin espacios
con una clave aleatoria y comprueba la recuperación en GPU.
"""
from __future__ import annotations

import time
from pathlib import Path

import numpy as np

from . import langmodel, scoring
from .ciphers import substitution

ROOT = Path(__file__).resolve().parent.parent


def positive_control(lang="la", mode="homo", nsym=30, period=1, length=2000, iters=20000,
                     blocks=8, t0=None, seed=1, verbose=True, kl_weight=None) -> dict:
    from .gpu.engine import Batch, JobSpec
    import yaml
    cfg = yaml.safe_load((ROOT / "config" / "search.yaml").read_text())
    lm = langmodel.load(ROOT / "data" / "lang" / lang)
    lm["words"] = scoring.load_words(lang)
    corpus = (ROOT / "data" / "lang" / lang / "corpus.txt").read_text().replace(" ", "")
    hold = corpus[int(len(corpus) * 0.9):]
    rng = np.random.default_rng(seed)
    start = rng.integers(0, max(1, len(hold) - length))
    plain = langmodel.to_ids(hold[start:start + length])
    if mode == "mono":
        nsym = langmodel.NL
    ct, key, shifts = substitution.encrypt_homophonic(plain, nsym, rng, period)
    # reordenar símbolos por frecuencia como hace el pipeline real
    order = np.argsort(-np.bincount(ct, minlength=nsym), kind="stable")
    remap = np.empty(nsym, dtype=np.uint8)
    remap[order] = np.arange(nsym)
    ct = remap[ct]
    hp = cfg["modes_params"][mode]
    spec = JobSpec(job_id=0, ct=ct, ntok=nsym, lang=lang, mode=mode, period=period, iters=iters,
                   t0=t0 if t0 is not None else hp["t0"], max_null_types=hp.get("max_null_types", 0),
                   max_null_frac=hp.get("max_null_frac", 1.0), seed=seed,
                   kl_weight=cfg["engine"]["kl_weight"] if kl_weight is None else kl_weight)
    b = Batch([spec], {lang: lm}, blocks)
    b.init_state()
    t = time.time()
    while not b.done():
        b.step(2000)
    dt = time.time() - t
    res = b.results()[0]
    rec = substitution.decrypt(ct, res["key"], res["shifts"] or [0], period)
    n = min(len(rec), len(plain))
    acc = float((rec[:n] == plain[:n]).mean())
    klw = spec.kl_weight
    ev = scoring.evaluate(rec, lm, klw)
    true_ev = scoring.evaluate(plain, lm, klw)
    out = {"accuracy": acc, "legibility": ev["legibility"], "true_legibility": true_ev["legibility"],
           "seconds": dt, "hits_best": res["hits_best"], "restarts": blocks * 128}
    if verbose:
        print(f"[{lang} {mode} nsym={nsym} p={period} len={length} iters={iters}] "
              f"acierto={acc*100:.1f}%  L={ev['legibility']:.3f} (texto real {true_ev['legibility']:.3f})  "
              f"{dt:.1f}s  convergidas={res['hits_best']}/{blocks*128}")
        print("   original :", substitution.ids_to_str(plain[:120]))
        print("   recuperado:", substitution.ids_to_str(rec[:120]))
    return out
