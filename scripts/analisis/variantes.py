"""I1 (E102): ¿la transcripción junta glifos que en la imagen son distintos? Variantes ocultas de cada tipo de glifo.

Para cada tipo frecuente (o, e, a, y, d, l, ch, i...): descriptor de forma del PROPIO corte del glifo (sin ventana sobre los vecinos), restando la media
de su página (mano, tinta, foto), PCA y k-medias en 2 grupos. ¿El grupo lleva información lingüística? Como el recorte arrastra trazos del vecino,
predecir el vecino inmediato sería trampa: se mide la información mutua del grupo con el glifo a DOS posiciones (después y antes) CONDICIONADA al
vecino inmediato y a la página; nulo = permutar el grupo dentro de cada estrato (vecino, página).
Control positivo: juntar parejas de glifos distintos y parecidos (ch+sh, k+t, a+o, r+s) como si fueran un tipo: el método debe separarlos (pureza) y
detectar su información.

Uso: .venv/bin/python scripts/analisis/variantes.py
"""
from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from PIL import Image

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "scripts/analisis"))
import glifos as G  # noqa: E402

OUT = RAIZ / "results/imagenes"


def instancias(segs):
    out = []
    for t, cuts in segs:
        toks = t["toks"]; n = len(toks)
        for k in range(n):
            a, b = cuts[k], cuts[k + 1]
            if b - a < 3:
                continue
            sub = t["arr"][:, a:b]
            im = Image.fromarray((sub * 255).astype(np.uint8)).resize((10, 24), Image.BILINEAR)
            v = np.r_[np.asarray(im, float).ravel() / 255.0, 3 * (b - a) / t["r"]]
            ctx = lambda j: toks[j] if 0 <= j < n else "#"
            out.append(dict(tok=toks[k], v=v, f=t["f"], n1=ctx(k + 1), n2=ctx(k + 2), p1=ctx(k - 1), p2=ctx(k - 2)))
    return out


def mi(a, b):
    """Información mutua (bits) entre dos listas de etiquetas."""
    n = len(a)
    ca, cb, cab = Counter(a), Counter(b), Counter(zip(a, b))
    return sum(c / n * np.log2(c * n / (ca[x] * cb[y])) for (x, y), c in cab.items())


def cmi(g, x2, x1):
    """I(g; x2 | x1) = sum_x1 p(x1) I(g; x2 | x1)."""
    n = len(g); tot = 0.0
    idx = defaultdict(list)
    for i, s in enumerate(x1):
        idx[s].append(i)
    for s, ii in idx.items():
        if len(ii) < 5:
            continue
        tot += len(ii) / n * mi([g[i] for i in ii], [x2[i] for i in ii])
    return tot


def agrupa(X, k=2, seed=0):
    Xc = X - X.mean(0)
    U, S, Vt = np.linalg.svd(Xc, full_matrices=False)
    Z = Xc @ Vt[:10].T
    rng = np.random.default_rng(seed)
    best = None
    for rep in range(5):
        C = Z[rng.choice(len(Z), k, replace=False)]
        for _ in range(50):
            lab = ((Z[:, None] - C[None]) ** 2).sum(2).argmin(1)
            C2 = np.array([Z[lab == j].mean(0) if (lab == j).any() else C[j] for j in range(k)])
            if np.allclose(C2, C):
                break
            C = C2
        inercia = ((Z - C[lab]) ** 2).sum()
        if best is None or inercia < best[0]:
            best = (inercia, lab)
    return best[1]


def espacio_lda(ins, fusion=None, dims=12):
    """Discriminante lineal entrenado con TODOS los tipos (≥ 40 ejemplos); `fusion` = pareja que se entrena como UNA etiqueta
    (para el control: el espacio no ha visto esa distinción). Devuelve la proyección W (features -> dims)."""
    lab = [d["tok"] for d in ins]
    if fusion:
        lab = [fusion[0] if l in fusion else l for l in lab]
    cnt = Counter(lab)
    keep = [i for i, l in enumerate(lab) if cnt[l] >= 40]
    X = np.array([ins[i]["v"] for i in keep]); L = np.array([lab[i] for i in keep])
    pag = np.array([ins[i]["f"] for i in keep])
    for f in set(pag):
        X[pag == f] -= X[pag == f].mean(0)
    mu = X.mean(0); Sw = np.zeros((X.shape[1],) * 2); Sb = np.zeros_like(Sw)
    for c in set(L):
        Xc = X[L == c]; mc = Xc.mean(0)
        Sw += (Xc - mc).T @ (Xc - mc); Sb += len(Xc) * np.outer(mc - mu, mc - mu)
    Sw = Sw / len(X) + 0.05 * np.eye(len(Sw)); Sb /= len(X)
    ev, V = np.linalg.eig(np.linalg.solve(Sw, Sb))
    o = np.argsort(-ev.real)[:dims]
    return V[:, o].real


