"""E69b · ¿Qué diferencias de glifos son ortografía (ruido) y cuáles significado? Si dos formas son la misma letra escrita
distinto, unirlas AUMENTA la información mutua entre palabras consecutivas (las variantes dispersaban la misma palabra);
si llevan significado, unirlas la BAJA. Control: las mismas medidas uniendo letras de verdad en latín/italiano (e~i, o~u,
c~t: debe bajar) y deshaciendo ruido ortográfico artificial añadido al latín (debe subir).
-> results/fusiones.md
"""
import re
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/analisis"))
from palabras import mi, voynich  # noqa: E402

FUS = {  # nombre -> función palabra -> palabra
    "e+ -> e": lambda w: re.sub("e+", "e", w),
    "i+ -> i": lambda w: re.sub("i+", "i", w),
    "ch = sh": lambda w: w.replace("sh", "ch"),
    "k = t": lambda w: w.replace("t", "k"),
    "p = f": lambda w: w.replace("f", "p"),
    "cXh = X": lambda w: re.sub("c([ktpf])h", r"\1", w),
    "q inicial fuera": lambda w: re.sub("^q", "", w),
    "o inicial fuera": lambda w: re.sub("^o", "", w),
    "y final fuera": lambda w: re.sub("y$", "", w),
    "a = o": lambda w: w.replace("a", "o"),
    "l = r": lambda w: w.replace("r", "l"),
    "n = r (final)": lambda w: re.sub("n$", "r", w),
    "d = s": lambda w: w.replace("s", "d"),
    "todas las gallows = k": lambda w: re.sub("[tpf]", "k", w),
}
REAL = {"e = i": lambda w: w.replace("i", "e"), "o = u": lambda w: w.replace("u", "o"), "c = t": lambda w: w.replace("t", "c"),
        "s final fuera": lambda w: re.sub("s$", "", w), "m = n": lambda w: w.replace("m", "n")}


def ruido(ws, rng):
    """Latín con ortografía variable: e -> ee/eee, i -> ii al azar (30 %), como las series de e/i del Voynich."""
    def f(w):
        return "".join(c * rng.choice([1, 2, 3]) if c in "ei" and rng.random() < .3 else c for c in w)
    return [f(w) for w in ws]


def tabla(nombre, ws, fus, rng):
    base = mi(ws, rng); out = [f"\n## {nombre} (MI base {base:.3f} bits, {len(set(ws))} tipos)\n", "| fusión | tipos | MI | cambio |", "|---|---|---|---|"]
    for k, f in fus.items():
        w2 = [f(w) for w in ws]; m = mi(w2, rng)
        out.append(f"| {k} | {len(set(w2))} | {m:.3f} | {m - base:+.3f} |")
    return out


def parejas(sec, rng):
    """Las 120 parejas de 16 glifos EVA: ¿qué uniones destacan frente a una pareja cualquiera?"""
    import itertools
    ws = voynich(sec)[:20000]; base = mi(ws, rng); G = "oedyaklirnhcstqp"
    r = sorted(((mi([w.replace(b, a) for w in ws], rng) - base, a + "=" + b) for a, b in itertools.combinations(G, 2)), reverse=True)
    d = np.array([x[0] for x in r])
    return [f"\n## Voynich {sec}: las 120 parejas de glifos EVA (media {d.mean():+.4f}, mediana {np.median(d):+.4f}, suben {(d > 0).sum()})\n",
            "Arriba: " + ", ".join(f"{n} {x:+.3f}" for x, n in r[:10]), "", "Abajo: " + ", ".join(f"{n} {x:+.3f}" for x, n in r[-6:])]


def main():
    rng = np.random.default_rng(70); rep = ["# E69b · Fusiones de glifos: ¿ortografía o significado?",
                                            "(Medida con barajadas FIJAS: sin ruido entre fusiones del mismo texto.)"]
    for sec in ("B", "A"):
        rep += tabla(f"Voynich {sec}", voynich(sec)[:20000], FUS, rng); print(rep[-1], flush=True)
        rep += parejas(sec, rng); print("\n".join(rep[-3:]), flush=True)
    for lang in ("la", "it"):
        ws = (ROOT / "data/lang" / lang / "corpus.txt").read_text().split()[:20000]
        rep += tabla(f"{lang} (letras reales unidas: debe bajar)", ws, REAL, rng)
        rn = ruido(ws, rng)
        rep += tabla(f"{lang} con ruido e/i artificial (deshacerlo debe subir)", rn,
                     {"e+ -> e": FUS["e+ -> e"], "i+ -> i": FUS["i+ -> i"], "ambas": lambda w: re.sub("i+", "i", re.sub("e+", "e", w))}, rng)
    (ROOT / "results/fusiones.md").write_text("\n".join(rep) + "\n"); print("\n".join(rep))


if __name__ == "__main__":
    main()
