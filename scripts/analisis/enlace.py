"""E81 · Pasos 1 y 2 de E80. -> results/enlace.md
1) ¿`X X` va rodeada de lo mismo que `X`? Afinidad de los vecinos de la racha con X (sin contarse a sí misma), frente a apariciones sueltas de X
   (si significa "más X", igual) y frente a sitios al azar del mismo párrafo (si no tiene que ver, igual que estos).
2) Palabras de ENLACE (et, de, in...) frente a palabras con CONTENIDO, sin saber la lengua. Medidas corregidas por frecuencia:
   reparto  = unidades donde aparece / esperado al azar (enlace: repartida; contenido: a rachas)
   variedad = palabras distintas que la siguen y la preceden / esperado al azar
   Se entrena con 4 lenguas y se prueba en la 5.ª; solo si acierta se aplica al Voynich. Unidades del tamaño de las páginas reales."""
import sys
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT))
from voynich import langmodel, ocultos as oc  # noqa: E402
rng = np.random.default_rng(0)
ENL = {"la": "et in non ad ut de cum qui quod est ex si per sed a ab que quae se hoc uel nec aut atque ac enim autem etiam eius eum ei quam pro sunt me te mihi tibi ne quia nam ergo sicut super ante post sub ipse ille is quo qua",
       "it": "e di che la il a in non per si con del le al da lo i un se ma io mi ne come o piu ti gli della una tu quel quale cui dal poi nel suo sua ch l d s quella questo li et ed nella alla ad",
       "fr": "et de la le a les en que il qui ne des un est se son par ce au pour si ou sa du qu l d n s je vous elle y dont mais lui comme ses nous plus pas une ilz leur aux sur car",
       "osp_xv": "y de que la el a en no los se con por lo su las mas si me tu te le es como del un vn al mi para ni o e porque pues una sus ya quien esta este sin",
       "gmh": "der die und vnd ich daz er in si ist ze so den dem das ein mit von im nicht es wie ir do man zu sein auch an wan aber sie des mir dir oder als da vor wir uns"}
ENL = {l: set(langmodel.normalize_words(s)) for l, s in ENL.items()}

def medidas(U, n=60):
    """U: unidades (listas de líneas). -> palabras, [reparto, variedad] en log, para las n más frecuentes."""
    tk = [w for u in U for ln in u for w in ln if "?" not in w]; C = Counter(tk); N = len(tk); tam = np.array([sum(len(ln) for ln in u) for u in U], float)
    d = defaultdict(set); s, p, ns = defaultdict(set), defaultdict(set), Counter()
    for i, u in enumerate(U):
        for ln in u:
            for w in ln: d[w].add(i)
            for a, b in zip(ln, ln[1:]): s[a].add(b); p[b].add(a); ns[a] += 1; ns["<" + b] += 1
    pr = np.array(list(C.values()), float) / N; ws = [w for w, _ in C.most_common(n)]
    def tipos(m): return (1 - (1 - pr) ** m).sum()
    X = [[np.log(len(d[w]) / (1 - (1 - tam / N) ** C[w]).sum()), np.log((len(s[w]) + len(p[w])) / max(tipos(ns[w]) + tipos(ns["<" + w]), 1))] for w in ws]
    return ws, np.array(X), C

def corta(words, molde):
    it = iter(words); return [[[next(it) for _ in ln] for ln in u] for u in molde]

def auc(s, y):
    a, b = s[y], s[~y]; return float((a[:, None] > b[None]).mean() + .5 * (a[:, None] == b[None]).mean())

def ajusta(X, y):
    Z = np.c_[X, np.ones(len(X))]; w = np.zeros(Z.shape[1])
    for _ in range(3000):
        q = 1 / (1 + np.exp(-Z @ w)); w += .5 * (Z.T @ (y - q) / len(y) - 1e-3 * np.r_[w[:-1], 0])
    return w

T = {s: [[ln for pa in pg for ln in pa] for pg in oc.texto(s)] for s in "BA"}
o = ["# E81 · Vecinos de las repetidas y palabras de enlace", "", "## ¿Se reconocen las palabras de enlace en lenguas conocidas?", "",
     "Acierto al ordenar enlace por delante de contenido (0,5 = azar, 1 = perfecto); 60 palabras más frecuentes, 4 tramos por lengua.", "",
     "| lengua | molde | reparto | variedad | las dos, sin haber visto esa lengua |", "|---|---|---|---|---|"]; W = {}
