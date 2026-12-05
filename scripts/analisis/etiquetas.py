"""¿Las ETIQUETAS de las figuras aparecen en el texto de su propia página? (2026-12-05)
Reproducir: .venv/bin/python -I scripts/analisis/etiquetas.py

Si el texto habla de lo dibujado, el nombre de la etiqueta debería aparecer en el texto de su
página más que en el de otras páginas de la misma sección (con la misma longitud de texto).
Ojo: la autocopia (Timm & Schinner) también podría producirlo si las etiquetas se copiaron de
texto cercano; es una pista, no una prueba.
"""
import sys
from collections import defaultdict

import numpy as np

sys.path.insert(0, ".")
from voynich.search import pages  # noqa: E402
from voynich.selfcite import _near1  # noqa: E402

P = pages()
rng = np.random.default_rng(0)


def words(lines):
    return [w for l in lines for w in l.replace(",", ".").replace("?", "").split(".") if w]


data = {}
for f, p in P.items():
    labels = [w for t, l in p.items if t == "L" for w in words([l]) if len(w) >= 4]
    text = words([l for t, l in p.items if t in "PCR"])
    if text:
        data[f] = {"labels": labels, "text": text, "sec": p.illustration, "cur": p.currier}

rows = []
res = defaultdict(lambda: [0, 0, 0, 0, 0])  # n, propia exacta, otras exacta, propia var1, otras var1
for f, d in data.items():
    if not d["labels"]:
        continue
    peers = [g for g, e in data.items() if g != f and e["sec"] == d["sec"] and e["cur"] == d["cur"]]
    if len(peers) < 3:
        continue
    own = set(d["text"])
    for w in d["labels"]:
        r = res[d["sec"]]
        r[0] += 1
        r[1] += w in own
        r[3] += (w not in own) and any(_near1(w, u) for u in own)
        # misma longitud de texto: recortar/igualar páginas comparadas al tamaño de la propia
        ex, v1 = [], []
        for g in rng.choice(peers, min(10, len(peers)), replace=False):
            t = data[g]["text"]
            if len(t) > len(d["text"]):
                st = rng.integers(0, len(t) - len(d["text"]) + 1)
                t = t[st:st + len(d["text"])]
            s = set(t)
            ex.append(w in s)
            v1.append((w not in s) and any(_near1(w, u) for u in s))
        r[2] += np.mean(ex)
        r[4] += np.mean(v1)

names = {"H": "herbario", "A": "astronomía", "Z": "zodiaco", "B": "biológica", "C": "cosmológica",
         "P": "farmacéutica", "S": "estrellas/recetas", "T": "solo texto"}
print("| sección | etiquetas (≥4 glifos) | en el texto de SU página | en otras páginas (misma sección y longitud) | razón | variante a 1 glifo: propia / otras |")
print("|---|---|---|---|---|---|")
tot = np.zeros(5)
for sec, r in sorted(res.items(), key=lambda kv: -kv[1][0]):
    n = r[0]
    tot += r
    print(f"| {names.get(sec, sec)} | {n} | {r[1]/n*100:.1f} % | {r[2]/n*100:.1f} % | "
          f"{(r[1]/max(r[2],1e-9)):.1f}× | {r[3]/n*100:.1f} % / {r[4]/n*100:.1f} % |")
n = tot[0]
print(f"| **total** | {int(n)} | {tot[1]/n*100:.1f} % | {tot[2]/n*100:.1f} % | {tot[1]/max(tot[2],1e-9):.1f}× | "
      f"{tot[3]/n*100:.1f} % / {tot[4]/n*100:.1f} % |")
