"""Hipótesis de los ANILLOS (idea del usuario, 2026-12-06): disco tipo César que gira un paso por
cada palabra; hasta 4 anillos. Prueba estadística barata ANTES de buscar claves en la GPU.

Modelo simulado (sobre latín y castellano s. XV en claro, mismas longitudes que una página):
  anillo exterior = glifos (orden mezclado σ), interior = letras (+ espacio en la variante "sp").
  La palabra j se cifra con el anillo r = j mod n (n = 1..4 anillos), girado k·j pasos.
  Interior ORDENADO (abc...) o MEZCLADO. Variante "homo": cada letra tiene 1-2 grafías
  ("derivaciones elegantes" de un mismo símbolo).
Métricas por palabra cifrada (las mismas en el Voynich y en las lenguas en claro):
  rep1  % de palabras idénticas a la anterior ("qokeedy qokeedy")
  rep≤5 % de palabras repetidas en las 5 anteriores
  top10 % del texto que ocupan las 10 palabras más frecuentes
  TTR   tipos / palabras (riqueza de vocabulario)
  kas   Kasiski por palabras: de las repeticiones exactas a distancia ≤ 200, % a distancia múltiplo
        de 25 (el periodo del anillo). En un cifrado de anillos debería dispararse; en una
        lengua o en el Voynich, ≈ 4 % (1/25).
Reproducir: .venv/bin/python -I scripts/analisis/anillos.py  -> results/anillos.md
"""
import sys
from collections import Counter

import numpy as np

sys.path.insert(0, ".")
from voynich import langmodel as L  # noqa: E402
from voynich.search import load_cfg, pages  # noqa: E402

rng = np.random.default_rng(7)
M = 24


def metrics(words):
    n = len(words)
    c = Counter(words)
    rep1 = sum(words[i] == words[i - 1] for i in range(1, n)) / (n - 1)
    rep5 = sum(words[i] in words[max(0, i - 5):i] for i in range(1, n)) / (n - 1)
    top10 = sum(v for _, v in c.most_common(10)) / n
    last, kas_all, kas25 = {}, 0, 0
    for i, w in enumerate(words):
        if w in last and i - last[w] <= 200:
            kas_all += 1
            kas25 += (i - last[w]) % 25 == 0
        last[w] = i
    return rep1, rep5, top10, len(c) / n, kas25 / max(kas_all, 1)


def ring_encrypt(words, nrings, ordered, homo, space):
    """Devuelve palabras cifradas (cadenas de 'glifos' = enteros) con n anillos que giran por palabra."""
    m = M + (1 if space else 0)
    sigma = rng.permutation(m)  # posición de cada glifo en el anillo exterior
    inner = [np.arange(m) if ordered else rng.permutation(m) for _ in range(nrings)]
    inv = [np.argsort(r) for r in inner]  # letra -> posición en el anillo interior r
    k = int(rng.choice([s for s in range(1, m) if np.gcd(s, m) == 1]))
    variants = rng.integers(1, 3, size=m) if homo else np.ones(m, dtype=int)
    glyph_of_pos = np.argsort(sigma)
    out = []
    toks = []
    for w in words:
        toks += [int(x) for x in L.to_ids(w)] + ([M] if space else [])
    if space:  # la página se corta en "palabras" del manuscrito de longitud parecida
        seg, j, i = [], 0, 0
        while i < len(toks):
            L_ = int(rng.integers(3, 8))
            seg.append(toks[i:i + L_]); i += L_
        units = seg
    else:
        units = [[int(x) for x in L.to_ids(w)] for w in words]
    for j, u in enumerate(units):
        r = j % nrings
        s = (k * j) % m
        enc = []
        for letter in u:
            p = (inv[r][letter] - s) % m  # posición exterior alineada con la letra
            g = glyph_of_pos[p]
            enc.append(f"{g}.{rng.integers(variants[g])}" if homo else str(g))
        out.append("-".join(enc))
    return out


def plain(lang, n):
    ws = open(f"data/lang/{lang}/corpus.txt").read().split()
    a = int(rng.integers(0, len(ws) - n))
    return ws[a:a + n]


lines = ["# Hipótesis de los anillos (César que gira por palabra, 1-4 anillos)", "",
         "Prueba barata antes de buscar claves: un anillo que gira con cada palabra cifra la MISMA palabra "
         "de forma distinta según su posición. Métricas por palabra (media de 6 muestras de 400 palabras; "
         "Voynich: páginas de exploración y `brutal` con ≥ 250 palabras).", "",
         "| texto | rep1 % | rep≤5 % | top10 % | TTR | Kasiski %·25 |", "|---|---|---|---|---|---|"]


def row(name, samples):
    m = np.mean([metrics(s) for s in samples], axis=0)
    lines.append(f"| {name} | {m[0]*100:.2f} | {m[1]*100:.1f} | {m[2]*100:.1f} | {m[3]:.2f} | {m[4]*100:.1f} |")
    return m


N = 400
P = load_cfg("pages")
folios = [p["folio"] for p in P["explore"]] + list(P.get("sosas_ampliadas", []))
folios = [f if isinstance(f, str) else f["folio"] for f in folios]
vw = []
for f in folios:
    ws = [w.replace("?", "") for w in pages()[f].text_spaced.split()]
    ws = [w for w in ws if w]
    if len(ws) >= 250:
        vw.append(ws)
vm = row(f"**Voynich** ({len(vw)} páginas)", vw)
for lang in ("la", "osp_xv", "la_rit"):
    row(f"{lang} en claro", [plain(lang, N) for _ in range(6)])
for lang in ("la", "osp_xv"):
    for n in (1, 2, 3, 4):
        for ordered in (True, False):
            for homo in (False, True):
                for space in (False, True):
                    tag = (f"{lang} · {n} anillo{'s' if n > 1 else ''} · interior "
                           f"{'ordenado' if ordered else 'mezclado'}{' · homo' if homo else ''}"
                           f"{' · espacio en el anillo' if space else ''}")
                    row(tag, [ring_encrypt(plain(lang, N), n, ordered, homo, space) for _ in range(6)])
lines += ["", "## Lectura", "",
          "- Una lengua en claro tiene repeticiones inmediatas raras (rep1 < 1 %) pero vocabulario concentrado "
          "(top10 25-35 %). El Voynich: rep1 alto y top10 bajo-medio.",
          "- Un anillo que gira por palabra **dispersa** cada palabra frecuente en hasta 24-25 formas: el top10 se "
          "hunde, el TTR sube y las repeticiones exactas desaparecen salvo a distancia múltiplo de 25 (Kasiski).",
          "- Si el Voynich fuera así, su rep1/rep≤5 deberían ser ≈ 0 y su Kasiski ≫ 4 %. Ver tabla."]
open("results/anillos.md", "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