for sec in "BA":
    n = sum(len(ln) for u in T[sec] for ln in u); D = {}
    for l in ENL:
        ws = (ROOT / "data/lang" / l / "corpus.txt").read_text().split(); D[l] = []
        for k in range(4):
            a = (len(ws) - n) * k // 4; v, X, _ = medidas(corta(ws[a:a + n], T[sec])); D[l].append((X, np.array([w in ENL[l] for w in v])))
    z = {l: [((X - X.mean(0)) / X.std(0), y) for X, y in D[l]] for l in D}
    for l in D:
        w = ajusta(np.concatenate([X for m in z if m != l for X, _ in z[m]]), np.concatenate([y for m in z if m != l for _, y in z[m]]))
        f = lambda g: np.mean([g(X, y) for X, y in z[l]])  # noqa: E731
        o.append(f"| {l} | {sec} | {f(lambda X, y: auc(X[:, 0], y)):.2f} | {f(lambda X, y: auc(X[:, 1], y)):.2f} | {f(lambda X, y: auc(X @ w[:2], y)):.2f} |")
    W[sec] = ajusta(np.concatenate([X for m in z for X, _ in z[m]]), np.concatenate([y for m in z for _, y in z[m]]))
o += ["", "## Voynich: de más «enlace» a más «contenido»", ""]
def rango(x): return np.argsort(np.argsort(x)).astype(float)
for sec in "BA":
    v, X, C = medidas(T[sec]); Z = (X - X.mean(0)) / X.std(0); s = Z @ W[sec][:2]; i = np.argsort(-s)
    L = [ln for u in T[sec] for ln in u]; R = Counter(a for ln in L for a, b in zip(ln, ln[1:]) if a == b); E = Counter()
    for _ in range(200):
        for ln in L:
            q = [ln[k] for k in rng.permutation(len(ln))]
            for a, b in zip(q, q[1:]): E[a] += (a == b) / 200
    rep = np.array([(R[w] - E[w]) / np.sqrt(E[w] + .5) for w in v]); r = np.corrcoef(rango(s), rango(rep))[0, 1]
    nul = [np.corrcoef(rango(s), rng.permutation(rango(rep)))[0, 1] for _ in range(5000)]
    o += [f"**Currier {sec}** · enlace: " + ", ".join(f"`{v[k]}`" for k in i[:12]) + " … contenido: " + ", ".join(f"`{v[k]}`" for k in i[::-1][:12]), "",
          "Puesto entre 60: " + ", ".join(f"`{w}` {int(np.flatnonzero(i == v.index(w))[0]) + 1}" for w in ("daiin", "aiin", "ol", "chol", "qokeedy", "qokedy", "chedy") if w in v),
          "", f"Relación entre «enlace» y repetirse seguida: {r:+.2f} (la idea predice negativa; p = {np.mean(np.array(nul) <= r):.3f})", ""]
o += ["## ¿`X X` va rodeada de lo mismo que `X`?", "", "| sección | rachas | afinidad de la racha | X suelta (si es «más X») | sitio al azar (si no tiene que ver) |", "|---|---|---|---|---|"]
for sec in "BA":
    L = [ln for u in T[sec] for ln in u]; C = Counter(w for ln in L for w in ln); N = sum(C.values()); B = Counter(); rach, suel = [], defaultdict(list); azar = []
    for ln in L:
        i = 0
        while i < len(ln):
            j = i
            while j + 1 < len(ln) and ln[j + 1] == ln[i]: j += 1
            q = (ln[i], ln[i - 1] if i else None, ln[j + 1] if j + 1 < len(ln) else None)
            if "?" not in q[0]:
                (rach if j > i else suel[ln[i]]).append(q)
                for k, x in ((0, q[1]), (1, q[2])):
                    if x and j == i: B[q[0], k, x] += 1
                if j > i:
                    for _ in range(40):
                        h = int(rng.integers(len(ln))); azar.append((q[0], ln[h - 1] if h else None, ln[h + 1] if h + 1 < len(ln) else None))
            i = j + 1
    def af(q, propia):
        v = [np.log2((B[q[0], k, x] - propia + 20 * C[x] / N) / (C[q[0]] - propia + 20) / (C[x] / N)) for k, x in ((0, q[1]), (1, q[2])) if x and x != q[0]]
        return np.mean(v) if v else np.nan
    f = [q for q in rach if len(suel[q[0]]) >= 20]; real = np.nanmean([af(q, 0) for q in f])
    s = [np.nanmean([af(suel[q[0]][rng.integers(len(suel[q[0]]))], 1) for q in f]) for _ in range(1000)]
    z0 = np.array([af(q, 0) for q in azar if len(suel[q[0]]) >= 20]); a = [np.nanmean(rng.choice(z0, len(f))) for _ in range(1000)]
    o.append(f"| {sec} | {len(f)} | {real:+.3f} | {np.mean(s):+.3f} ± {np.std(s):.3f} | {np.mean(a):+.3f} ± {np.std(a):.3f} |")
(ROOT / "results/enlace.md").write_text("\n".join(o) + "\n"); print("\n".join(o))
