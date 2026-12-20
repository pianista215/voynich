"""E82 · ¿`daiin` se comporta como una CONJUNCIÓN (et, e, y, and, und)? -> results/conjuncion.md
Perfil de cada palabra (z entre las 60 más frecuentes de su texto): frecuencia, reparto por páginas, variedad de palabras anteriores y posteriores,
repetirse seguida, repetirse a distancia 2 (X a X) y parecido entre sus dos vecinas (una conjunción une cosas parecidas: mismo final).
Para cada papel (conjunción, de, en, que, no) se aprende el perfil en todas las lenguas menos una y se mira en qué puesto queda la palabra verdadera
en la que falta. El mismo detector se pasa al Voynich. Moldes: líneas y páginas reales de Currier B y A."""
import sys
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT))
from voynich import ocultos as oc  # noqa: E402
PAPEL = {"conjunción": dict(la="et", it="e", fr="et", osp_med="e", osp_xv="y", ca="e", gp="e", gl_pt_xv="e", enm="and", gmh="und", oc="e", dum="ende"),
         "de": dict(la="de", it="di", fr="de", osp_med="de", osp_xv="de", ca="de", gp="de", gl_pt_xv="de", enm="of", gmh="uon", oc="de", dum="uan"),
         "en": dict(la="in", it="in", fr="en", osp_med="en", osp_xv="en", ca="en", gp="en", gl_pt_xv="em", enm="in", gmh="in", oc="en", dum="in"),
         "que": dict(la="qui", it="che", fr="que", osp_med="que", osp_xv="que", ca="que", gp="que", gl_pt_xv="que", enm="that", gmh="daz", oc="que", dum="dat"),
         "no": dict(la="non", it="non", fr="ne", osp_med="non", osp_xv="no", ca="no", gp="non", gl_pt_xv="nom", enm="nat", gmh="nicht", oc="no", dum="niet")}
RAS = ["frecuencia", "reparto", "variedad antes", "variedad después", "X X", "X a X", "vecinas parecidas"]
rng = np.random.default_rng(0)

def perfil(U, n=60):
    L = [ln for u in U for ln in u]; C = Counter(w for ln in L for w in ln if "?" not in w); N = sum(C.values()); tam = np.array([sum(map(len, u)) for u in U], float)
    d, A, D = defaultdict(set), defaultdict(list), defaultdict(list); R, R2, F = Counter(), Counter(), defaultdict(list); M = Counter(); M2 = Counter()
    for i, u in enumerate(U):
        for ln in u:
            for w in ln: d[w].add(i)
            for a, b in zip(ln, ln[1:]): D[a].append(b); A[b].append(a); R[a] += a == b; M[a] += 1
            for a, x, b in zip(ln, ln[1:], ln[2:]): R2[a] += a == b; M2[a] += 1; F[x].append((a[-2:], b[-2:]))
    pr = np.array(list(C.values()), float) / N; tip = lambda m: (1 - (1 - pr) ** m).sum()  # noqa: E731
    ws = [w for w, _ in C.most_common(n)]; X = []
    for w in ws:
        a = [x for x, _ in F[w]]; b = [y for _, y in F[w]]; ca, cb = Counter(a), Counter(b); m = max(len(a), 1)
        esp = sum(ca[k] * cb[k] for k in ca) / m; ob = sum(x == y for x, y in F[w])
        X.append([np.log(C[w]), np.log(len(d[w]) / (1 - (1 - tam / N) ** C[w]).sum()), np.log(len(set(A[w])) / max(tip(len(A[w])), 1)), np.log(len(set(D[w])) / max(tip(len(D[w])), 1)),
                  np.log((R[w] + 1) / (M[w] * C[w] / N + 1)), np.log((R2[w] + 1) / (M2[w] * C[w] / N + 1)), np.log((ob + 3) / (esp + 3))])
    X = np.array(X); return ws, (X - X.mean(0)) / (X.std(0) + 1e-9), C, N

def corta(w, molde):
    it = iter(w); return [[[next(it) for _ in ln] for ln in u] for u in molde]

