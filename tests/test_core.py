import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from voynich import langmodel, scoring  # noqa: E402
from voynich.ciphers import substitution, transposition  # noqa: E402
from voynich.ivtff import clean_line  # noqa: E402
from voynich.tokenize import page_tokens, tokenize  # noqa: E402


def test_clean_line():
    assert clean_line("<%>fachys.ykal.[cth:oto]res<!@254;>") == "fachys.ykal.cthres"
    assert clean_line("sory.ckhar.or,y.@210;") == "sory.ckhar.or,y.?"


def test_tokenize_and_directions():
    assert tokenize("qokaiinchedy", "verbose") == ["qo", "k", "aiin", "ch", "e", "dy"]
    words = ["chol", "daiin"]
    assert page_tokens(words, "glyph", "rev") == ["n", "i", "i", "a", "d", "l", "o", "ch"]
    assert page_tokens(words, "glyph", "wordrev") == ["l", "o", "ch", "n", "i", "i", "a", "d"]


def test_normalize():
    assert langmodel.normalize_words("Jesús vino, Señor & ſu") == ["iesus", "uino", "senor", "et", "su"]


@pytest.mark.parametrize("period", [1, 3])
def test_substitution_roundtrip(period):
    rng = np.random.default_rng(0)
    plain = rng.integers(0, langmodel.NL, 500).astype(np.uint8)
    ct, key, sh = substitution.encrypt_homophonic(plain, 30, rng, period)
    assert (substitution.decrypt(ct, key, sh, period) == plain).all()


def test_nulls_removed():
    ct = np.array([0, 1, 2, 1], dtype=np.uint8)
    key = [0, substitution.NULLSYM, 2]
    assert substitution.decrypt(ct, key).tolist() == [0, 2]


@pytest.mark.parametrize("spec", ["rail:3", "col:5", "brev:4"])
def test_transpositions_are_permutations(spec):
    ct = np.arange(103, dtype=np.uint8)
    out = transposition.apply(ct, spec)
    assert sorted(out.tolist()) == ct.tolist()


def test_rail_fence_decode():
    plain = np.frombuffer(b"WEAREDISCOVERED", dtype=np.uint8)
    enc = np.frombuffer(b"WECRERDSOEEAIVD", dtype=np.uint8)  # rail fence 3 rails
    assert bytes(transposition.rail_fence_decode(enc, 3)) == bytes(plain)


def test_word_hits_reversed():
    hits, z, long_hits = scoring.word_hits("xxsuimodxxdominusxx", ["dominus", "domi"])
    assert hits.get("dominus") == 1
    assert "imod(inv)" in hits


# ---------------------------------------------------------------- unidades, anagramas, árbol
def test_decrypt_units_and_word_boundaries():
    t = langmodel.units_table(["qu", "rum"])
    # token0 -> 'qu' (25), token1 -> 'a', token2 -> nulo, token3 -> 'rum' (26)
    key = [25, langmodel.A2I["a"], substitution.NULLSYM, 26]
    ct = np.array([0, 1, substitution.WB, 2, 3, 1], dtype=np.uint8)
    words = substitution.decrypt_words(ct, key, units=t)
    assert [substitution.ids_to_str(w) for w in words] == ["qua", "ruma"]
    assert substitution.ids_to_str(substitution.decrypt(ct, key, units=t)) == "quaruma"


def test_anagram_hash_is_order_invariant():
    a = langmodel.ana_hash(langmodel.to_ids("roma"))
    b = langmodel.ana_hash(langmodel.to_ids("amor"))
    c = langmodel.ana_hash(langmodel.to_ids("ramo"))
    d = langmodel.ana_hash(langmodel.to_ids("romb"))
    assert a == b == c and a != d


def test_extension_order_is_permutation():
    from voynich.gpu.engine import extension_order
    ct = np.random.default_rng(0).integers(0, 12, 400).astype(np.uint8)
    order = extension_order(ct, 12)
    assert sorted(order) == list(range(12))


def test_page_word_tokens_directions():
    from voynich.tokenize import page_word_tokens
    w = ["chol", "dar"]
    assert page_word_tokens(w, "glyph", "rev") == [["r", "a", "d"], ["l", "o", "ch"]]
    assert page_word_tokens(w, "glyph", "wordrev") == [["l", "o", "ch"], ["r", "a", "d"]]


