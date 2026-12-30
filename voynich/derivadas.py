"""E64 · Lenguas DERIVADAS (no van en languages.yaml para no replanificar las campañas antiguas):
  - la_abr, fr_abr: latín y francés ABREVIADOS, tal como los escribían los copistas de 1300-1500 (CoMMA, scripts/fetch_comma.py).
    Se cifraría lo que se ve: sin las letras omitidas. Signos propios: 9/ꝰ/ꝯ -> k, ⁊ (et) -> w, otros signos de final -> y.
  - <lengua>_sv: cada lengua del proyecto SIN VOCALES (a e i o u/v y).
Uso: .venv/bin/python -m voynich.derivadas        (construye data/lang/<id>/)
"""
from __future__ import annotations

import json
import re
import unicodedata
from pathlib import Path

import yaml

from . import langmodel

ROOT = Path(__file__).resolve().parent.parent
BASE = list(yaml.safe_load((ROOT / "config/languages.yaml").read_text()))
ABR, SV = ["la_abr", "fr_abr"], [f"{x}_sv" for x in BASE]
TODAS = ABR + SV
_S = {"ꝰ": "k", "ꝯ": "k", "⁊": "w", "ꝑ": "p", "ꝓ": "p", "ꝗ": "q", "ꝙ": "q", "ꝟ": "v", "ł": "l", "ħ": "h", "đ": "d", "ẜ": "s",
      "": "y", "ꝵ": "y", "ꝭ": "y", "ᷤ": "s", "ᷝ": "l", "¶": " ", "÷": " e "}


def abrevia(t: str) -> str:
    t = re.sub(r"-\n", "", t.lower())
    for k, v in _S.items():
        t = t.replace(k, v)
    # letras voladas (dⁱ, qᵃ, aͣ): cuentan como letra; las tildes de abreviatura se pierden (letra omitida)
    t = "".join(chr(ord("a") + i) if (i := _VOL.get(c)) is not None else c for c in t)
    return " ".join(langmodel.normalize_words(t))


_VOL = {}
for c in map(chr, list(range(0x363, 0x370)) + list(range(0x1D2C, 0x1D6B))):
    m = re.search(r"LETTER (?:SMALL |CAPITAL )?([A-Z])$", unicodedata.name(c, ""))
    if m:
        _VOL[c] = ord(m.group(1)) - 65


def construye() -> None:
    for lid in BASE:
        ws = (ROOT / "data/lang" / lid / "corpus.txt").read_text().split()
        sv = [w for w in (re.sub("[aeiouy]", "", w) for w in ws) if w]
        st = langmodel.build(ROOT / "data/lang" / f"{lid}_sv", [" ".join(sv)]); _guarda(f"{lid}_sv", st)
    for l in ("la", "fr"):
        tx = []
        for k in ("tema", "otros"):
            f = ROOT / f"data/raw/corpus_comma/{l}_{k}.jsonl"
            tx += [abrevia(json.loads(x)["text"]) for x in f.read_text().splitlines()] if f.exists() else []
        if tx:
            # entrelaza los manuscritos para que el 10 % final (reserva) no sea de un solo códice
            _guarda(f"{l}_abr", langmodel.build(ROOT / "data/lang" / f"{l}_abr", tx[1::2] + tx[0::2]))


def construye_sv(lids: list[str]) -> None:
    """E120: versión SIN VOCALES de cualquier lengua con corpus (las que falten; también derivadas: la_abr -> la_abr_sv)."""
    for lid in lids:
        d = ROOT / "data/lang" / f"{lid}_sv"
        if (d / "model.npz").exists():
            continue
        ws = (ROOT / "data/lang" / lid / "corpus.txt").read_text().split()
        sv = [w for w in (re.sub("[aeiouy]", "", w) for w in ws) if w]
        _guarda(f"{lid}_sv", langmodel.build(d, [" ".join(sv)]))


def construye_fl(lids: list[str]) -> None:
    """E124: CONTRACCIÓN (la abreviatura medieval más común: dns = dominus, scs = sanctus): cada palabra -> primera + última letra
    (las de una letra quedan igual). `<l>_fl`. Hipótesis: palabra del Voynich = principio (1.ª letra) + final (última)."""
    for lid in lids:
        d = ROOT / "data/lang" / f"{lid}_fl"
        if (d / "model.npz").exists():
            continue
        ws = (ROOT / "data/lang" / lid / "corpus.txt").read_text().split()
        _guarda(f"{lid}_fl", langmodel.build(d, [" ".join(w[0] + w[-1] if len(w) > 1 else w for w in ws)]))


def _guarda(lid, st):
    (ROOT / "data/lang" / lid / "stats.json").write_text(json.dumps(st, indent=1))
    print(f"[{lid}] {st['n_words']} palabras, {st['n_letters']} letras, techo {st['ceiling']:.3f} suelo {st['floor']:.3f}", flush=True)


if __name__ == "__main__":
    construye()
