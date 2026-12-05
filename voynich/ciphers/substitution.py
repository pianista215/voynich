"""Referencia CPU del cifrado de sustitución generalizado que optimiza la GPU.

clave[token] -> letra (0..23) o NULLSYM (24 = nulo / separador)
letra_final = (clave[token] + shifts[i % period]) % 24   (Alberti/Vigenère si period > 1)
"""
from __future__ import annotations

import numpy as np

from ..langmodel import ALPHABET, NL

NULLSYM = 24


WB = 255  # frontera de palabra en el cifrado (solo puntuador de anagramas)


def decrypt(ct: np.ndarray, key, shifts=(0,), period: int = 1, units=None, pclass=None) -> np.ndarray:
    """Texto en claro continuo (ids de letra). units: tabla (MAXU,4) [len,l0,l1,l2] o None.
    pclass: clase de posición de cada token (índice en shifts); None -> i % period."""
    words = decrypt_words(ct, key, shifts, period, units, pclass)
    return np.array([l for w in words for l in w], dtype=np.uint8)


def decrypt_words(ct: np.ndarray, key, shifts=(0,), period: int = 1, units=None,
                  pclass=None) -> list[list[int]]:
    """Igual que decrypt pero respetando las fronteras WB (una lista de letras por palabra).
    Sin fronteras en el cifrado devuelve una sola 'palabra'."""
    key = np.asarray(key, dtype=np.int64)
    if units is None:
        from ..langmodel import units_table
        units = units_table([])
    words, cur = [], []
    for i, t in enumerate(np.asarray(ct)):
        if t == WB:
            if cur:
                words.append(cur)
            cur = []
            continue
        u = units[key[t]]
        if period > 1:
            shv = int(shifts[pclass[i]] if pclass is not None else shifts[i % period])
        else:
            shv = 0
        for k in range(int(u[0])):
            cur.append((int(u[1 + k]) + shv) % NL)
    if cur:
        words.append(cur)
    return words


def ids_to_str(ids) -> str:
    return "".join(ALPHABET[i] for i in ids)


def encrypt_homophonic(plain: np.ndarray, nsym: int, rng: np.random.Generator,
                       period: int = 1) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Control positivo: cifra texto conocido con homófonos (nsym >= 24 símbolos).

    Devuelve (cifrado, clave símbolo->letra, shifts). Con nsym == 24 es monoalfabético.
    """
    assert nsym >= NL
    key = np.concatenate([rng.permutation(NL), rng.integers(0, NL, nsym - NL)])
    shifts = np.zeros(max(period, 1), dtype=np.int64)
    if period > 1:
        shifts[1:] = rng.integers(0, NL, period - 1)
    l = plain.astype(np.int64)
    if period > 1:
        l = (l - shifts[np.arange(len(l)) % period]) % NL
    inv = [np.flatnonzero(key == c) for c in range(NL)]
    ct = np.array([rng.choice(inv[c]) for c in l], dtype=np.uint8)
    return ct, key, shifts
