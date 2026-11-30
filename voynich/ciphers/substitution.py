"""Referencia CPU del cifrado de sustitución generalizado que optimiza la GPU.

clave[token] -> letra (0..23) o NULLSYM (24 = nulo / separador)
letra_final = (clave[token] + shifts[i % period]) % 24   (Alberti/Vigenère si period > 1)
"""
from __future__ import annotations

import numpy as np

from ..langmodel import ALPHABET, NL

NULLSYM = 24


def decrypt(ct: np.ndarray, key, shifts=(0,), period: int = 1) -> np.ndarray:
    key = np.asarray(key, dtype=np.int64)
    l = key[ct]
    if period > 1:
        sh = np.asarray(shifts, dtype=np.int64)[np.arange(len(ct)) % period]
        l = np.where(l == NULLSYM, NULLSYM, (l + sh) % NL)
    return l[l != NULLSYM].astype(np.uint8)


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
