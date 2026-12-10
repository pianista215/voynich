"""E63 · Prueba de Kasiski: ¿puede el Voynich llevar una clave que cambia con la POSICIÓN (Alberti, Vigenère, César progresivo)?
Con una clave de periodo p, dos trozos iguales del cifrado aparecen sobre todo a distancias múltiplo de p. Se miran los
pares de palabras iguales (>= 3 símbolos) de la misma página y se compara su distancia con la de un control: las mismas
palabras barajadas dentro de la página. Control positivo: latín con alfabeto mezclado + desplazamiento periódico."""
import sys
from collections import defaultdict
from pathlib import Path
import re
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from voynich import langmodel  # noqa: E402
from voynich.search import pages  # noqa: E402
from voynich.tokenize import tokenize  # noqa: E402


def dist(W, modo):
    """Distancias entre palabras iguales: W = lista de tuplas de símbolos."""
    pos = np.cumsum([0] + [len(w) for w in W]) if modo == "simbolo" else np.arange(len(W) + 1)
    d = defaultdict(list)
    for i, w in enumerate(W):
        if len(w) >= 3: d[w].append(pos[i])
    return [b - a for v in d.values() for x, b in enumerate(v) for a in v[:x]]


def prueba(pags, modo, rng, ks, R=60):
    D = np.array([x for W in pags for x in dist(W, modo)])
    C = [np.array([x for W in pags for x in dist([W[i] for i in rng.permutation(len(W))], modo)]) for _ in range(R)]
    res = {}
    for p in ks:
        c = np.array([(x % p == 0).mean() for x in C]); o = (D % p == 0).mean()
        res[p] = (o / c.mean(), (o - c.mean()) / max(c.std(), 1e-9))
    return len(D), res


rng = np.random.default_rng(0); out = ["# E63 · Prueba de Kasiski (¿clave que cambia con la posición?)", "", __doc__, ""]
KS = list(range(2, 25))


def linea(n, r):
    b = max(r, key=lambda p: r[p][1])
    return f"pares {n}; veces lo esperado en distancias múltiplo de p: " + " ".join(f"{p}:{r[p][0]:.2f}" for p in KS) + f" · máximo z {r[b][1]:.1f} (p={b})"


def pr(s):
    print(s, flush=True); out.append(s)


def main():
    txt = (ROOT / "data/lang/la/corpus.txt").read_text().split()
    for per, modo in ((3, "simbolo"), (7, "simbolo"), (24, "simbolo"), (24, "palabra")):
        pg = []
        for q in range(60):
            W, i = [], 0
            for j, w in enumerate(txt[5000 + q * 160:5000 + q * 160 + 160]):
                x = langmodel.to_ids(w); W.append(tuple((int(a) + ((i + k) % per if modo == "simbolo" else j % per) * 5) % 24 for k, a in enumerate(x))); i += len(x)
            pg.append(W)
        pr(f"- CONTROL POSITIVO latín, periodo {per} por {modo}: " + linea(*prueba(pg, modo, rng, KS)))
    L = [p for p in pages().values() if p.illustration != "combo"]
    for cur in "AB":
        W = [[w for t in p.lines for w in re.split("[.,]", t) if re.fullmatch("[a-z]+", w)] for p in L if p.currier == cur]
        for sch in ("eva", "glyph", "verbose"):
            pr(f"- Voynich {cur}, {sch}, por símbolo: " + linea(*prueba([[tuple(tokenize(w, sch)) for w in x] for x in W], "simbolo", rng, KS)))
        pr(f"- Voynich {cur}, por palabra: " + linea(*prueba([[tuple(w) for w in x] for x in W], "palabra", rng, KS)))
    (ROOT / "results/kasiski.md").write_text("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
