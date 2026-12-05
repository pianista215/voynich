"""Ley de Zipf por familia de cifrado (2026-12-05). Reproducir:
   .venv/bin/python -I scripts/analisis/zipf_familias.py
Pendiente de la recta log(frecuencia) ~ log(rango) en los rangos 1-500 (Zipf ideal ≈ -1),
% de palabras que aparecen una sola vez (hapax) y % que acaparan las 10 más frecuentes."""
import math
import sys
from collections import Counter

import numpy as np

sys.path.insert(0, ".")
from voynich import langmodel as L  # noqa: E402
from voynich.search import pages  # noqa: E402

rng = np.random.default_rng(0)
A = L.ALPHABET


def zipf(words):
    c = np.array(sorted(Counter(words).values(), reverse=True), dtype=float)
    r = np.arange(1, len(c) + 1)
    m = min(500, len(c))
    slope = np.polyfit(np.log(r[:m]), np.log(c[:m]), 1)[0]
    return slope, (c == 1).sum() / len(c), c[:10].sum() / c.sum(), len(c)


lat = open("data/lang/la/corpus.txt").read().split()[50000:88000]
ids = [[int(x) for x in L.to_ids(w)] for w in lat]
rows = [("latín en claro", lat)]
key = rng.permutation(24)
rows.append(("sustitución simple", ["".join(A[key[x]] for x in w) for w in ids]))
# verboso: cada letra -> grupo fijo de 1-3 glifos (conserva la identidad de cada palabra)
codes = {l: "".join(rng.choice(list("abcdefghiklmnopq"), rng.choice([1, 2, 2, 3]))) for l in range(24)}
rows.append(("verboso (letra -> grupo fijo)", ["".join(codes[x] for x in w) for w in ids]))
# posición dentro de la palabra (word:free): conserva la identidad de la palabra
sh = rng.integers(0, 24, 8)
rows.append(("desplazamiento por posición en la palabra", ["".join(A[(x + sh[min(i, 7)]) % 24] for i, x in enumerate(w)) for w in ids]))
pos, out = 0, []
for w in ids:  # César progresivo en el texto: la misma palabra cambia en cada aparición
    out.append("".join(A[(x + pos + i) % 24] for i, x in enumerate(w))); pos += len(w)
rows.append(("César progresivo en el texto", out))
k = rng.integers(0, 24, 5); pos, out = 0, []
for w in ids:
    out.append("".join(A[(x + k[(pos + i) % 5]) % 24] for i, x in enumerate(w))); pos += len(w)
rows.append(("Vigenère periodo 5", out))
# palabra -> homófonos: cada aparición de una palabra frecuente elige una de 4 variantes
rows.append(("homófonos por palabra (4 variantes)", [w + "_" + str(rng.integers(4)) if len(w) <= 3 else w for w in lat]))
P = pages()
voy = [w.replace("?", "") for p in P.values() for w in p.text_spaced.split() if w.replace("?", "")]
eva = "".join(voy)
freq = Counter(eva); letters = list(freq); pr = np.array([freq[c] for c in letters], float); pr /= pr.sum()
p_space = len(voy) / (len(eva) + len(voy))
s = rng.choice(letters + [" "], size=len(eva) + len(voy), p=np.append(pr * (1 - p_space), p_space))
rows.append(("mono escribiendo (letras al azar + espacios)", [w for w in "".join(s).split() if w]))
rows.append(("VOYNICH (palabras con sus espacios)", voy))
print(f"| texto | pendiente Zipf | hapax % | top-10 % | tipos |\n|---|---|---|---|---|")
for name, ws in rows:
    sl, hp, t10, nt = zipf(ws)
    print(f"| {name} | {sl:.2f} | {hp*100:.0f} | {t10*100:.0f} | {nt} |")
