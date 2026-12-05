"""Esquemas de tokenización del texto EVA continuo.

EVA es una transliteración *por trazos*: muchos glifos reales del manuscrito se
escriben con 2-4 letras EVA (ch, sh, cth, ckh, ...). Además, varias hipótesis de
"cifrado verboso" proponen que grupos frecuentes (qo, aiin, dy, ...) son UNA
letra en claro. La tokenización es, por tanto, un eje de búsqueda.

Cada esquema es una lista ordenada de unidades multiletra; la tokenización es
greedy de izquierda a derecha con preferencia por la unidad más larga.
"""
from __future__ import annotations

SCHEMES: dict[str, list[str]] = {
    # Cada letra EVA es un símbolo.
    "eva": [],
    # Glifos reales: gallows con pedestal y benches.
    "glyph": ["cth", "ckh", "cph", "cfh", "ch", "sh"],
    # Glifos + grupos de 'i' (minims) que casi siempre van juntos.
    "glyph_i": ["cth", "ckh", "cph", "cfh", "iiin", "iin", "iir", "in", "ir", "ch", "sh", "ee"],
    # Hipótesis verbosa fuerte: grupos muy frecuentes = 1 letra.
    "verbose": ["cth", "ckh", "cph", "cfh", "aiin", "aiir", "ain", "air", "iin", "qo",
                "ch", "sh", "ee", "dy", "ol", "or", "ar", "al"],
}


_LEARNED = None


def learned_schemes() -> dict:
    """Agrupaciones aprendidas (config/learned_schemes.yaml): lista ordenada de operaciones
    ['merge', a, b] / ['drop', t] aplicadas dentro de cada palabra (ver voynich/pum.py)."""
    global _LEARNED
    if _LEARNED is None:
        from pathlib import Path
        import yaml
        f = Path(__file__).resolve().parent.parent / "config" / "learned_schemes.yaml"
        _LEARNED = yaml.safe_load(f.read_text()) if f.exists() else {}
    return _LEARNED


def _apply_learned(word: str, ops: list) -> list[str]:
    w = list(word)
    for op in ops:
        if op[0] == "drop":
            w = [x for x in w if x != op[1]]
        else:
            a, b = op[1], op[2]
            r, i = [], 0
            while i < len(w):
                if i + 1 < len(w) and w[i] == a and w[i + 1] == b:
                    r.append(a + b); i += 2
                else:
                    r.append(w[i]); i += 1
            w = r
    return w


def tokenize(text: str, scheme: str) -> list[str]:
    if scheme not in SCHEMES and scheme in learned_schemes():
        return _apply_learned(text, learned_schemes()[scheme]["ops"])
    units = sorted(SCHEMES[scheme], key=len, reverse=True)
    out, i, n = [], 0, len(text)
    while i < n:
        for u in units:
            if text.startswith(u, i):
                out.append(u)
                i += len(u)
                break
        else:
            out.append(text[i])
            i += 1
    return out


def encode(tokens: list[str], vocab: list[str] | None = None) -> tuple[list[int], list[str]]:
    """Convierte tokens a ids. El vocabulario se ordena por frecuencia descendente."""
    if vocab is None:
        from collections import Counter
        vocab = [t for t, _ in Counter(tokens).most_common()]
    idx = {t: i for i, t in enumerate(vocab)}
    return [idx[t] for t in tokens], vocab


DIRECTIONS = ("fwd", "rev", "wordrev")


def page_tokens(words: list[str], scheme: str, direction: str) -> list[str]:
    """words: palabras EVA de la página (con los espacios del manuscrito).

    Se tokeniza ANTES de invertir para que 'ch' siga siendo una unidad.
    fwd      -> página continua (sin espacios) tal cual
    rev      -> secuencia de tokens de la página invertida (derecha->izquierda)
    wordrev  -> cada palabra invertida, orden de palabras normal
    """
    if scheme not in SCHEMES:  # agrupación aprendida: se aplica palabra a palabra
        toks = [t for w in words for t in tokenize(w, scheme)]
        if direction == "fwd":
            return toks
        if direction == "rev":
            return toks[::-1]
    if direction == "fwd":
        return tokenize("".join(words), scheme)
    if direction == "rev":
        return tokenize("".join(words), scheme)[::-1]
    if direction == "wordrev":
        out: list[str] = []
        for w in words:
            out.extend(tokenize(w, scheme)[::-1])
        return out
    raise ValueError(direction)


def page_word_tokens(words: list[str], scheme: str, direction: str) -> list[list[str]]:
    """Tokens agrupados por palabra del manuscrito (para el puntuador de anagramas)."""
    out = [tokenize(w, scheme) for w in words]
    if direction == "rev":
        out = [t[::-1] for t in out[::-1]]
    elif direction == "wordrev":
        out = [t[::-1] for t in out]
    return out