def test_eyeball_affine_includes_caesar_and_atbash():
    from voynich.eyeball import _apply
    words = [[0, 1, 2]]
    assert _apply(words, ("affine", 1, 3)).tolist() == [3, 4, 5]
    assert _apply(words, ("affine", 23, 23)).tolist() == [23, 22, 21]


# ---------------------------------------------------------------- cifrados posicionales
def test_positional_classes():
    from voynich.ciphers import positional
    pc, n, fixed = positional.classes([2, 3], "text:2")
    assert pc.tolist() == [0, 1, 2, 3, 4] and n == 24 and fixed[:3] == [0, 2, 4]
    pc, n, fixed = positional.classes([2, 3], "wordidx:1")
    assert pc.tolist() == [0, 0, 1, 1, 1] and fixed[1] == 1
    pc, n, fixed = positional.classes([2, 9], "word:free")
    assert pc.tolist() == [0, 1, 0, 1, 2, 3, 4, 5, 6, 7, 7] and n == 8 and fixed is None
    assert positional.slot_tokens([["a"], ["b", "c", "d"]]) == [["a^S"], ["b^I", "c^M", "d^F"]]


def test_decrypt_with_position_classes():
    key = list(range(24))
    ct = np.array([0, 0, 0], dtype=np.uint8)
    out = substitution.decrypt(ct, key, shifts=[0, 1, 2], period=3, pclass=np.array([2, 1, 0]))
    assert out.tolist() == [2, 1, 0]


def test_clitic_resegmentation_for_cribs():
    from voynich.search import build_cipher
    ct, vocab, _ = build_cipher(["sol", "dar", "ols"], "glyph", "fwd", "none", "homo",
                                scorer="anagram", clitic="s")
    words, cur = [], []
    for t in ct:
        if t == 255:
            words.append("".join(vocab[i] for i in cur)); cur = []
        else:
            cur.append(t)
    assert words == ["s", "ol", "dar", "ol", "s"]


# ---------------------------------------------------------------- "todo o nada"
def test_all_or_nothing_transforms_roundtrip():
    from voynich.ciphers import transposition as T
    p = np.arange(37, dtype=np.uint8)
    perm = [3, 0, 2, 1]
    assert (T.keyed_columnar_decode(p[T.keyed_columnar_order(37, perm)], perm) == p).all()
    k = 5
    assert (T.decimation_decode(p[(np.arange(37) * k) % 37], k) == p).all()
    assert (T.apply(T.snake_decode(p, 6), "snake:6") == p).all()
    assert len(T.apply(p, "nth:3:0")) == 37 - 13


def test_learned_scheme_tokenization():
    from voynich.tokenize import _apply_learned
    ops = [["drop", "e"], ["merge", "q", "o"], ["merge", "qo", "k"]]
    assert _apply_learned("qokeedy", ops) == ["qok", "d", "y"]


def test_rings_roundtrip():
    """Anillos (E29): cifrar y descifrar con la clave real devuelve el claro (1-4 anillos, alt y odo)."""
    import numpy as np
    from voynich import rings
    rng = np.random.default_rng(1)
    plain = [list(rng.integers(0, 24, size=int(rng.integers(1, 9)))) for _ in range(80)]
    for n, odo in ((1, False), (2, False), (3, False), (4, False), (2, True)):
        ct, pos, prm = rings.encrypt(plain, rng, n, odo)
        key = np.full(rings.MAXG, 255, np.uint8)
        key[:24] = pos
        assert rings.decrypt(ct, key, prm, n, odo) == [[int(x) for x in w] for w in plain]


def test_rings_stream_roundtrip():
    """Anillos con ESPACIO cifrado (E30): cifrar y descifrar con la clave real devuelve el claro."""
    import numpy as np
    from voynich import rings
    rng = np.random.default_rng(2)
    plain = [list(map(int, rng.integers(0, 24, size=int(rng.integers(1, 9))))) for _ in range(60)]
    for n, odo, every in ((1, False, 1), (3, False, 1), (2, True, 1), (1, False, 3)):
        ct, pos, prm = rings.stream_encrypt(plain, rng, n, odo, every)
        key = np.full(rings.MAXG, 255, np.uint8)
        key[:25] = pos
        assert rings.stream_decrypt(ct, key, prm, n, odo, every) == plain
    assert rings.parse_pos("esp:odo:e2") == (True, True, 2) and rings.parse_pos("alt") == (False, False, 1)
