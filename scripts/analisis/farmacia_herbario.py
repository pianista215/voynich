"""E126a · ¿Las etiquetas de los botes y plantas de FARMACIA repiten palabras de UNA página del herbario? (idea de imagen, usuario 2026-12-30)
Si la etiqueta de una planta pequeña de farmacia es su nombre y la misma planta está dibujada en el herbario, la etiqueta debería salir en el texto de ESA
página (y en pocas más). Cuenta: etiquetas de farmacia (≥ 4 glifos) presentes en el herbario, y "específicas" (en ≤ 2 páginas y ≤ 4 veces en todo el MS),
frente a palabras de los párrafos de farmacia del mismo largo (200 sorteos). Uso: .venv/bin/python scripts/analisis/farmacia_herbario.py
"""
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from voynich.search import pages  # noqa: E402


def words(s):
    return [w for w in re.split(r"[.,]", s) if re.fullmatch("[a-z]+", w)]


def main():
    P = pages()
    pharma = [k for k, p in P.items() if p.illustration == "P"]
    herb = [k for k, p in P.items() if p.illustration == "H"]
    lab = [(k, w) for k in pharma for t, l in P[k].items if t == "L" for w in words(l) if len(w) >= 4]
    allc = Counter(w for p in P.values() for t, l in p.items for w in words(l))
    vocab_h = defaultdict(set)
    for k in herb:
        for t, l in P[k].items:
            for w in words(l):
                vocab_h[w].add(k)
    ex = [(k, w, allc[w], sorted(vocab_h[w])) for k, w in lab if w in vocab_h]
    esp = [e for e in ex if len(e[3]) <= 2 and e[2] <= 4]
    rng = np.random.default_rng(0)
    porlen = defaultdict(list)
    for k in pharma:
        for t, l in P[k].items:
            if t == "P":
                for w in words(l):
                    if len(w) >= 4:
                        porlen[len(w)].append(w)
    res = []
    for _ in range(200):
        n_ex = n_esp = 0
        for k, w in lab:
            c = porlen[len(w)][rng.integers(len(porlen[len(w)]))] if porlen[len(w)] else w
            s = vocab_h.get(c, set())
            n_ex += bool(s)
            n_esp += bool(s) and len(s) <= 2 and allc[c] <= 4
        res.append((n_ex, n_esp))
    a = np.array(res)
    print(f"etiquetas de farmacia (>=4 glifos): {len(lab)}; en el herbario: {len(ex)} (control {a[:, 0].mean():.1f} ± {a[:, 0].std():.1f}); "
          f"específicas: {len(esp)} (control {a[:, 1].mean():.1f} ± {a[:, 1].std():.1f})")
    for e in esp:
        print("  ", e)


if __name__ == "__main__":
    main()