def detector(P, Q):
    m1, m0 = P.mean(0), Q.mean(0); v1, v0 = P.var(0) + .15, Q.var(0) + .15
    return lambda X: (-.5 * ((X - m1) ** 2 / v1 - (X - m0) ** 2 / v0) - .5 * np.log(v1 / v0)).sum(1)

o = ["# E82 · ¿`daiin` como conjunción?", ""]; foco = ("daiin", "aiin", "ol", "chol", "chedy", "qokeedy", "ar", "or", "s", "y", "dar")
for sec in "BA":
    T = [[ln for pa in pg for ln in pa] for pg in oc.texto(sec)]; n = sum(len(ln) for u in T for ln in u); D = {}
    for l in PAPEL["conjunción"]:
        w = (ROOT / "data/lang" / l / "corpus.txt").read_text().split(); K = min(4, max(1, len(w) // n)); D[l] = [perfil(corta(w[a:a + n], T)) for a in ((len(w) - n) * k // max(K - 1, 1) for k in range(K))]
    v, X, C, N = perfil(T); o += [f"## Molde y texto: Currier {sec}", "", "| papel | puesto de la verdadera en la lengua no vista (mediana; de 60) | la encuentra entre las 5 primeras | Voynich: los 5 primeros | puesto de `daiin` |", "|---|---|---|---|---|"]; Z = {}
    for pap, dic in PAPEL.items():
        pos = []; sep = lambda ls: (np.array([X[w.index(dic[l])] for l in ls for w, X, *_ in D[l] if dic[l] in w]), np.concatenate([X[[x != dic[l] for x in w]] for l in ls for w, X, *_ in D[l]]))  # noqa: E731
        for l in dic:
            g = detector(*sep([m for m in dic if m != l]))
            for w, Y, *_ in D[l]:
                if dic[l] in w: s = g(Y); pos.append(int((s > s[w.index(dic[l])]).sum()) + 1)
        g = detector(*sep(list(dic))); s = g(X); i = np.argsort(-s); Z[pap] = s
        o.append(f"| {pap} | {np.median(pos):.0f} (n = {len(pos)}) | {np.mean(np.array(pos) <= 5):.0%} | {', '.join('`'+v[k]+'`' for k in i[:5])} | {int((s > s[v.index('daiin')]).sum()) + 1} |")
    P = np.array([Y[w.index(PAPEL['conjunción'][l])] for l in D for w, Y, *_ in D[l] if PAPEL['conjunción'][l] in w]); fr = [C2[PAPEL['conjunción'][l]] / N2 for l in D for w, Y, C2, N2 in D[l]]
    o += ["", "| rasgo (z) | conjunciones reales (media ± desv.) | " + " | ".join(f"`{w}`" for w in foco if w in v) + " |", "|---|---|" + "---|" * sum(w in v for w in foco)]
    o += [f"| {r} | {P[:, k].mean():+.1f} ± {P[:, k].std():.1f} | " + " | ".join(f"{X[v.index(w), k]:+.1f}" for w in foco if w in v) + " |" for k, r in enumerate(RAS)]
    L = [ln for u in T for ln in u]; c = C["daiin"]; ini = sum(ln[0] == "daiin" for ln in L); fin = sum(ln[-1] == "daiin" for ln in L); e = sum(("daiin" in ln) * ln.count("daiin") / len(ln) for ln in L)
    PA = [[w for ln in pa for w in ln] for pg in oc.texto(sec) for pa in pg if pa]; e2 = sum(p.count("daiin") / len(p) for p in PA if p)
    o += ["", f"`daiin` es el {c/N:.1%} de las palabras (conjunciones reales: {min(fr):.1%}-{max(fr):.1%}, mediana {np.median(fr):.1%}). Empieza línea {ini} veces y la termina {fin} (esperadas {e:.0f}). "
          f"Empieza párrafo {sum(p[0] == 'daiin' for p in PA if p)} y lo termina {sum(p[-1] == 'daiin' for p in PA if p)} (esperadas {e2:.0f}).", ""]
(ROOT / "results/conjuncion.md").write_text("\n".join(o) + "\n"); print("\n".join(o))
