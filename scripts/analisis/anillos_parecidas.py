"""¿Pueden salir palabras PARECIDAS (a 1 glifo) o idénticas por casualidad, porque dos palabras del
claro "encajen" tras girar el anillo 1-3 pasos? Mide en Voynich, lenguas y cifrados de anillos:
  ident  % palabras idénticas a alguna de las 5 anteriores
  var1   % palabras con una variante a 1 glifo (sustitución, inserción o borrado) en las 5 anteriores
  rot    en el CLARO: % de pares de palabras a distancia d<=5 que son rotación exacta una de otra por
         k·d pasos (las coincidencias que el giro convertiría en palabras idénticas)
Reproducir: .venv/bin/python -I scripts/analisis/anillos_parecidas.py"""
import sys
sys.path.insert(0, ".")
src = open("scripts/analisis/anillos.py").read().split("lines = [")[0]
exec(src)  # metrics, ring_encrypt, plain, rng, M, L, pages, load_cfg


def ed1(a, b):
    if a == b or abs(len(a) - len(b)) > 1:
        return False
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b)) == 1
    if len(a) > len(b):
        a, b = b, a
    return any(b[:i] + b[i + 1:] == a for i in range(len(b)))


def sim(words, seqs=None):
    seqs = seqs or [list(w) for w in words]
    n = len(seqs); ident = var1 = 0
    for i in range(1, n):
        prev = seqs[max(0, i - 5):i]
        ident += any(seqs[i] == p for p in prev)
        var1 += any(ed1(seqs[i], p) for p in prev)
    return 100 * ident / (n - 1), 100 * var1 / (n - 1)


def rot_pairs(words, k):
    ids = [[int(x) for x in L.to_ids(w)] for w in words]
    hit = tot = 0
    for i in range(len(ids)):
        for d in range(1, 6):
            j = i + d
            if j >= len(ids):
                break
            tot += 1
            a, b = ids[i], ids[j]
            if len(a) == len(b) and a != b and all((y - x) % M == (k * d) % M for x, y in zip(a, b)):
                hit += 1
    return 100 * hit / tot


P = load_cfg("pages")
fol = [p["folio"] for p in P["explore"]] + P["sosas_ampliadas"]
V = [[w for w in pages()[f].text_spaced.split() if "?" not in w] for f in fol]
V = [v for v in V if len(v) >= 250]
import numpy as np
r = np.mean([sim(v) for v in V], axis=0)
print(f"Voynich ({len(V)} págs)        idénticas {r[0]:5.2f} %   variante a 1 glifo {r[1]:5.2f} %")
for lang in ("la", "osp_xv"):
    ps = [plain(lang, 400) for _ in range(6)]
    r = np.mean([sim(p) for p in ps], axis=0)
    rp = np.mean([rot_pairs(p, k) for p in ps for k in (1, 3, 7)])
    print(f"{lang:7s} en claro          idénticas {r[0]:5.2f} %   variante a 1 glifo {r[1]:5.2f} %   "
          f"pares 'rotación exacta' en el claro {rp:.4f} %")
    for n in (1, 2, 4):
        for ordered in (True, False):
            cs = [ring_encrypt(p, n, ordered, False, False) for p in ps]
            r = np.mean([sim(None, [c.split("-") for c in cw]) for cw in cs], axis=0)
            print(f"{lang:7s} {n} anillo(s) {'ord' if ordered else 'mez'}   idénticas {r[0]:5.2f} %   "
                  f"variante a 1 glifo {r[1]:5.2f} %")
