"""César y derivados sobre las letras EVA, para revisar A OJO.

El espacio de claves es diminuto, así que se puntúa todo y se escribe una galería con los
mejores candidatos por lengua (texto con los espacios del manuscrito, para leerlo):
  - afín:      x -> (a·x + b) mod 24, a coprimo con 24 (incluye César a=1 y Atbash a=23,b=23)
  - vigenère:  clave = cada palabra clave de la lengua (3-6 letras), sobre el alfabeto de 24
  - direcciones: fwd, rev (página invertida), wordrev (cada palabra invertida)

Ojo: las letras EVA son una convención moderna por parecido gráfico, así que un César
"sobre EVA" solo tendría sentido si el autor eligió glifos parecidos a letras latinas.
Es barato y sirve como prueba rápida; el z-score indica si el mejor destaca del montón.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np

from . import langmodel, scoring
from .langmodel import A2I, ALPHABET, NL

ROOT = Path(__file__).resolve().parent.parent
AFFINE_A = [a for a in range(1, NL) if np.gcd(a, NL) == 1]


def _eva_words(folio: str, direction: str) -> list[list[int]]:
    from .search import pages
    words = []
    for w in pages()[folio].text_spaced.split():
        w = w.replace("?", "").replace("j", "i").replace("v", "u")
        ids = [A2I[c] for c in w if c in A2I]
        if ids:
            words.append(ids)
    if direction == "rev":
        words = [w[::-1] for w in words[::-1]]
    elif direction == "wordrev":
        words = [w[::-1] for w in words]
    return words


def _candidates(lang_words: list[str]):
    for a in AFFINE_A:
        for b in range(NL):
            name = "César" if a == 1 else ("Atbash" if (a, b) == (23, 23) else "afín")
            yield f"{name} a={a} b={b}", ("affine", a, b)
    for kw in lang_words:
        if 3 <= len(kw) <= 6:
            yield f"Vigenère clave='{kw}'", ("vig", kw)


def _apply(words, spec):
    flat = np.array([l for w in words for l in w], dtype=np.int64)
    if spec[0] == "affine":
        out = (spec[1] * flat + spec[2]) % NL
    else:
        k = np.array([A2I[c] for c in spec[1]], dtype=np.int64)
        out = (flat - k[np.arange(len(flat)) % len(k)]) % NL  # descifrado Vigenère
    return out.astype(np.uint8)


def run(folios: list[str], langs: list[str] | None = None, top: int = 12) -> list[Path]:
    import yaml
    from .search import load_lms
    cfg = yaml.safe_load((ROOT / "config" / "search.yaml").read_text())
    klw, kl2w = cfg["engine"]["kl_weight"], cfg["engine"].get("kl2_weight", 0.0)
    lang_cfg = yaml.safe_load((ROOT / "config" / "languages.yaml").read_text())
    langs = langs or list(lang_cfg)
    lms = load_lms(langs)
    outdir = ROOT / "results" / "eyeball"
    outdir.mkdir(parents=True, exist_ok=True)
    paths = []
    for folio in folios:
        rows = []
        for direction in ("fwd", "rev", "wordrev"):
            words = _eva_words(folio, direction)
            lens = [len(w) for w in words]
            for lang in langs:
                lm = lms[lang]
                for name, spec in _candidates(lang_cfg[lang]["words"]):
                    plain = _apply(words, spec)
                    ev = scoring.evaluate(plain, lm, klw, kl2w)
                    rows.append((ev["legibility"], lang, direction, name, plain, lens, ev))
        L = np.array([r[0] for r in rows])
        mu, sd = float(L.mean()), float(L.std() + 1e-9)
        rows.sort(key=lambda r: -r[0])

        def spaced(plain, lens, n=320):
            out, i = [], 0
            for ln in lens:
                out.append("".join(ALPHABET[c] for c in plain[i:i + ln]))
                i += ln
                if sum(len(x) + 1 for x in out) > n:
                    break
            return " ".join(out)

        md = [f"# Galería César y derivados — {folio}", "",
              f"{len(rows)} candidatos (afín/César/Atbash + Vigenère con palabras clave) × 3 "
              f"direcciones × {len(langs)} lenguas. Legibilidad media {mu:.3f} ± {sd:.3f}.",
              "", "Con tantos candidatos, el mejor por puro azar suele quedar a z ≈ 3,5-4. "
              "**Solo merece mirarse con calma algo con z ≥ 5 o que se lea a simple vista.**", "",
              "## Mejores en general", ""]
        for leg, lang, d, name, plain, lens, ev in rows[:top]:
            md += [f"- **L={leg:.3f}** (z={(leg-mu)/sd:+.1f}) · {lang} · {d} · {name}",
                   f"  `{spaced(plain, lens)}`"]
        md += ["", "## Mejor por lengua", ""]
        for lang in langs:
            best = next(r for r in rows if r[1] == lang)
            leg, _, d, name, plain, lens, ev = best
            md += [f"- **{lang}** L={leg:.3f} (z={(leg-mu)/sd:+.1f}) · {d} · {name} · "
                   f"palabras: {ev['words']}", f"  `{spaced(plain, lens)}`"]
        p = outdir / f"{folio}.md"
        p.write_text("\n".join(md) + "\n")
        paths.append(p)
        b = rows[0]
        print(f"{folio}: mejor L={b[0]:.3f} z={(b[0]-mu)/sd:+.1f} ({b[1]}, {b[2]}, {b[3]}) -> {p}")
    return paths
