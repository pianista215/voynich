"""Objeción del usuario (2026-12-06): la Celestina es mucho más variada que un texto médico, una letanía
o un salmo. Repetimos la prueba de los anillos con los textos MÁS repetitivos disponibles:
  - latín ritual (letanías, exorcismos, bendiciones: fórmulas que se repiten sin parar)
  - el PROPIO VOYNICH tratado como texto en claro (lo más repetitivo que podemos poner: si un anillo
    destruye incluso su repetición, ningún texto de partida puede dar el Voynich tras un anillo)
Métricas: idénticas / variante a 1 glifo entre las 5 anteriores, top10, TTR.
Reproducir: .venv/bin/python -I scripts/analisis/anillos_repetitivo.py"""
import sys
sys.path.insert(0, ".")
src = open("scripts/analisis/anillos_parecidas.py").read().split("P = load_cfg")[0]
exec(src)  # sim, ed1, rot_pairs + anillos.py
import numpy as np
from collections import Counter


def top_ttr(seqs):
    w = ["-".join(map(str, s)) for s in seqs]
    c = Counter(w)
    return 100 * sum(v for _, v in c.most_common(10)) / len(w), len(c) / len(w)


def ring_ids(units, nrings, ordered, m=M):
    sigma = rng.permutation(m)
    inner = [np.arange(m) if ordered else rng.permutation(m) for _ in range(nrings)]
    inv = [np.argsort(r) for r in inner]
    k = int(rng.choice([s for s in range(1, m) if np.gcd(s, m) == 1]))
    g_of = np.argsort(sigma)
    return [[int(g_of[(inv[j % nrings][x] - k * j) % m]) for x in u] for j, u in enumerate(units)]


def report(name, units_list):
    r = np.mean([sim(None, u) for u in units_list], axis=0)
    t = np.mean([top_ttr(u) for u in units_list], axis=0)
    print(f"| {name} | {r[0]:.2f} | {r[1]:.2f} | {t[0]:.1f} | {t[1]:.2f} |")


P = load_cfg("pages")
fol = [p["folio"] for p in P["explore"]] + P["sosas_ampliadas"]
V = [[w for w in pages()[f].text_spaced.split() if "?" not in w] for f in fol]
V = [v for v in V if len(v) >= 250]
eva = sorted({ch for v in V for w in v for ch in w})
assert len(eva) <= M, eva
Vu = [[[eva.index(ch) for ch in w] for w in v] for v in V]
print("| texto | idénticas % | variante 1 glifo % | top10 % | TTR |")
print("|---|---|---|---|---|")
report("**Voynich** (tal cual)", Vu)
rit = [[[int(x) for x in L.to_ids(w)] for w in plain("la_rit", 400)] for _ in range(8)]
report("latín ritual en claro", rit)
for n in (1, 2, 4):
    for ordered in (True, False):
        o = "ordenado" if ordered else "mezclado"
        report(f"latín ritual · {n} anillo(s) · {o}", [ring_ids(u, n, ordered) for u in rit])
for n in (1, 2, 4):
    for ordered in (True, False):
        o = "ordenado" if ordered else "mezclado"
        report(f"Voynich COMO CLARO · {n} anillo(s) · {o}", [ring_ids(u, n, ordered) for u in Vu])
