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


# ---------------------------------------------------------------- familias "todo o nada"
# (la parte estructural no da pistas parciales: se enumeran todas y se evalúan con una
# medida invariante a la sustitución; ver voynich/pum.py)

def keyed_columnar_order(n: int, perm) -> np.ndarray:
    """Posición en claro de cada símbolo del cifrado: se escribió por filas de ancho W y se
    leyeron las columnas en el orden `perm` (la palabra clave)."""
    W = len(perm)
    return np.concatenate([np.arange(c, n, W) for c in perm])


def keyed_columnar_decode(ct: np.ndarray, perm) -> np.ndarray:
    out = np.empty_like(ct)
    out[keyed_columnar_order(len(ct), perm)] = ct
    return out


def decimation_decode(ct: np.ndarray, k: int) -> np.ndarray:
    """Se escribió tomando cada k-ésimo símbolo (k coprimo con n): c[j] = p[(j·k) mod n]."""
    n = len(ct)
    # k no coprimo con n (p. ej. al verificar la clave en otra página): antes quedaban huecos SIN INICIALIZAR (basura -> IndexError
    # en `vms verify`, hallazgo 105464). Se recorta al mayor n' <= n coprimo con k (los últimos símbolos se pierden).
    while n > 1 and np.gcd(k, n) != 1:
        n -= 1
    ct = ct[:n]
    out = np.empty_like(ct)
    out[(np.arange(n) * k) % n] = ct
    return out


def snake_decode(ct: np.ndarray, w: int) -> np.ndarray:
    """Bustrófedon: filas de ancho w, las impares escritas al revés."""
    n = len(ct) - len(ct) % w
    m = ct[:n].reshape(-1, w).copy()
    m[1::2] = m[1::2, ::-1]
    return np.concatenate([m.reshape(-1), ct[n:]])


def nth_drop(ct: np.ndarray, k: int, r: int) -> np.ndarray:
    """Nulos en posiciones fijas: se eliminan los símbolos j con j % k == r."""
    return ct[np.arange(len(ct)) % k != r]


def apply(ct: np.ndarray, spec: str) -> np.ndarray:
    """spec: 'none' | 'rail:K' | 'col:W' | 'brev:B' | 'ckey:0213...' (columnar con clave) |
    'dec:K' (decimación) | 'snake:W' (bustrófedon) | 'nth:K:R' (nulos en posiciones fijas).
    ('wdrop:first|last' se aplica sobre las palabras en search.build_cipher.)"""
    if spec == "none" or spec.startswith("wdrop"):
        return ct
    kind, _, arg = spec.partition(":")
    if kind == "ckey":
        return keyed_columnar_decode(ct, [int(c, 36) for c in arg])
    if kind == "nth":
        k, r = arg.split(":")
        return nth_drop(ct, int(k), int(r))
    k = int(arg)
    return {"rail": rail_fence_decode, "col": columnar_decode, "brev": block_reverse,
            "dec": decimation_decode, "snake": snake_decode}[kind](ct, k)
