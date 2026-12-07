"""B. ¿Las variantes a un glifo son grafías de la MISMA palabra? (2026-12-07, a partir de la idea del usuario
de las "derivaciones elegantes" y de la autocopia E12).

Se agrupa cada palabra con su vecina a distancia 1 (sustitución, inserción o borrado de un glifo) mucho
más frecuente (≥ 3×), sin cadenas: cada familia = una palabra "cabeza" + sus variantes raras. Se reescribe
el texto con la cabeza de cada familia y se miden las estadísticas de palabra antes y después. Mismo
procedimiento en las lenguas (allí agrupa sobre todo flexiones: dominus/domini).
Si el Voynich fuera "una lengua con variantes gráficas", al agrupar debería acercarse a una lengua MÁS de lo
que se acerca una lengua al agruparla.
Métricas: top10 (% del texto en las 10 palabras más frecuentes), TTR (tipos/palabras), Zipf (pendiente en
rangos 1-300) y rep≤5 (% de palabras repetidas en las 5 anteriores). Muestras de 8000 palabras.
Reproducir: nice .venv/bin/python -I scripts/analisis/familias.py  -> results/familias.md
"""
import sys
from collections import Counter

import numpy as np

sys.path.insert(0, ".")
from voynich.search import pages  # noqa: E402


def neighbors(w):
    alpha = set("abcdefghijklmnopqrstuvwxyz")
    for i in range(len(w)):
        yield w[:i] + w[i + 1:]
        for c in alpha:
            if c != w[i]:
                yield w[:i] + c + w[i + 1:]
    for i in range(len(w) + 1):
        for c in alpha:
            yield w[:i] + c + w[i:]


def families(words, ratio=3.0):
    c = Counter(words)
    head = {}
    for w, n in c.items():
        best = None
        for v in neighbors(w):
            if v in c and c[v] >= ratio * n and (best is None or c[v] > c[best]):
                best = v
        head[w] = best or w
    return [head[w] for w in words], len(set(head.values())), len(c)


def stats(words):
    c = Counter(words)
    f = np.array(sorted(c.values(), reverse=True), float)
    m = min(300, len(f))
    slope = np.polyfit(np.log(np.arange(1, m + 1)), np.log(f[:m]), 1)[0]
    rep5 = np.mean([words[i] in words[max(0, i - 5):i] for i in range(1, len(words))])
    return 100 * f[:10].sum() / f.sum(), len(c) / len(words), slope, 100 * rep5


def row(name, words):
    a = stats(words)
    fam, nf, nt = families(words)
    b = stats(fam)
    return (f"| {name} | {nt}→{nf} ({100*(1-nf/nt):.0f} %) | {a[0]:.1f} → **{b[0]:.1f}** | {a[1]:.2f} → **{b[1]:.2f}** | "
            f"{a[2]:.2f} → {b[2]:.2f} | {a[3]:.1f} → {b[3]:.1f} |")


out = ["# ¿Variantes a un glifo = la misma palabra?", "",
       "Cada palabra se une a su vecina a 1 glifo/letra ≥ 3× más frecuente. `tipos` = tipos de palabra antes→después "
       "(% fusionado). Lengua típica (sin agrupar): top10 25-35 %, TTR 0,25-0,35 en 8000 palabras, Zipf ≈ −1.", "",
       "| texto (8000 palabras) | tipos | top10 % | TTR | Zipf | rep≤5 % |", "|---|---|---|---|---|---|"]
for sec in ("A", "B"):
    ws = []
    for p in pages().values():
        if p.currier == sec and p.illustration != "combo":
            ws += [w for w in p.text_spaced.split() if "?" not in w]
    out.append(row(f"Voynich Currier {sec}", ws[:8000]))
for lang in ("la", "la_rit", "osp_xv", "it", "fr", "gmh", "enm", "ca"):
    ws = open(f"data/lang/{lang}/corpus.txt").read().split()
    out.append(row(lang, ws[len(ws) // 3: len(ws) // 3 + 8000]))
open("results/familias.md", "w").write("\n".join(out) + "\n")
print("\n".join(out))

# ---- control: texto sintético con las MISMAS transiciones glifo→glifo (incluido el espacio) que el Voynich
out += ["", "### Control: texto sintético Markov-1 (mismas transiciones glifo→glifo y longitudes que el Voynich)", "",
        "| texto (8000 palabras) | tipos | top10 % | TTR | Zipf | rep≤5 % |", "|---|---|---|---|---|---|"]
for sec in ("A", "B"):
    ws = []
    for p in pages().values():
        if p.currier == sec and p.illustration != "combo":
            ws += [w for w in p.text_spaced.split() if "?" not in w]
    s = " ".join(ws[:8000])
    syms = sorted(set(s))
    idx = {ch: i for i, ch in enumerate(syms)}
    T = np.zeros((len(syms), len(syms)))
    for a, b in zip(s, s[1:]):
        T[idx[a], idx[b]] += 1
    T /= T.sum(1, keepdims=True)
    for order in (1, 2):
        rng2 = np.random.default_rng(order)
        if order == 1:
            cur, gen = idx[s[0]], []
            for _ in range(len(s)):
                gen.append(syms[cur]); cur = rng2.choice(len(syms), p=T[cur])
        else:  # Markov-2: contexto de dos glifos
            from collections import defaultdict
            nxt = defaultdict(list)
            for i in range(len(s) - 2):
                nxt[s[i:i + 2]].append(s[i + 2])
            gen = list(s[:2])
            for _ in range(len(s)):
                opts = nxt.get("".join(gen[-2:])) or list(s)
                gen.append(opts[rng2.integers(len(opts))])
        sw = [w for w in "".join(gen).split() if w][:8000]
        out.append(row(f"sintético Markov-{order} de Voynich {sec}", sw))
open("results/familias.md", "w").write("\n".join(out) + "\n")
print("\n".join(out[-8:]))