def prueba(ins, nperm=500, seed=0, W=None):
    """ins: instancias de UN tipo (o pareja juntada). Devuelve grupos y las pruebas condicionadas."""
    X = np.array([d["v"] for d in ins])
    pag = np.array([d["f"] for d in ins])
    for f in set(pag):                                    # quitar la media de la página
        X[pag == f] -= X[pag == f].mean(0)
    if W is not None:
        X = X @ W
    g = agrupa(X)
    rng = np.random.default_rng(seed)
    res = {}
    for nombre, c2, c1 in (("despues", "n2", "n1"), ("antes", "p2", "p1")):
        x2 = [d[c2] for d in ins]
        x1 = [f"{d[c1]}|{d['f']}" for d in ins]
        obs = cmi(list(g), x2, x1)
        estr = defaultdict(list)
        for i, s in enumerate(x1):
            estr[s].append(i)
        nulos = []
        for _ in range(nperm):
            gp = g.copy()
            for ii in estr.values():
                gp[ii] = gp[rng.permutation(ii)]
            nulos.append(cmi(list(gp), x2, x1))
        nulos = np.array(nulos)
        res[nombre] = dict(cmi=obs, nulo=float(nulos.mean()), z=float((obs - nulos.mean()) / (nulos.std() + 1e-12)),
                           p=float(((nulos >= obs).sum() + 1) / (nperm + 1)))
    return g, res


def main():
    T, segs, med = G.pipeline()
    ins = instancias(segs)
    por = defaultdict(list)
    for d in ins:
        por[d["tok"]].append(d)
    salida = {"control": {}, "voynich": {}}
    print("\nCONTROL POSITIVO (dos glifos distintos juntados como uno):")
    for a, b in (("ch", "sh"), ("k", "t"), ("a", "o"), ("r", "s"), ("e", "i"), ("d", "l")):
        L = por[a] + por[b]
        verdad = np.array([d["tok"] == a for d in L])
        g, res = prueba(L, W=espacio_lda(ins, fusion=(a, b)))
        pureza = max(np.mean(g == verdad), np.mean(g != verdad))
        # información REAL de la distinción a/b con el mismo método (cota superior de lo detectable)
        _, res_v = prueba_etiquetas(L, verdad.astype(int))
        print(f"  {a}+{b} ({len(L)}): pureza de los grupos {pureza:.0%} | grupos: después z={res['despues']['z']:.1f} p={res['despues']['p']:.3f}, "
              f"antes z={res['antes']['z']:.1f} p={res['antes']['p']:.3f} | etiqueta real: después z={res_v['despues']['z']:.1f}, antes z={res_v['antes']['z']:.1f}")
        salida["control"][f"{a}+{b}"] = dict(n=len(L), pureza=float(pureza), grupos=res, etiqueta_real=res_v)
    Wtodo = espacio_lda(ins)
    print("\nVOYNICH (cada tipo en 2 grupos de forma, espacio discriminante de todos los tipos):")
    for tok, L in sorted(por.items(), key=lambda kv: -len(kv[1])):
        if len(L) < 300:
            continue
        g, res = prueba(L, W=Wtodo)
        tam = np.bincount(g)
        print(f"  {tok} ({len(L)}; grupos {tam[0]}/{tam[1]}): después z={res['despues']['z']:.1f} p={res['despues']['p']:.3f}, "
              f"antes z={res['antes']['z']:.1f} p={res['antes']['p']:.3f}")
        salida["voynich"][tok] = dict(n=len(L), grupos=tam.tolist(), **res)
    (OUT / "variantes.json").write_text(json.dumps(salida, ensure_ascii=False, indent=1))
    print("guardado", OUT / "variantes.json")


def prueba_etiquetas(L, g, nperm=300, seed=0):
    """La misma prueba condicionada con una etiqueta dada (para el control: ¿cuánta información tiene la distinción real?)."""
    rng = np.random.default_rng(seed)
    res = {}
    for nombre, c2, c1 in (("despues", "n2", "n1"), ("antes", "p2", "p1")):
        x2 = [d[c2] for d in L]
        x1 = [f"{d[c1]}|{d['f']}" for d in L]
        obs = cmi(list(g), x2, x1)
        estr = defaultdict(list)
        for i, s in enumerate(x1):
            estr[s].append(i)
        nulos = []
        for _ in range(nperm):
            gp = g.copy()
            for ii in estr.values():
                gp[ii] = gp[rng.permutation(ii)]
            nulos.append(cmi(list(gp), x2, x1))
        nulos = np.array(nulos)
        res[nombre] = dict(cmi=obs, z=float((obs - nulos.mean()) / (nulos.std() + 1e-12)), p=float(((nulos >= obs).sum() + 1) / (nperm + 1)))
    return g, res


if __name__ == "__main__":
    main()
