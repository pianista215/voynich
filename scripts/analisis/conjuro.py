"""¿Un texto de FÓRMULAS (letanías, exorcismos, bendiciones) reproduce las rarezas del Voynich?
(hipótesis del usuario del "conjuro", 2026-12-05). Reproducir:
   .venv/bin/python -I scripts/analisis/conjuro.py
Compara latín en prosa, latín ritual y Voynich (todo y por sección)."""
import math
import sys
from collections import Counter

import numpy as np

sys.path.insert(0, ".")
from voynich import langmodel as L  # noqa: E402
from voynich.search import pages  # noqa: E402
from voynich.selfcite import _near1, chop, profile  # noqa: E402


def ent(seq):
    c = Counter(seq); n = len(seq)
    h1 = -sum(v / n * math.log2(v / n) for v in c.values())
    b = Counter(zip(seq, seq[1:]))
    h12 = -sum(v / (n - 1) * math.log2(v / (n - 1)) for v in b.values())
    return h1, h1 - (h12 - h1)


def stats(words, name, wpl=7, lpp=24):
    rep = sum(a == b for a, b in zip(words, words[1:])) / (len(words) - 1)
    near = sum(_near1(a, b) for a, b in zip(words, words[1:])) / (len(words) - 1)
    c = Counter(words)
    hap = sum(1 for v in c.values() if v == 1) / len(c)
    h1, d12 = ent(list("".join(words)))
    pr = profile(chop(words, wpl, lpp))
    loc = np.mean([pr[k][1] for k in (-1, 1)]) / max(pr["lejos"][1], 1e-9)
    v1 = np.mean([pr[k][1] for k in (-1, 1)])
    return f"| {name} | {len(words)} | {rep*100:.2f} | {near*100:.1f} | {hap*100:.0f} | {d12:.2f} | {v1*100:.1f} | {loc:.2f} |"


prosa = open("data/lang/la/corpus.txt").read().split()
rit = L.normalize_words(open("data/raw/corpus/la_rit/ritual.txt").read())
voy = [w.replace("?", "") for p in pages().values() for w in p.text_spaced.split() if w.replace("?", "")]
n = min(len(rit), 20000)
print("| texto | palabras | misma palabra seguida % | variante a 1 letra seguida % | hapax % | h1-h2 letras | variante a 1 en línea vecina % | cerca/lejos |")
print("|---|---|---|---|---|---|---|---|")
print(stats(prosa[100000:100000 + n], "latín en prosa (Vulgata/Kempis)"))
print(stats(rit[:n], "latín RITUAL (letanías, exorcismos, bendiciones)"))
print(stats(voy[:n], "VOYNICH (primeras palabras)"))
print(stats(voy, "VOYNICH (todo)"))
