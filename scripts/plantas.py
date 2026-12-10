"""Ataque con NOMBRES DE PLANTAS en la primera palabra de cada página de herbario (E58; idea aprobada 2026-12-09).

Una clave homofónica única (glifo -> letra) que convierta el mayor número de primeras palabras en nombres (o principio de
nombre, >= 3 letras) de config/plantas.txt. Se compara con usar primeras palabras de párrafo de páginas SIN plantas
(recetas, baños, estrellas), con las mismas longitudes: también empiezan por letra alta. Control positivo: nombres cifrados. Uso: nice .venv/bin/python -W ignore scripts/plantas.py -> results/plantas_ataque.md
"""
import ctypes
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from voynich import langmodel  # noqa: E402
from voynich.ivtff import clean_line  # noqa: E402
from voynich.search import pages  # noqa: E402
from voynich.tokenize import tokenize  # noqa: E402

src = ROOT / "voynich/cpu/plantas.cpp"
so = ROOT / "state/build/plantas.so"
subprocess.run(["g++", "-O3", "-march=native", "-fPIC", "-shared", "-o", str(so), str(src)], check=True)
LIB = ctypes.CDLL(str(so))
LIB.plantas_sa.restype = ctypes.c_float
f, v, i = ctypes.c_float, ctypes.c_void_p, ctypes.c_int
LIB.plantas_sa.argtypes = [i, v, v, i, v, v, i, v, ctypes.c_long, f, f, ctypes.c_uint]
COLS = ["la", "es", "ca", "oc", "fr", "it", "gp", "enm", "gmh", "dum"]
rows = [[c.split() for c in ln.split("|")] for ln in (ROOT / "config/plantas.txt").read_text().splitlines()
        if ln.strip() and ln[0] != "#"]
NAMES = {c: sorted({"".join(langmodel.normalize_words(x)) for r in rows for x in r[k]}) for k, c in enumerate(COLS)}
rng = np.random.default_rng(0)


def flat(L):
    return np.array([x for w in L for x in w], np.int32), np.array(np.cumsum([0] + [len(w) for w in L]), np.int32)


def attack(words, names, iters=100_000, restarts=8):
    """words: listas de tokens. Devuelve (puntuación, {token: letra})."""
    voc = sorted({t for w in words for t in w})
    ix = {t: k for k, t in enumerate(voc)}
    W, wo = flat([[ix[t] for t in w] for w in words])
    M, mo = flat([list(langmodel.to_ids(x)) for x in names])

    def one(r):
        g = np.random.default_rng(r)
        key = g.integers(0, 24, len(voc)).astype(np.int32)
        s = LIB.plantas_sa(len(words), W.ctypes.data, wo.ctypes.data, len(voc), M.ctypes.data, mo.ctypes.data, len(names),
                           key.ctypes.data, iters, 12.0, 0.5, r + 1)
        return s, key
    with ThreadPoolExecutor(8) as ex:
        s, key = max(ex.map(one, range(restarts)), key=lambda x: x[0])
    return s, {t: langmodel.ALPHABET[key[k]] for t, k in ix.items()}


def dec(w, key):
    return "".join(key[t] for t in w)


out = ["# Ataque con nombres de plantas (primera palabra de cada página de herbario)", ""]
H = [p for p in pages().values() if p.illustration == "H"]
raw = [p.lines[0].replace(",", ".").split(".")[0] for p in H]
raw = [w for w in raw if re.fullmatch("[a-z]{3,}", w)]
body = []                                    # primera palabra de cada párrafo (<%>) fuera del herbario
for ln in (ROOT / "data/raw/voynich/ZL3b-n.txt").read_text(encoding="latin-1").splitlines():
    m = re.match(r"^<(f\w+)\.\d+,[^>]*>\s*<%>(.*)$", ln)
    if m and pages()[m[1]].illustration != "H":
        w = clean_line(m[2]).replace(",", ".").split(".")[0]
        if re.fullmatch("[a-z]{3,}", w):
            body.append(w)
VAR = {f"{sch}{'' if st else ' con letra alta'}{' espejo' if rv else ''}": (sch, st, rv)
       for sch in ("eva", "glyph") for st in (1,) for rv in (0, 1)}


def prep(ws, sch, st, rv):
    r = [tokenize(re.sub(r"^[ptkf](?=.)", "", w) if st else w, sch) for w in ws]
    return [x[::-1] if rv else x for x in r if len(x) >= 2]


# ---- control positivo: mismas longitudes que el Voynich; `frac` son nombres (o su principio), el resto palabras cualquiera
base = prep(raw, "glyph", 1, 0)
lens = [len(w) for w in base]
out += [f"Palabras: {len(base)}; longitud media en glifos {np.mean(lens):.1f}; nombres de la lista por lengua: "
        + ", ".join(f"{c} {len(n)}" for c, n in NAMES.items()), "", "## Control positivo (latín, 24 símbolos homofónicos)", "",
        "| % de nombres | letras recuperadas | puntuación | la misma, con palabras al azar |", "|---|---|---|---|"]
corpus = [w for w in (ROOT / "data/lang/la/corpus.txt").read_text().split()[:200000] if len(w) >= 3]
for frac, modo in ((1.0, "largo real"), (0.6, "largo real"), (0.6, "cortado al largo del Voynich"), (0.3, "largo real")):
    def mk(fr):
        ws = []
        for L in lens:
            if rng.random() < fr:
                x = NAMES["la"][rng.integers(len(NAMES["la"]))]
            else:
                x = corpus[rng.integers(len(corpus))]
            ws.append(x[:max(L, 3)] if "cortado" in modo else x)
        al = sorted({c for w in ws for c in w})
        hom = {c: [c + "0"] + ([c + "1"] if c in "aeiot" else []) for c in al}
        return [[hom[c][rng.integers(len(hom[c]))] for c in w] for w in ws]
    ws = mk(frac)
    s, key = attack(ws, NAMES["la"])
    ac = np.mean([key[t] == t[0] for w in ws for t in w])
    s0, _ = attack(mk(0.0), NAMES["la"])
    out.append(f"| {frac:.0%}, {modo} | {ac:.0%} | {s:.0f} | {s0:.0f} |"); print(out[-1], flush=True)

out += ["", "## Voynich", "", "`otras` = 8 muestras de primeras palabras de párrafo de páginas SIN plantas, mismas longitudes; z = (real − media)/desv.", "",
        "| variante | lengua | real | otras | z | ejemplos |", "|---|---|---|---|---|---|"]
for nm, (sch, st, rv) in VAR.items():
    real = prep(raw, sch, st, rv)
    pool: dict = {}
    for w in prep(body, sch, st, rv):
        pool.setdefault(len(w), []).append(w)
    real = [w for w in real if len(w) in pool]
    ctl = [[pool[len(w)][rng.integers(len(pool[len(w)]))] for w in real if len(w) in pool] for _ in range(8)]
    for c in COLS:
        s, key = attack(real, NAMES[c])
        o = [attack(x, NAMES[c])[0] for x in ctl]
        ej = sorted({dec(w, key) for w in real if any(n.startswith(dec(w, key)) for n in NAMES[c]) and len(w) >= 4}, key=len)[-5:]
        out.append(f"| {nm} | {c} | {s:.0f} | {np.mean(o):.0f} ± {np.std(o):.0f} | {(s-np.mean(o))/max(np.std(o), 1):+.1f} | {', '.join(ej)} |")
    print("\n".join(out[-10:]), flush=True)
(ROOT / "results/plantas_ataque.md").write_text("\n".join(out) + "\n")
