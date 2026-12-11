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


# ---------------------------------------------------------------- unidades multiletra
# Un glifo puede valer varias letras (dígrafos de la lengua o abreviaturas medievales).
# Tabla de unidades (MAXU x 4, uint8): [longitud, l0, l1, l2]
#   0..23  -> letra simple; 24 -> NULO (longitud 0); 25.. -> unidades multiletra
MAXU = 64
NULLSYM = 24


def build_units(curated: list[str], train: np.ndarray, max_multi: int = MAXU - 25) -> list[str]:
    """Unidades = las curadas (válidas en el alfabeto) + bigramas más frecuentes del corpus."""
    out: list[str] = []
    for u in curated:
        u = "".join(normalize_words(u))
        if 2 <= len(u) <= 3 and u not in out:
            out.append(u)
    big = np.bincount(train[:-1].astype(np.int64) * NL + train[1:], minlength=NL * NL)
    for i in np.argsort(-big):
        if len(out) >= max_multi:
            break
        u = ALPHABET[i // NL] + ALPHABET[i % NL]
        if u not in out:
            out.append(u)
    return out[:max_multi]


def units_table(multi: list[str]) -> np.ndarray:
    t = np.zeros((MAXU, 4), dtype=np.uint8)
    for i in range(NL):
        t[i] = (1, i, 0, 0)
    t[NULLSYM] = (0, 0, 0, 0)
    for j, u in enumerate(multi):
        t[25 + j, 0] = len(u)
        for k, c in enumerate(u):
            t[25 + j, 1 + k] = A2I[c]
    return t


# ---------------------------------------------------------------- anagramas por palabra
# Firma de una palabra independiente del orden de sus letras: suma (mod 2^64) de valores
# aleatorios por letra (hash de Zobrist aditivo). Misma función en GPU (kernels.cu).
ANA_BITS = 17
ANA_SIZE = 1 << ANA_BITS
ZOB = np.random.default_rng(20261203).integers(1, 2**63 - 1, NL, dtype=np.int64).astype(np.uint64)


def ana_hash(ids) -> np.uint64:
    with np.errstate(over="ignore"):
        return np.uint64(ZOB[np.asarray(ids, dtype=np.int64)].sum(dtype=np.uint64))


def ana_slot(h: np.uint64) -> int:
    return int((h ^ (h >> np.uint64(29))) & np.uint64(ANA_SIZE - 1))


def build_anagram(words: list[str], seed: int = 0) -> dict:
    """Tabla hash firma->log10 P(firma) + techo/suelo por longitud para la legibilidad."""
    cnt = Counter()
    for w in words:
        cnt[ana_hash(to_ids(w))] += 1
    total = sum(cnt.values())
    keys = np.zeros(ANA_SIZE, dtype=np.uint64)
    vals = np.zeros(ANA_SIZE, dtype=np.float32)
    # con más firmas que huecos el sondeo lineal no acaba nunca (pasó con el corpus abreviado CoMMA,
    # 2026-12-11): se guardan solo las más frecuentes hasta el 70 % de ocupación; las demás valen como no vistas
    guarda = dict(cnt.most_common(int(ANA_SIZE * 0.7))) if len(cnt) > ANA_SIZE * 0.7 else cnt
    for h, c in guarda.items():
        i = ana_slot(h)
        while keys[i] != 0:
            i = (i + 1) & (ANA_SIZE - 1)
        keys[i] = h
        vals[i] = np.log10(c / total)
    floor = float(np.log10(0.1 / total))
    lut = {h: float(np.log10(c / total)) for h, c in guarda.items()}
    # techo: palabras reales de cada longitud; suelo: letras al azar con la frecuencia de la lengua
    maxlen = 16
    ceil_len = np.zeros(maxlen + 1, dtype=np.float32)
    floor_len = np.zeros(maxlen + 1, dtype=np.float32)
    bylen: dict[int, list[float]] = {}
    for w, c in Counter(words).items():
        L = min(len(w), maxlen)
        bylen.setdefault(L, []).extend([lut.get(ana_hash(to_ids(w)), floor)] * c)
    allids = to_ids("".join(words))
    uni = np.bincount(allids, minlength=NL) / len(allids)
    rng = np.random.default_rng(seed)
    for L in range(1, maxlen + 1):
        ceil_len[L] = np.mean(bylen[L]) if L in bylen else floor
        sims = rng.choice(NL, size=(500, L), p=uni)
        floor_len[L] = np.mean([lut.get(ana_hash(r), floor) for r in sims])
    return {"ana_keys": keys, "ana_vals": vals, "ana_floor": floor,
            "ana_ceil_len": ceil_len, "ana_floor_len": floor_len}


def build(lang_dir: Path, raw_texts: list[str], holdout_frac: float = 0.1, seed: int = 0,
          curated_units: list[str] | None = None) -> dict:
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
    multi = build_units(curated_units or [], train)
    ana = build_anagram(words, seed)
    stats["units"] = multi
    lang_dir.mkdir(parents=True, exist_ok=True)
    tmp = lang_dir / "model.tmp.npz"
    np.savez_compressed(tmp, quad=quad, tri=tri, uni=uni.astype(np.float32),
                        ceiling=stats["ceiling"], floor=stats["floor"],
                        units=units_table(multi), nunits=25 + len(multi), **ana)
    import os
    os.replace(tmp, lang_dir / "model.npz")  # atómico: puede haber una búsqueda leyendo
    (lang_dir / "corpus.txt").write_text(" ".join(words))
    freq = Counter(words)
    (lang_dir / "top_words.txt").write_text(
        "\n".join(f"{w}\t{c}" for w, c in freq.most_common(300)))
    return stats


def load(lang_dir: Path) -> dict:
    d = np.load(lang_dir / "model.npz")
    m = {k: d[k] for k in d.files}
    if "units" not in m:  # modelos antiguos
        m["units"], m["nunits"] = units_table([]), 25
    return m


def unit_strings(model: dict) -> list[str]:
    t = model["units"]
    return ["".join(ALPHABET[c] for c in t[i, 1:1 + t[i, 0]]) for i in range(int(model["nunits"]))]


def legibility(score: float, model: dict) -> float:
    """0 = como letras al azar, 1 = como texto real de la lengua."""
    f, c = float(model["floor"]), float(model["ceiling"])
    return (score - f) / (c - f)
