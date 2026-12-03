"""Índice de legibilidad.

1) legibility = (media_log10_cuadrigramas - suelo) / (techo - suelo)
     suelo = letras de la lengua barajadas, techo = texto real no visto
     -> 0 ~ galimatías, 1 ~ texto real. Comparable entre lenguas.
2) palabras clave (20-30 por lengua), buscadas como subcadenas en el texto
   continuo, en sentido normal E INVERTIDO. word_z compara los aciertos con lo
   esperado si las letras fueran independientes (Poisson), solo palabras >= 3.
"""
from __future__ import annotations

import math
from functools import lru_cache
from pathlib import Path

import numpy as np
import yaml

from .langmodel import ALPHABET, NL, legibility, mean_quad_score

ROOT = Path(__file__).resolve().parent.parent


@lru_cache(maxsize=None)
def load_words(lang: str) -> tuple[str, ...]:
    cfg = yaml.safe_load((ROOT / "config" / "languages.yaml").read_text())
    return tuple(w for w in cfg[lang]["words"] if len(w) >= 2)


def count_overlapping(s: str, w: str) -> int:
    n, i = 0, s.find(w)
    while i >= 0:
        n += 1
        i = s.find(w, i + 1)
    return n


def word_hits(text: str, words, min_len: int = 3) -> tuple[dict, float, int]:
    L = len(text)
    if L == 0:
        return {}, 0.0, 0
    freq = np.array([text.count(c) for c in ALPHABET], dtype=float) / L
    fmap = dict(zip(ALPHABET, freq))
    # Se cuentan palabras clave DISTINTAS presentes (no apariciones): el Voynich repite
    # palabras enteras y una sola palabra repetida 30 veces no es señal.
    # Esperado bajo letras independientes: P(aparece) = 1 - exp(-lambda).
    hits, obs, exp, var, long_hits = {}, 0.0, 0.0, 0.0, 0
    for w in words:
        for form, label in ((w, w), (w[::-1], w[::-1] + "(inv)")):
            if label.endswith("(inv)") and form == w:
                continue  # palíndromo
            c = count_overlapping(text, form)
            if c:
                hits[label] = c
            if len(w) >= min_len:
                lam = (L - len(w) + 1) * math.prod(fmap.get(ch, 0.0) for ch in form)
                p = 1.0 - math.exp(-lam)
                obs += 1.0 if c else 0.0
                exp += p
                var += p * (1.0 - p)
                if len(w) >= 4 and c:
                    long_hits += 1
    z = (obs - exp) / math.sqrt(var) if var > 0 else 0.0
    return hits, z, long_hits


def kl_letters(plain_ids: np.ndarray, uni: np.ndarray) -> float:
    """KL(p_texto || p_lengua) en log10."""
    if len(plain_ids) == 0:
        return float("nan")
    p = np.bincount(plain_ids, minlength=NL) / len(plain_ids)
    q = np.maximum(np.asarray(uni, dtype=float), 1e-6)
    nz = p > 0
    return float((p[nz] * (np.log10(p[nz]) - np.log10(q[nz]))).sum())


def kl_bigrams(plain_ids: np.ndarray, lm: dict) -> float:
    if len(plain_ids) < 2:
        return float("nan")
    from .gpu.engine import bigram_logq
    lq = bigram_logq(lm).astype(float)
    b = np.bincount(plain_ids[:-1].astype(np.int64) * NL + plain_ids[1:], minlength=NL * NL)
    p = b / b.sum()
    nz = p > 0
    return float((p[nz] * (np.log10(p[nz]) - lq[nz])).sum())


def evaluate(plain_ids: np.ndarray, lm: dict, kl_weight: float = 0.0, kl2_weight: float = 0.0) -> dict:
    """legibility usa la misma función objetivo que la GPU: cuadrigramas - kl·KL1 - kl2·KL2."""
    s = mean_quad_score(plain_ids, lm["quad"])
    kl = kl_letters(plain_ids, lm["uni"])
    kl2 = kl_bigrams(plain_ids, lm) if kl2_weight > 0 else 0.0
    text = "".join(ALPHABET[i] for i in plain_ids)
    hits, z, long_hits = word_hits(text, lm.get("words") or ())
    obj = s - kl_weight * kl - kl2_weight * kl2
    leg = legibility(obj, lm) if not math.isnan(s) else float("nan")
    return {"mean_quad": s, "kl": kl, "kl2": kl2, "legibility": leg,
            "words": hits, "word_z": z, "long_hits": long_hits}


# ---------------------------------------------------------------- modo anagrama
def evaluate_anagram(words: list[list[int]], lm: dict, kl_weight: float = 0.0, seed: int = 0) -> dict:
    """Cada palabra descifrada se compara, como BOLSA de letras, con el diccionario.

    legibility = (media log10 P(firma) - suelo) / (techo - suelo), con techo y suelo
    calculados para la MISMA distribución de longitudes de palabra (ver langmodel.build_anagram).
    word_z: palabras clave DISTINTAS que aparecen como anagrama de alguna palabra descifrada,
    frente a simulaciones con letras al azar (misma frecuencia de letras y longitudes).
    """
    from .langmodel import ana_hash, ana_slot
    keys, vals, floor = lm["ana_keys"], lm["ana_vals"], float(lm["ana_floor"])

    def lookup(h):
        i = ana_slot(h)
        for _ in range(64):
            k = keys[i]
            if k == h:
                return float(vals[i])
            if k == 0:
                return floor
            i = (i + 1) % len(keys)
        return floor

    words = [w for w in words if w]
    if len(words) < 4:
        return {"mean_quad": float("nan"), "kl": float("nan"), "legibility": float("nan"),
                "words": {}, "word_z": 0.0, "long_hits": 0}
    sigs = [ana_hash(w) for w in words]
    lp = np.array([lookup(h) for h in sigs])
    Ls = np.minimum([len(w) for w in words], len(lm["ana_ceil_len"]) - 1)
    ceil = float(lm["ana_ceil_len"][Ls].mean())
    flo = float(lm["ana_floor_len"][Ls].mean())
    allids = np.array([l for w in words for l in w], dtype=np.uint8)
    kl = kl_letters(allids, lm["uni"])
    leg = (lp.mean() - kl_weight * kl - flo) / (ceil - flo)

    from .langmodel import to_ids
    kw = [w for w in (lm.get("words") or ()) if len(w) >= 3]
    kw_sig = {ana_hash(to_ids(w)): w for w in kw}
    present = set(sigs)
    hits = {}
    for h, w in kw_sig.items():
        c = sigs.count(h)
        if c:
            hits[w + "(anag)"] = c
    obs = len(hits)
    long_hits = sum(1 for k in hits if len(k) - 6 >= 4)
    rng = np.random.default_rng(seed)
    p = np.bincount(allids, minlength=NL) / len(allids)
    sims = []
    for _ in range(20):
        ss = {ana_hash(rng.choice(NL, size=len(w), p=p)) for w in words}
        sims.append(sum(1 for h in kw_sig if h in ss))
    z = (obs - np.mean(sims)) / (np.std(sims) + 0.5)
    return {"mean_quad": float(lp.mean()), "kl": kl, "legibility": float(leg),
            "words": hits, "word_z": float(z), "long_hits": long_hits}
