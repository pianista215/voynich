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


def evaluate(plain_ids: np.ndarray, lm: dict, kl_weight: float = 0.0) -> dict:
    """legibility usa la misma función objetivo que la GPU: cuadrigramas - kl_weight*KL."""
    s = mean_quad_score(plain_ids, lm["quad"])
    kl = kl_letters(plain_ids, lm["uni"])
    text = "".join(ALPHABET[i] for i in plain_ids)
    hits, z, long_hits = word_hits(text, lm.get("words") or ())
    leg = legibility(s - kl_weight * kl, lm) if not math.isnan(s) else float("nan")
    return {"mean_quad": s, "kl": kl, "legibility": leg,
            "words": hits, "word_z": z, "long_hits": long_hits}
