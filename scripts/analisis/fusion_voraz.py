"""E69c · Fusión voraz de glifos: unir en cada paso la pareja de símbolos (glifos, tokenización `glyph`) que más aumenta la
información mutua entre palabras consecutivas, hasta que ninguna la aumente. Controles: latín con homófonos artificiales
(cada una de 6 letras partida en 2 variantes al azar: el método debe unir justo esas) y latín limpio (cuánto se gana por
elegir siempre lo mejor sin que haya nada). -> results/fusion_voraz.md
"""
import itertools
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/analisis"))
from palabras import mi, voynich  # noqa: E402
from voynich.tokenize import tokenize  # noqa: E402


def voraz(W, rng, minfreq=200, pasos=15):
    """W: lista de palabras como tuplas de símbolos. Devuelve la lista de pasos (unión, MI, tipos)."""
    from collections import Counter
    f = Counter(s for w in W for s in w); S = [s for s, c in f.items() if c >= minfreq]
    rep = {s: s for s in f}
    def texto(): return ["".join(rep[s] + "|" for s in w) for w in W]
    base = mi(texto(), rng); out = [("—", base, len(set(texto())))]
    for _ in range(pasos):
        clases = sorted({rep[s] for s in S}); best = None
        for a, b in itertools.combinations(clases, 2):
            old = dict(rep)
            for s in rep:
                if rep[s] == b: rep[s] = a
            m = mi(texto(), rng); rep.clear(); rep.update(old)
            if best is None or m > best[0]: best = (m, a, b)
        if best[0] <= out[-1][1] + 0.002:
            break
        for s in rep:
            if rep[s] == best[2]: rep[s] = best[1]
        out.append((f"{best[1]} = {best[2]}", best[0], len(set(texto()))))
        print(out[-1], flush=True)
    return out


def main():
    rng = np.random.default_rng(72); rep = ["# E69c · Fusión voraz de glifos (información mutua entre palabras consecutivas)\n"]
    casos = []
    for sec in ("B", "A"):
        casos.append((f"Voynich {sec}", [tuple(tokenize(w, "glyph")) for w in voynich(sec)[:20000]]))
    la = (ROOT / "data/lang/la/corpus.txt").read_text().split()[:20000]
    casos.append(("latín limpio (control: lo que se gana sin haber nada)", [tuple(w) for w in la]))
    hom = rng.choice(list("aeiostnrum"), 6, replace=False)
    casos.append((f"latín con homófonos artificiales en {' '.join(sorted(hom))} (control: debe unir X = X')",
                   [tuple(c + "'" if c in hom and rng.random() < .5 else c for c in w) for w in la]))
    for nom, W in casos:
        print("==", nom, flush=True)
        r = voraz(W, rng)
        rep += [f"\n## {nom}\n", "| paso | unión | MI (bits) | tipos |", "|---|---|---|---|"]
        rep += [f"| {i} | {u} | {m:.3f} | {t} |" for i, (u, m, t) in enumerate(r)]
    (ROOT / "results/fusion_voraz.md").write_text("\n".join(rep) + "\n"); print("\n".join(rep))


if __name__ == "__main__":
    main()
