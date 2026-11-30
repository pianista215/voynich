"""Normalización ortográfica medieval y modelos de n-gramas sin espacios.

Alfabeto común de 24 letras (i/j y u/v fusionadas, como en la escritura de la
época). Los espacios se eliminan: el modelo puntúa texto continuo, igual que
tratamos las páginas del Voynich.
"""
from __future__ import annotations

import re
import unicodedata
from collections import Counter
from pathlib import Path

import numpy as np

ALPHABET = "abcdefghiklmnopqrstuwxyz"
NL = len(ALPHABET)  # 24
A2I = {c: i for i, c in enumerate(ALPHABET)}

_SPECIAL = {
    "ß": "ss", "æ": "ae", "œ": "oe", "þ": "th", "ð": "th", "ȝ": "gh", "ſ": "s",
    "j": "i", "v": "u", "ç": "c", "ñ": "n", "ƿ": "w", "&": " et ",
}


def normalize_words(text: str) -> list[str]:
    """Texto -> lista de palabras en el alfabeto de 24 letras."""
    t = text.lower()
    for k, v in _SPECIAL.items():
        t = t.replace(k, v)
    t = unicodedata.normalize("NFKD", t)
    t = "".join(ch for ch in t if not unicodedata.combining(ch))
    for k, v in _SPECIAL.items():  # de nuevo tras NFKD (p.ej. 'j' con diacrítico)
        t = t.replace(k, v)
    t = re.sub(r"[^a-z]+", " ", t)
    return [w for w in t.split() if all(c in A2I for c in w)]


def to_ids(s: str) -> np.ndarray:
    return np.fromiter((A2I[c] for c in s), dtype=np.uint8, count=len(s))


def ngram_logprobs(ids: np.ndarray, n: int, floor_count: float = 0.01) -> np.ndarray:
    """log10 P(x_1..x_n) CONJUNTA, con suelo log10(floor_count/N) para n-gramas no vistos.

    Ojo: NO usar probabilidad condicional con suavizado add-k: un contexto no visto
    recibe 1/24 (-1.38), mejor que muchas combinaciones reales, y el optimizador
    acaba fabricando galimatías de letras raras (bug detectado con el control positivo).
    """
    idx = np.zeros(len(ids) - n + 1, dtype=np.int64)
    for j in range(n):
        idx = idx * NL + ids[j: len(ids) - n + 1 + j]
    counts = np.bincount(idx, minlength=NL ** n).astype(np.float64)
    total = counts.sum()
    return np.log10(np.maximum(counts, floor_count) / total).astype(np.float32)


def mean_quad_score(ids: np.ndarray, quad: np.ndarray) -> float:
    if len(ids) < 4:
        return float("nan")
    idx = ((ids[:-3].astype(np.int64) * NL + ids[1:-2]) * NL + ids[2:-1]) * NL + ids[3:]
    return float(quad[idx].mean())


def build(lang_dir: Path, raw_texts: list[str], holdout_frac: float = 0.1, seed: int = 0) -> dict:
    """Construye y guarda el modelo de una lengua. Devuelve estadísticas."""
    words: list[str] = []
    for t in raw_texts:
        words.extend(normalize_words(t))
    cont = "".join(words)
    ids = to_ids(cont)
    cut = int(len(ids) * (1 - holdout_frac))
    train, hold = ids[:cut], ids[cut:]

    quad = ngram_logprobs(train, 4)
    tri = ngram_logprobs(train, 3)
    uni = np.bincount(train, minlength=NL) / len(train)

    # Techo y suelo de legibilidad: texto real no visto vs. mismas letras barajadas.
    rng = np.random.default_rng(seed)
    win = 2000
    ceil_s, floor_s = [], []
    for start in range(0, max(1, len(hold) - win), max(1, (len(hold) - win) // 20 or 1)):
        seg = hold[start:start + win]
        ceil_s.append(mean_quad_score(seg, quad))
        floor_s.append(mean_quad_score(rng.permutation(seg), quad))
    stats = {
        "n_words": len(words),
        "n_letters": int(len(ids)),
        "ceiling": float(np.mean(ceil_s)), "ceiling_sd": float(np.std(ceil_s)),
        "floor": float(np.mean(floor_s)), "floor_sd": float(np.std(floor_s)),
        "unigram": uni.tolist(),
    }
    lang_dir.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(lang_dir / "model.npz", quad=quad, tri=tri, uni=uni.astype(np.float32),
                        ceiling=stats["ceiling"], floor=stats["floor"])
    (lang_dir / "corpus.txt").write_text(" ".join(words))
    freq = Counter(words)
    (lang_dir / "top_words.txt").write_text(
        "\n".join(f"{w}\t{c}" for w, c in freq.most_common(300)))
    return stats


def load(lang_dir: Path) -> dict:
    d = np.load(lang_dir / "model.npz")
    return {k: d[k] for k in d.files}


def legibility(score: float, model: dict) -> float:
    """0 = como letras al azar, 1 = como texto real de la lengua."""
    f, c = float(model["floor"]), float(model["ceiling"])
    return (score - f) / (c - f)
