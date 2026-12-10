"""E63 (2ª parte): clave que se REINICIA en cada línea, y periodos largos en palabras (anillos: hasta 100)."""
import re, sys
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(Path(__file__).parent))
from voynich import langmodel  # noqa: E402
from voynich.search import pages  # noqa: E402
from voynich.tokenize import tokenize  # noqa: E402
from kasiski import dist  # noqa: E402
rng = np.random.default_rng(0); out = []
def pr(s): print(s, flush=True); out.append(s)  # noqa: E704


def tasa(PG, modo):
    """PG: páginas = listas de líneas = listas de tuplas. Coincidencia observada/esperada de que dos palabras iguales de líneas
    distintas empiecen en la misma posición de la línea (en símbolos o en palabras), frente a barajar las palabras en la página."""
    def f(PG):
        a = n = 0
        for L in PG:
            d = defaultdict(list)
            for li, l in enumerate(L):
                q = 0
                for j, w in enumerate(l):
                    if 0 < j and len(w) >= 3: d[w].append((li, q if modo == "simbolo" else j))
                    q += len(w)
            for v in d.values():
                for x in range(len(v)):
                    for y in range(x):
                        if v[x][0] != v[y][0]: n += 1; a += v[x][1] == v[y][1]
        return a / max(n, 1), n
    def bar(L):
        W = [w for l in L for w in l[1:]]; W = [W[i] for i in rng.permutation(len(W))]; o = []; k = 0
        for l in L: o.append(l[:1] + W[k:k + max(len(l) - 1, 0)]); k += max(len(l) - 1, 0)
        return o
    o, n = f(PG); c = [f([bar(L) for L in PG])[0] for _ in range(40)]
    return f"{o/np.mean(c):.2f} veces lo esperado (z {(o-np.mean(c))/np.std(c):.1f}, pares {n})"


txt = (ROOT / "data/lang/la/corpus.txt").read_text().split()
pg = [[[tuple((int(a) + int(k) * 7) % 24 for k, a in zip(range(s, s + 99), langmodel.to_ids(w))) for s, w in zip(np.cumsum([0] + [len(langmodel.to_ids(z)) for z in lin])[:-1], lin)]
       for lin in (txt[q * 200 + i * 10:q * 200 + i * 10 + 10] for i in range(20))] for q in range(80)]
pr("- CONTROL POSITIVO latín, desplazamiento por posición en la línea: " + tasa(pg, "simbolo"))
for cur in "AB":
    P = [p for p in pages().values() if p.illustration != "combo" and p.currier == cur]
    for sch in ("eva", "glyph", "verbose"):
        PG = [[[tuple(tokenize(w, sch)) for w in re.split("[.,]", t) if re.fullmatch("[a-z]+", w)] for t in p.lines] for p in P]
        pr(f"- Voynich {cur}, {sch}, misma posición (símbolo) en la línea: " + tasa(PG, "simbolo"))
    pr(f"- Voynich {cur}, misma posición (palabra) en la línea: " + tasa(PG, "palabra"))
    W = [[tuple(w) for t in p.lines for w in re.split("[.,]", t) if re.fullmatch("[a-z]+", w)] for p in P]
    D = np.array([x for w in W for x in dist(w, "palabra")]); C = [np.array([x for w in W for x in dist([w[i] for i in rng.permutation(len(w))], "palabra")]) for _ in range(40)]
    r = [((D % p == 0).mean() / np.mean([(x % p == 0).mean() for x in C]), p) for p in range(2, 101)]
    pr(f"- Voynich {cur}, periodos 2-100 en palabras: máximo {max(r)[0]:.2f} (p={max(r)[1]}); una clave de periodo p daría ~p")
(ROOT / "results/kasiski.md").open("a").write("\n## Clave reiniciada en cada línea y periodos largos\n\n" + "\n".join(out) + "\n")
