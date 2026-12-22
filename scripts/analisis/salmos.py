"""E85 (idea del usuario, 2026-12-20): ¿las palabras repetidas vienen de un salterio o de un rezo ("amen amen")? -> results/salmos.md
A) Perfil: repeticiones seguidas, triples y cuánto pesa la palabra que más cierra los párrafos.
B) Huella de repeticiones, sin clave: cada palabra se cambia por la distancia a su anterior aparición (0 = ninguna en las últimas 60). Si una palabra
   del Voynich = una palabra del texto, la huella de los dos es la misma. Se busca el mejor tramo común (alineación local sin huecos, log-verosimilitud
   con un 30 % de fallos). Se corta en cada página: nada depende del orden del libro. Referencia: palabras barajadas dentro de su página."""
import re
import sys
from collections import Counter
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT))
from voynich import ocultos as oc  # noqa: E402
import os
SIN_ALTA = bool(os.environ.get("SIN_ALTA"))   # decisión 16: sin la letra alta inicial de párrafo
def texto(s):
    T = oc.texto(s)
    if SIN_ALTA:
        T = [[[[w[1:] if (i == 0 and j == 0 and len(w) > 1 and w[0] in "ptkf") else w for j, w in enumerate(l)] for i, l in enumerate(pa)] for pa in pg] for pg in T]
    return T
rng = np.random.default_rng(0); D = 60; E = .3; NSH = 30
def salterio():
    L = (ROOT / "data/raw/corpus/la/vulgata.txt").read_text(errors="replace").split("\n")
    i = next(k for k, x in enumerate(L) if "LIBER PSALMORUM" in x); out = []; n = 0
    for x in L[i:]:
        if re.fullmatch(r"\s*\d+\s*", x): n += 1; out.append([]); continue
        m = re.match(r"\s*(\d+)\s+(\D.*)", x)
        if m and out:
            w = [a.replace("j", "i").replace("v", "u") for a in re.findall(r"[a-z]+", m.group(2).lower()) if a != "diapsalma"]
            if w: out[-1].append(w)
        if n > 150: break
    return [p for p in out if p][:150]
def huella(pags):
    r = []
    for p in pags:
        u = {}; r.append(-1)
        for i, w in enumerate(p):
            d = i - u.get(w, -10**9); r.append(d if d <= D and "?" not in w else 0); u[w] = i
    return np.array(r)
def alinea(a, b):
    """Mejor tramo común: puntuación, fin en a, fin en b, largo."""
    ca = np.bincount(a[a >= 0], minlength=D + 1) + .5; cb = np.bincount(b[b >= 0], minlength=D + 1) + .5
    p = (ca / ca.sum() + cb / cb.sum()) / 2; T = np.full((D + 2, D + 2), np.log(E)); T[range(D + 1), range(D + 1)] = np.log((1 - E) / p + E); T[D + 1] = T[:, D + 1] = -1e6
    S = np.zeros(len(b) + 1); N = np.zeros(len(b) + 1, int); best = (0, 0, 0, 0); bi = np.where(b < 0, D + 1, b)
    for i, x in enumerate(np.where(a < 0, D + 1, a)):
        s = S[:-1] + T[x][bi]; k = s > 0; S = np.concatenate([[0], np.where(k, s, 0)]); N = np.concatenate([[0], np.where(k, N[:-1] + 1, 0)]); j = int(S.argmax())
        if S[j] > best[0]: best = (float(S[j]), i, j - 1, int(N[j]))
    return best
def baraja(P): return [[p[i] for i in rng.permutation(len(p))] for p in P]
FUS = [("cth", "T"), ("ckh", "T"), ("sh", "ch"), ("k", "t"), ("r", "l"), ("o", "a")]
def fus(w):
    for x, y in FUS: w = w.replace(x, y)
    return re.sub("e+", "e", w)
def perfil(nom, L, fin):
    """L = líneas/versos; fin = últimas palabras de cada párrafo."""
    n = sum(map(len, L)); par = sum(a == b and "?" not in a for l in L for a, b in zip(l, l[1:])); tri = sum(a == b == c and "?" not in a for l in L for a, b, c in zip(l, l[1:], l[2:]))
    C = Counter(a for l in L for a, b in zip(l, l[1:]) if a == b and "?" not in a); f = Counter(fin).most_common(3)
    return f"| {nom} | {n} | {1000*par/n:.1f} | {len(C)} | {tri} | " + ", ".join(f"{w} {c}" for w, c in C.most_common(4)) + f" | {', '.join(f'{w} {100*c/len(fin):.0f} %' for w, c in f)} |"
