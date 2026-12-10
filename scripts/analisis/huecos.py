"""E62 · Comprobaciones previas de los huecos que dejan los estudios formales de 2026 (results/huecos.md)."""
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from voynich.search import pages  # noqa: E402

rng = np.random.default_rng(0)
G = re.compile(r"cth|ckh|cph|cfh|ch|sh|.")
P = [(p, [[w for w in re.split("[.,]", t) if re.fullmatch("[a-z]+", w)] for k, t in p.items if k == "P"])
     for p in pages().values() if p.illustration != "combo"]
P = [(p, [l for l in L if l]) for p, L in P]


def mi(pairs):
    n = len(pairs); a = Counter(x for x, _ in pairs); b = Counter(y for _, y in pairs); c = Counter(pairs)
    return sum(v / n * np.log2(v * n / (a[x] * b[y])) for (x, y), v in c.items())


def mic(pairs, k=20):
    """Información mutua menos la esperada barajando."""
    y = [q for _, q in pairs]
    return mi(pairs) - np.mean([mi([(x, y[j]) for (x, _), j in zip(pairs, rng.permutation(len(y)))]) for _ in range(k)])


out = ["# E62 · Huecos de los estudios formales: comprobaciones previas", ""]


def pr(s):
    print(s, flush=True); out.append(s)


g = lambda w: G.findall(w)  # noqa: E731
pr("## 1. Enlace último glifo -> primer glifo de la palabra siguiente (bits, corregido)")
for cur in ("A", "B"):
    LL = [L for p, L in P if p.currier == cur]
    ins = [(g(a)[-1], g(b)[0]) for L in LL for l in L for a, b in zip(l, l[1:])]
    br = [(g(a[-1])[-1], g(b[0])[0]) for L in LL for a, b in zip(L, L[1:])]
    mid = [(g(a)[-1], g(b)[0]) for L in LL for l in L for a, b in zip(l[1:-1], l[2:-1])]
    pr(f"- {cur}: dentro de la línea {mic(ins):.3f} (solo centro {mic(mid):.3f}; n={len(ins)}); al saltar de línea {mic(br):.3f} (n={len(br)}); "
       f"centro submuestreado a n={len(br)}: {mic([mid[i] for i in rng.permutation(len(mid))[:len(br)]]):.3f}")

pr("\n## 2. ¿La clave cambia con la posición en la línea? Coincidencia de palabras (misma página, líneas distintas)")
pr("Si cada posición usara su tabla, las palabras iguales caerían en la MISMA posición más que en posiciones distintas.")
for name, pos in (("nº de palabra en la línea", lambda i, l: i), ("nº de palabra contando desde el final", lambda i, l: len(l) - i)):
    for cur in ("A", "B"):
        same = [0, 0]; by = defaultdict(lambda: [0, 0])
        for p, L in P:
            if p.currier != cur: continue
            T = [(w, pos(i, l), li) for li, l in enumerate(L) for i, w in enumerate(l) if 0 < i < len(l) - 1 and pos(i, l) < 9]
            for x in range(len(T)):
                for y in range(x):
                    if T[x][2] != T[y][2]:
                        d = abs(T[x][1] - T[y][1]); by[d][0] += T[x][0] == T[y][0]; by[d][1] += 1
        pr(f"- {cur}, {name}: " + "  ".join(f"dif {d}: {1e3*by[d][0]/by[d][1]:.2f}‰" for d in range(6)))

pr("\n## 3. ¿La clave cambia de una línea a otra? Coincidencia de palabras según distancia en líneas (misma página)")
for cur in ("A", "B"):
    by = defaultdict(lambda: [0, 0])
    for p, L in P:
        if p.currier != cur: continue
        for a in range(len(L)):
            for b in range(a):
                d = a - b
                if d > 12: continue
                ca, cb = Counter(L[a][1:-1]), Counter(L[b][1:-1])
                by[d][0] += sum(ca[w] * cb[w] for w in ca); by[d][1] += sum(ca.values()) * sum(cb.values())
    pr(f"- {cur}: " + " ".join(f"{d}:{1e3*by[d][0]/by[d][1]:.2f}" for d in range(1, 13)) + " (‰; una clave cíclica daría picos cada k líneas)")

pr("\n## 4. Interruptor cho/che por página (Parisel 2026)")
R = []
for p, L in P:
    W = [w for l in L for w in l]
    o = sum(bool(re.search("[cs]ho", w)) and not re.search("[cs]he", w) for w in W); e = sum(bool(re.search("[cs]he", w)) and not re.search("[cs]ho", w) for w in W)
    if o + e >= 8: R.append((p.folio, p.currier, p.vars.get("H"), p.vars.get("Q", "?") + p.vars.get("B", "?"), o / (o + e), o + e))
h = np.histogram([r[4] for r in R], bins=np.linspace(0, 1, 11))[0]
pr(f"- páginas {len(R)}; reparto de o/(o+e) en 10 tramos: {h.tolist()}")
for k, i in (("Currier", 1), ("mano", 2)):
    d = defaultdict(list); [d[r[i]].append(r[4]) for r in R]
    pr(f"- por {k}: " + "; ".join(f"{a}: media {np.mean(v):.2f}, desv {np.std(v):.2f}, n={len(v)}" for a, v in sorted(d.items(), key=str)))
d = defaultdict(list); [d[r[3]].append(r[4]) for r in R]
wi = np.mean([np.std(v) for v in d.values() if len(v) >= 3]); pr(f"- desviación dentro del mismo bifolio {wi:.3f} (total {np.std([r[4] for r in R]):.3f}); bifolios: {len(d)}")
for c in "AB":
    X = [r for r in R if r[1] == c]; v = np.array([r[4] for r in X]); n = np.array([r[5] for r in X])
    pr(f"- dentro de {c}: varianza observada {v.var():.4f} / esperada por azar {np.mean(v.mean()*(1-v.mean())/n):.4f}")

pr("\n## 5. Mensaje escondido en una parte: longitud de los canales")
F = [g(l[0])[0] for p, L in P for l in L]; E = [g(l[-1])[-1] for p, L in P for l in L]
A = [w for p, L in P for l in L for w in l]
pr(f"- primer glifo de línea: {len(F)} ({Counter(F).most_common(10)})")
pr(f"- último glifo de línea: {len(E)} ({Counter(E).most_common(8)})")
gal = [x for w in A for x in re.findall("[ktpf]", w)]; ban = [x for w in A for x in re.findall("[cs]h", w)]
pr(f"- letras altas k/t/p/f: {len(gal)} {Counter(gal)}; bancos ch/sh: {len(ban)} {Counter(ban)}")
pr("\n## 6. Etiquetas del zodiaco (¿calendario, una por día?)")
for p, _ in P:
    pass
lab = Counter(); tot = []
for p in pages().values():
    if p.illustration == "Z":
        L = [re.sub("[^a-z]", "", t.replace(".", "").replace(",", "")) for k, t in p.items if k == "L"]
        tot.append((p.folio, len(L))); lab.update(L)
pr(f"- {tot}; total {sum(lab.values())}, distintas {len(lab)}; repetidas {[x for x in lab.most_common(12)]}")
(ROOT / "results/huecos.md").write_text("\n".join(out) + "\n")
