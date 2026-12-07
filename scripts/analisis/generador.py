"""¿Basta un generador de glifos (Markov-2) para reproducir el VOCABULARIO? Voynich frente a lenguas (2026-12-07).
En una lengua, las palabras repiten mucho más de lo que repetiría una cadena de letras al azar con sus mismas
transiciones (hay un léxico). Si en el Voynich el generador Markov-2 reproduce su vocabulario y en las lenguas
no, el Voynich se parece más a un PROCESO de glifos que a un léxico de palabras (o a un cifrado que lo destruye).
Medida: cociente real/sintético de top10 (% en las 10 palabras más frecuentes) y de rep≤5.
Reproducir: nice .venv/bin/python -I scripts/analisis/generador.py -> results/generador.md"""
import sys
from collections import Counter, defaultdict
import numpy as np
sys.path.insert(0, ".")
from voynich.search import pages  # noqa: E402


def stats(words):
    c = Counter(words); f = np.array(sorted(c.values(), reverse=True), float)
    rep5 = np.mean([words[i] in words[max(0, i - 5):i] for i in range(1, len(words))])
    return 100 * f[:10].sum() / f.sum(), len(c) / len(words), 100 * rep5


def markov2(s, seed):
    rng = np.random.default_rng(seed); nxt = defaultdict(list)
    for i in range(len(s) - 2):
        nxt[s[i:i + 2]].append(s[i + 2])
    g = list(s[:2])
    for _ in range(len(s)):
        o = nxt.get("".join(g[-2:])) or list(s); g.append(o[rng.integers(len(o))])
    return [w for w in "".join(g).split() if w]


rows = ["# ¿Un generador de 2 glifos reproduce el vocabulario?", "",
        "| texto (8000 palabras) | top10 real | top10 sintético | cociente | rep≤5 real | rep≤5 sint. | cociente | TTR real / sint. |",
        "|---|---|---|---|---|---|---|---|"]
srcs = []
for sec in ("A", "B"):
    ws = []
    for p in pages().values():
        if p.currier == sec and p.illustration != "combo":
            ws += [w for w in p.text_spaced.split() if "?" not in w]
    srcs.append((f"Voynich Currier {sec}", ws[:8000]))
