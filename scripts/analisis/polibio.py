"""¿Cuadrado de Polibio / cifrado de PARES (cada letra = 2 glifos)? Prueba estadística (2026-12-06).
  1) paridad: si cada letra son 2 glifos y los espacios son reales, las palabras tendrían longitud PAR
  2) pares: agrupando de 2 en 2 (dentro de palabra o en el texto continuo, desfase 0/1), ¿cuántos tipos
     salen y qué estadística tienen? (lengua: ~22-24 letras, h1 ≈ 4,0-4,2 bits; huella pum d12/d23)
Comparado con latín cifrado DE VERDAD con Polibio (cada letra -> par fila/columna).
Reproducir: .venv/bin/python -I scripts/analisis/polibio.py  -> results/polibio.md"""
import sys
from collections import Counter
sys.path.insert(0, ".")
import numpy as np
from voynich.search import pages, load_cfg
from voynich.tokenize import tokenize
from voynich.pum import fingerprint, targets, distance
from voynich import langmodel as L

P = load_cfg("pages")
fol = [p["folio"] for p in P["explore"]] + P["sosas_ampliadas"]
out = ["# ¿Cuadrado de Polibio (cada letra = 2 glifos)?", ""]


def h1(toks):
    c = np.array(list(Counter(toks).values()), float); c /= c.sum()
    return float(-(c * np.log2(c)).sum())


def pairs_stats(seq_words, offset, within):
    toks = []
    if within:
        for w in seq_words:
            toks += ["".join(w[i:i + 2]) for i in range(0, len(w) - 1, 2)]
    else:
        s = [g for w in seq_words for g in w][offset:]
        toks = ["".join(s[i:i + 2]) for i in range(0, len(s) - 1, 2)]
    c = Counter(toks)
    ids = np.array([sorted(c).index(t) for t in toks])
    fp = fingerprint(ids)
    top = sum(v for _, v in c.most_common(25)) / len(toks)
    return len(c), h1(toks), top, distance(fp, targets(len(ids))), fp[1], fp[2]


out += ["| texto | esquema | palabras de long. par % | tipos de par | h1 pares | % texto en los 25 pares más frecuentes | D (huella; menor = más lengua) |",
        "|---|---|---|---|---|---|---|"]
for scheme in ("eva", "glyph"):
    W = []
    for f in fol:
        for w in pages()[f].text_spaced.split():
            if "?" not in w:
                W.append(tokenize(w, scheme))
    par = 100 * np.mean([len(w) % 2 == 0 for w in W])
    for within, off in ((True, 0), (False, 0), (False, 1)):
        n, h, top, D, d12, d23 = pairs_stats(W, off, within)
        tag = "dentro de palabra" if within else f"continuo, desfase {off}"
        out.append(f"| Voynich ({len(fol)} págs) | {scheme} · {tag} | {par:.0f} | {n} | {h:.2f} | {100*top:.0f} | {D:.3f} |")
# referencia: latín cifrado con Polibio (fila/columna con símbolos distintos)
rng = np.random.default_rng(0)
_all = open("data/lang/la/corpus.txt").read().split()
lat = _all[len(_all) // 2:len(_all) // 2 + 4000]
rows_s, cols_s = list("ABCDE"), list("vwxyz")
sq = rng.permutation(24)
code = {int(l): rows_s[int(sq[l]) // 5] + cols_s[int(sq[l]) % 5] for l in range(24)}
Wl = [list("".join(code[int(x)] for x in L.to_ids(w))) for w in lat]
par = 100 * np.mean([len(w) % 2 == 0 for w in Wl])
n, h, top, D, d12, d23 = pairs_stats(Wl, 0, True)
out.append(f"| latín con Polibio | dentro de palabra | {par:.0f} | {n} | {h:.2f} | {100*top:.0f} | {D:.3f} |")
n, h, top, D, d12, d23 = pairs_stats(Wl, 1, False)
out.append(f"| latín con Polibio | continuo, desfase MAL (1) | {par:.0f} | {n} | {h:.2f} | {100*top:.0f} | {D:.3f} |")
Wp = [list(w) for w in lat]
out.append(f"| latín en claro (letras) | — | — | {len(set(''.join(lat)))} | {h1(list(''.join(lat))):.2f} | — | — |")
open("results/polibio.md", "w").write("\n".join(out) + "\n")
print("\n".join(out))