if __name__ == "__main__":
    Q = salterio(); sal = [[w for v in p for w in v] for p in Q]; nv = sum(map(len, sal)); print(len(Q), "salmos", nv, "palabras", sal[0][:8], sal[-1][-6:])
    rit = (ROOT / "data/lang/la_rit/corpus.txt").read_text().split(); la = (ROOT / "data/lang/la/corpus.txt").read_text().split(); it = (ROOT / "data/lang/it/corpus.txt").read_text().split()
    V = {s: texto(s) for s in "AB"}; o = ["# E85 · ¿Un salterio o un rezo detrás de las repeticiones?", "", "## Perfil", "",
         "| texto | palabras | repetidas seguidas por 1000 | palabras distintas que se repiten | triples | las que más | cierre de párrafo más común |", "|---|---|---|---|---|---|---|"]
    tro = lambda w: [w[i:i + 9] for i in range(0, len(w), 9)]  # noqa: E731
    for s in "AB": o.append(perfil(f"Voynich {s}", [l for pg in V[s] for pa in pg for l in pa], [pa[-1][-1] for pg in V[s] for pa in pg if len(pa) > 1]))
    o.append(perfil("Salmos (párrafo = versículo)", [v for p in Q for v in p], [v[-1] for p in Q for v in p])); o.append(perfil("Salmos (párrafo = salmo)", [v for p in Q for v in p], [p[-1][-1] for p in Q]))
    o.append(perfil("Letanías y ritual (sin párrafos)", tro(rit), ["-"])); o.append(perfil("Latín general (sin párrafos)", tro(la[:33000]), ["-"])); o.append(perfil("Italiano (sin párrafos)", tro(it[:33000]), ["-"]))
    print("\n".join(o), flush=True)
    H = {"salmos": huella(sal), "ritual": huella([rit]), "italiano": huella([it[:nv]])}
    o += ["", "## Control: salmos cifrados por nosotros y escondidos en el Voynich barajado", "", "| tramo de salmos | palabras escritas de otra forma | encontrados en su sitio y por encima del azar |", "|---|---|---|"]
    base = [[w for pa in pg for l in pa for w in l] for pg in V["B"]]; azar = max(alinea(huella(baraja(base)), H["salmos"])[0] for _ in range(10))
    ini = np.cumsum([0] + [len(p) + 1 for p in sal])
    for largo in (60, 120, 250):
        for ruido in (0, .2, .4):
            ok = 0
            for _ in range(8):
                k = int(rng.choice([i for i, p in enumerate(sal) if len(p) >= largo])); q = int(rng.integers(len(sal[k]) - largo + 1))
                t = [w + (str(rng.integers(1, 4)) if rng.random() < ruido else "") for w in sal[k][q:q + largo]]
                b = alinea(huella(baraja(base) + [t]), H["salmos"]); lo = ini[k] + 1 + q; ok += b[0] > azar and lo <= b[2] <= lo + largo
            o.append(f"| {largo} | {100*ruido:.0f} % | {ok}/8 |"); print(o[-1], flush=True)
    o += ["", "## Voynich real", "", "| Voynich | escritura | contra | mejor tramo | barajado (media ± desv., máximo) | p | largo |", "|---|---|---|---|---|---|---|"]
    for s in "AB":
        for nom, f in (("tal cual", lambda w: w), ("variantes unidas", fus)):
            P = [[f(w) for pa in pg for l in pa for w in l] for pg in V[s]]; h = huella(P); sh = [huella(baraja(P)) for _ in range(NSH)]
            for t, ht in H.items():
                b = alinea(h, ht); z = np.array([alinea(x, ht)[0] for x in sh])
                o.append(f"| {s} | {nom} | {t} | {b[0]:.1f} | {z.mean():.1f} ± {z.std():.1f}, {z.max():.1f} | {(1+(z>=b[0]).sum())/(NSH+1):.2f} | {b[3]} |"); print(o[-1], flush=True)
    (ROOT / ("results/salmos_sin_alta.md" if SIN_ALTA else "results/salmos.md")).write_text("\n".join(o) + "\n")
