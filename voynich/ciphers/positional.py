"""Cifrados POSICIONALES "caseros": el desplazamiento (o el alfabeto) depende de la posición.

Motivación: en el Voynich cada glifo tiene posiciones casi fijas dentro de la palabra
(q al principio, n/y al final, gallows en medio). Un cifrado que dependa de la posición lo
produce de forma natural. Todas usan como base una sustitución con alfabeto mezclado:

  text:K     César progresivo en el texto: letra i desplazada K·i   (idea de Trithemius, 1508)
  wordidx:K  César progresivo por palabra: palabra j desplazada K·j
  word:free  desplazamiento según la posición DENTRO de la palabra (0..6, 7+), libres
  word:K     idem progresivo fijo: k-ésima letra de cada palabra desplazada K·k
  slots      un alfabeto distinto para la letra inicial, las del medio, la final y las
             palabras de una sola letra (se modela separando cada glifo por su posición)

Se aplican sobre la secuencia en el orden de lectura YA orientado (fwd/rev/wordrev).
"""
from __future__ import annotations

import numpy as np

from ..langmodel import NL

NCLS = 24        # nº de clases para los progresivos (periodo natural del alfabeto de 24)
WORD_FREE = 8    # posiciones 0..6 y "7 o más"


def classes(word_lengths: list[int], spec: str):
    """Devuelve (pclass uint8 por token, nº de clases, desplazamientos fijos o None)."""
    kind, _, arg = spec.partition(":")
    n = sum(word_lengths)
    idx_text = np.arange(n)
    idx_word = np.concatenate([np.full(L, j) for j, L in enumerate(word_lengths)]) if n else np.zeros(0, int)
    idx_in = np.concatenate([np.arange(L) for L in word_lengths]) if n else np.zeros(0, int)
    if kind == "text":
        base = idx_text
    elif kind == "wordidx":
        base = idx_word
    elif kind == "word":
        if arg == "free":
            return np.minimum(idx_in, WORD_FREE - 1).astype(np.uint8), WORD_FREE, None
        base = idx_in
    else:
        raise ValueError(spec)
    k = int(arg)
    fixed = [(k * c) % NL for c in range(NCLS)]
    return (base % NCLS).astype(np.uint8), NCLS, fixed


def slot_tokens(word_tokens: list[list[str]]) -> list[list[str]]:
    """Etiqueta cada token con su posición en la palabra: ^I inicial, ^M medio, ^F final, ^S sola."""
    out = []
    for w in word_tokens:
        if len(w) == 1:
            out.append([w[0] + "^S"])
        else:
            out.append([t + ("^I" if i == 0 else "^F" if i == len(w) - 1 else "^M")
                        for i, t in enumerate(w)])
    return out
