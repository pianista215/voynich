"""E88 (usuario, 2026-12-20): ¿encaja alguna fórmula de arranque de la época (config/formulas_arranque.yaml) en algún comienzo de párrafo?
-> results/arranques.md. Encaje por ESTRUCTURA, sin clave: los signos repetidos del Voynich deben caer donde se repiten las letras de la fórmula.
- mono: un signo = una letra y al revés. - homo: un signo = siempre la misma letra (una letra puede tener varios signos); es más laxo.
Se prueban todos los comienzos de párrafo (el orden de páginas no cuenta). Azar: las demás líneas de los párrafos, mismas fórmulas.
«fuerza» = nº de repeticiones que la fórmula obliga y se cumplen (sin ellas, encajar no dice nada)."""
import re
import sys
import unicodedata
from collections import defaultdict
from pathlib import Path
import numpy as np
import yaml
ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT))
from voynich import ocultos as oc  # noqa: E402
from voynich.tokenize import tokenize  # noqa: E402
rng = np.random.default_rng(0)
def norma(s):
    s = unicodedata.normalize("NFD", s.lower().replace("ç", "c")); return re.sub("[^a-z]", "", s).replace("j", "i").replace("v", "u")
def encaja(g, f, modo):
    """Fuerza del encaje completo, o -1."""
    if len(g) < len(f): return -1
    a, b, n = {}, {}, 0
    for x, y in zip(g, f):
        if x in a:
            if a[x] != y: return -1
            n += 1
        elif modo == "mono" and y in b: return -1
        a[x] = y; b[y] = x
    return n
def signos(L, esq, quita, sent):
    o = []
    for l in L:
        l = l[:14]
        if not l: continue
        k = next((i for i, w in enumerate(l) if "?" in w), len(l)); g = []
        for i, w in enumerate(l[:k]):
            t = tokenize(w, esq)
            if i == 0 and quita and t and t[0] in "ptkf": t = t[1:]
            g += t[::-1] if sent == "wordrev" else t
        o.append((g, l))
    return o
F = [(l, s, norma(s)) for l, v in yaml.safe_load(open(ROOT / "config/formulas_arranque.yaml")).items() for s in v]
if __name__ == "__main__":
    P = [p for s in "AB" for pg in oc.texto(s) for p in pg]; ini = [p[0] for p in P if p]; resto = [p[i] + (p[i + 1] if i + 1 < len(p) else []) for p in P for i in range(1, len(p))]; ini = [p[0] + (p[1] if len(p) > 1 else []) for p in P if p]
    # control: cada fórmula cifrada y puesta en un comienzo falso debe encajar siempre; con homófonos, en 'homo'
    sym = [chr(200 + i) for i in range(72)]; cm = ch = 0
    for _, _, f in F:
        p = rng.permutation(72); m = [sym[p[ord(c) - 97]] for c in f]; h = [sym[p[ord(c) - 97 + 26 * int(rng.integers(2))]] for c in f]; cm += encaja(m, f, "mono") >= 0; ch += encaja(h, f, "homo") >= 0
    o = ["# E88 · Fórmulas de arranque contra todos los comienzos de párrafo", "", f"{len(F)} fórmulas en 7 lenguas; {len(ini)} comienzos de párrafo; referencia: {len(resto)} líneas que no son comienzo.", f"Control (fórmulas cifradas por nosotros): {cm}/{len(F)} con clave simple, {ch}/{len(F)} con homófonos.", "",
         "Fórmulas de 12 letras o más.", "", "| agrupación | letra alta | sentido | clave | encajes en comienzos | esperados según las otras líneas | p |", "|---|---|---|---|---|---|---|"]
    det = []; largo = defaultdict(lambda: [0, 0, 0])
    for esq in ("glyph", "glyph_i", "verbose"):
        for q in (False, True):
            for se in ("fwd", "wordrev"):
                A, R = signos(ini, esq, q, se), signos(resto, esq, False, se)
                for modo in ("mono", "homo"):
                    ka = np.zeros(len(A)); kr = np.zeros(len(R))
                    for l, s, f in F:
                        if len(f) < 12: continue
                        for X, K in ((A, ka), (R, kr)):
                            for i, (g, ws) in enumerate(X):
                                n = encaja(g, f, modo)
                                if n < 0: continue
                                K[i] += 1; b = largo[modo, min(len(f) // 4 * 4, 24)]; b[0 if X is A else 1] += 1
                                if X is A: det.append((len(f), n, modo, esq, q, se, l, s, " ".join(ws[:6])))
                    e = kr.mean() * len(A); z = np.array([rng.choice(kr, len(A)).sum() for _ in range(2000)]); pv = (1 + (z >= ka.sum()).sum()) / 2001
                    o.append(f"| {esq} | {'quitada' if q else 'puesta'} | {se} | {modo} | {ka.sum():.0f} | {e:.1f} | {pv:.3f} |"); print(o[-1], flush=True)
    r = len(resto) / len(ini); o += ["", "| clave | letras de la fórmula | encajes en comienzos | esperados |", "|---|---|---|---|"] + [f"| {m} | {n}{'+' if n == 24 else f'-{n+3}'} | {v[0]} | {v[1]/r:.1f} |" for (m, n), v in sorted(largo.items())]
    det.sort(key=lambda t: (-t[0], -t[1])); o += ["", "## Los encajes más largos", "", "| letras | fuerza | clave | agrupación | alta | sentido | lengua | fórmula | comienzo |", "|---|---|---|---|---|---|---|---|---|"] + [f"| {a} | {b} | {c} | {d} | {'quitada' if e else 'puesta'} | {f} | {g} | {h} | `{i}` |" for a, b, c, d, e, f, g, h, i in det[:40]]
    (ROOT / "results/arranques.md").write_text("\n".join(o) + "\n"); print("\n".join(o[-55:]))