for lang in ("la", "la_rit", "osp_xv", "it", "fr", "gmh", "enm", "ca"):
    ws = open(f"data/lang/{lang}/corpus.txt").read().split()
    srcs.append((lang, ws[len(ws) // 3: len(ws) // 3 + 8000]))
for name, ws in srcs:
    a = stats(ws); b = np.mean([stats(markov2(" ".join(ws), s)[:8000]) for s in range(3)], axis=0)
    rows.append(f"| {name} | {a[0]:.1f} | {b[0]:.1f} | **{a[0]/b[0]:.2f}** | {a[2]:.1f} | {b[2]:.1f} | **{a[2]/b[2]:.2f}** | {a[1]:.2f} / {b[1]:.2f} |")
open("results/generador.md", "w").write("\n".join(rows) + "\n")
print("\n".join(rows))

# ---- ¿Un cifrado VERBOSO (+ homofónico) de una lengua real borra la huella del léxico?
rows += ["", "### Lenguas cifradas con esquemas verbosos (cada letra -> grupo de 1-3 glifos de 20; vocales con 2-3 variantes)", "",
         "| texto | top10 real | top10 sint. | cociente | TTR real / sint. | cociente TTR |", "|---|---|---|---|---|---|"]
from voynich import langmodel as L  # noqa: E402
G = list("abcdefghiklmnopqrsty")
for lang in ("la", "it", "fr", "osp_xv"):
    ws = open(f"data/lang/{lang}/corpus.txt").read().split()
    ws = ws[len(ws) // 3: len(ws) // 3 + 8000]
    for kind in ("verboso", "verboso+homo", "verboso+homo por posición"):
        rng = np.random.default_rng(hash((lang, kind)) & 0xFFFF)
        code = {l: ["".join(rng.choice(G, int(rng.integers(1, 4)))) for _ in range(3 if (kind != "verboso" and l in (0, 4, 8, 13, 19)) else 1)]
                for l in range(24)}
        def enc(w):
            ids = list(L.to_ids(w)); out = []
            for i, l in enumerate(ids):
                opts = code[int(l)]
                if kind == "verboso+homo por posición":  # variante elegida por la posición en la palabra (regla fija)
                    out.append(opts[min(i, len(opts) - 1)])
                else:
                    out.append(opts[int(rng.integers(len(opts)))])
            return "".join(out)
        cw = [enc(w) for w in ws if len(L.to_ids(w)) == len(w)]
        a = stats(cw); b = np.mean([stats(markov2(" ".join(cw), s)[:len(cw)]) for s in range(3)], axis=0)
        rows.append(f"| {lang} · {kind} | {a[0]:.1f} | {b[0]:.1f} | {a[0]/b[0]:.2f} | {a[1]:.2f} / {b[1]:.2f} | **{a[1]/b[1]:.2f}** |")
rows.append("")
rows.append("Cociente TTR real/sintético: lenguas en claro 0,42-0,74 (hay léxico); Voynich 0,93-0,97 (no se nota léxico).")
open("results/generador.md", "w").write("\n".join(rows) + "\n")
print("\n".join(rows[-16:]))

# ---- ¿Y si cada "palabra" del Voynich fuera una SÍLABA? (texto troceado en sílabas, cada sílaba = "palabra")
import re  # noqa: E402
V = "aeiouy"


def syllables(w):
    """Silabeo aproximado: núcleos vocálicos; una consonante entre vocales va con la siguiente sílaba,
    dos o más se reparten (la última con la siguiente)."""
    parts = re.findall(r"[^aeiouy]*[aeiouy]+", w)
    if not parts:
        return [w]
    tail = w[len("".join(parts)):]
    parts[-1] += tail
    out = []
    for i, p in enumerate(parts):
        if i and len(re.match(r"[^aeiouy]*", p).group()) >= 2:
            cons = re.match(r"[^aeiouy]*", p).group()
            out[-1] += cons[:-1]; p = p[len(cons) - 1:]
        out.append(p)
    return out


rows += ["", "### ¿Cada \"palabra\" = una SÍLABA? (lenguas troceadas en sílabas aproximadas)", "",
         "| texto (8000 unidades) | longitud media | top10 real | top10 sint. | TTR real / sint. | cociente TTR |",
         "|---|---|---|---|---|---|"]
for name, ws in srcs[:2]:
    a = stats(ws); b = np.mean([stats(markov2(" ".join(ws), s)[:8000]) for s in range(3)], axis=0)
    rows.append(f"| {name} (palabras) | {np.mean([len(w) for w in ws]):.1f} | {a[0]:.1f} | {b[0]:.1f} | {a[1]:.2f} / {b[1]:.2f} | **{a[1]/b[1]:.2f}** |")
for lang in ("la", "la_rit", "it", "osp_xv", "fr", "ca"):
    ws = open(f"data/lang/{lang}/corpus.txt").read().split()
    ws = ws[len(ws) // 3: len(ws) // 3 + 6000]
    sy = [s for w in ws for s in syllables(w)][:8000]
    a = stats(sy); b = np.mean([stats(markov2(" ".join(sy), s)[:len(sy)]) for s in range(3)], axis=0)
    rows.append(f"| {lang} (sílabas) | {np.mean([len(s) for s in sy]):.1f} | {a[0]:.1f} | {b[0]:.1f} | {a[1]:.2f} / {b[1]:.2f} | **{a[1]/b[1]:.2f}** |")
open("results/generador.md", "w").write("\n".join(rows) + "\n")
print("\n".join(rows[-11:]))
