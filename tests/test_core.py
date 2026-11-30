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
