"""Transposiciones aplicadas a la secuencia de tokens ANTES de la sustitución.

Todas tienen espacios de clave pequeños y se enumeran exhaustivamente.
Cada función recibe el cifrado y devuelve la secuencia "deshecha" (candidata).
"""
from __future__ import annotations

import numpy as np


def rail_fence_decode(ct: np.ndarray, rails: int) -> np.ndarray:
    n = len(ct)
    pattern = np.concatenate([np.arange(rails), np.arange(rails - 2, 0, -1)])
    rail_of = pattern[np.arange(n) % len(pattern)]
    order = np.argsort(rail_of, kind="stable")  # posiciones en orden de lectura del cifrado
    out = np.empty_like(ct)
    out[order] = ct
    return out


def columnar_decode(ct: np.ndarray, width: int) -> np.ndarray:
    """Se escribió por filas de 'width' y se leyó por columnas (clave identidad)."""
    n = len(ct)
    rows = -(-n // width)
    idx = np.arange(rows * width).reshape(rows, width)
    order = idx.T.reshape(-1)
    order = order[order < n]
    out = np.empty_like(ct)
    out[order] = ct
    return out


def block_reverse(ct: np.ndarray, b: int) -> np.ndarray:
    n = len(ct) - len(ct) % b
    head = ct[:n].reshape(-1, b)[:, ::-1].reshape(-1)
    return np.concatenate([head, ct[n:]])


def apply(ct: np.ndarray, spec: str) -> np.ndarray:
    """spec: 'none' | 'rail:K' | 'col:W' | 'brev:B'"""
    if spec == "none":
        return ct
    kind, arg = spec.split(":")
    k = int(arg)
    return {"rail": rail_fence_decode, "col": columnar_decode, "brev": block_reverse}[kind](ct, k)
