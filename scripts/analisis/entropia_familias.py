import sys, math, numpy as np
from collections import Counter
sys.path.insert(0, '.')
from voynich import langmodel as L
from voynich.search import pages
from voynich.tokenize import tokenize

def ent(seq):
    c = Counter(seq); n = len(seq)
    h1 = -sum(v/n*math.log2(v/n) for v in c.values())
    b = Counter(zip(seq, seq[1:]))
    h12 = -sum(v/(n-1)*math.log2(v/(n-1)) for v in b.values())
    return h1, h12 - h1, len(c)

rng = np.random.default_rng(0)
lat = L.to_ids(open('data/lang/la/corpus.txt').read().replace(' ', '')[200000:260000]).astype(int)
N = len(lat)
rows = []
rows.append(("latín en claro", lat))
key = rng.permutation(24); rows.append(("sustitución simple (César, mono...)", key[lat]))
w = 7; perm = rng.permutation(w); n2 = N - N % w
rows.append(("transposición columnar (clave de 7)", lat[:n2].reshape(-1, w)[:, perm].T.reshape(-1)))
k = rng.integers(0, 24, 5); rows.append(("Vigenère periodo 5", (lat + k[np.arange(N) % 5]) % 24))
rows.append(("César progresivo (tu idea, K=1)", (lat + np.arange(N)) % 24))
ak = np.empty(N, int); prev = 3
for i, p in enumerate(lat):
    ak[i] = (p + prev) % 24; prev = p
rows.append(("autoclave (letra anterior)", ak))
# Polybius 5x5: cada letra -> dos símbolos (fila, columna) de un alfabeto de 5
sq = rng.permutation(25)[:24]
rows.append(("Polybius 5x5 (letra -> 2 símbolos)", np.stack([sq[lat] // 5, 5 + sq[lat] % 5], 1).reshape(-1)))
# verboso con prefijos/sufijos fijos: letra -> grupo de 1-3 glifos de un alfabeto de ~20
codes = {}
glyphs = list(range(20))
for l in range(24):
    ln = rng.choice([1, 2, 2, 3])
    codes[l] = [int(x) for x in rng.choice(glyphs, ln)]
rows.append(("verboso (letra -> grupo fijo de 1-3 glifos)", [g for l in lat for g in codes[l]]))
# Voynich
P = pages()
eva = "".join(p.text_continuous.replace("?", "") for p in P.values())
rows.append(("VOYNICH (EVA, letra a letra)", list(eva)))
rows.append(("VOYNICH (glifos reales: ch, sh, cth...)", tokenize(eva, "glyph")))
print(f"{'texto':45} {'h1':>5} {'h2':>5} {'h1-h2':>6} {'símbolos':>8}")
for name, s in rows:
    h1, h2, k = ent(list(s))
    print(f"{name:45} {h1:5.2f} {h2:5.2f} {h1-h2:6.2f} {k:8d}")
