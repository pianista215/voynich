"""E125 · COMBINATORIA DE LLULL: ¿las palabras son combinaciones de pocas casillas con alfabetos pequeños, como en las tablas del Ars?
Idea de la bitácora (2026-12-22, n.º 3; usuario 2026-12-30: "Adelante haz el Llull"). En el Ars de Llull las letras B-K son conceptos y se combinan
en tablas fijas de 2-3 elementos (36 casillas de 2 de 9, 84 columnas de 3 de 9...). Si el Voynich fuera eso, cada palabra = casilla1 + casilla2 (+ casilla3),
con pocos valores por casilla, casillas INDEPENDIENTES (todas las combinaciones se usan, como en una tabla completa) y, si se copió una tabla, palabras
seguidas que cambian UNA casilla cada vez (cuentakilómetros).
Método (igual para el Voynich, las lenguas y los controles):
  1. Troceo en K = 2 o 3 casillas que aprende el propio texto (tipo Morfessor: coste de los tokens con casillas independientes + coste del léxico de
     casillas), sobre las palabras que salen ≥ 2 veces.
  2. Medidas: valores que cubren el 90 % de los tokens en cada casilla; correlación total TC = Σ H(casilla) − H(palabra) frente a la que daría el MISMO
     troceo con casillas independientes y el mismo número de tokens (TC/TC_indep ≈ 1 en una tabla de Llull); relleno de la tabla de los valores
     frecuentes (casillas que cubren el 80 %) frente al relleno esperado si fueran independientes.
  3. Orden: pares de palabras seguidas en la línea que comparten todas las casillas menos una, frente a la 2.ª palabra tomada de otra línea cercana
     (sin suponer el orden de las páginas, decisión 14).
Controles positivos: texto de Llull sintético (9 conceptos por casilla, cada concepto escrito con 1-3 letras), sorteado y copiado de una tabla en orden.
Con y sin letra alta (decisión 16); secciones B y A; tokenización glyph y eva. Uso: .venv/bin/python scripts/analisis/llull.py -> results/llull.md
"""
import os
import sys
from collections import Counter, defaultdict
from itertools import combinations
from math import log2
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from voynich import pareja  # noqa: E402
from voynich.tokenize import tokenize  # noqa: E402


# ------------------------------------------------------------------ troceo en casillas
def splits(n, K):
    """Maneras de partir una palabra de n símbolos en K trozos NO vacíos (si n < K, los últimos trozos quedan vacíos)."""
    if n < K:
        return [tuple(range(1, n + 1)) + (n,) * (K - 1 - n)] if n >= 1 else []
    if K == 2:
        return [(k,) for k in range(1, n)]
    return [(a, b) for a in range(1, n - 1) for b in range(a + 1, n)]


def partes(w, cut):
    pts = (0,) + cut + (len(w),)
    return tuple(w[pts[i]:pts[i + 1]] for i in range(len(pts) - 1))


def coste(seg, cnt, K, nsym):
    """Longitud de descripción: tokens con casillas independientes + léxico de valores de casilla."""
    N = sum(cnt.values())
    C = [Counter() for _ in range(K)]
    for w, s in seg.items():
        for i, v in enumerate(s):
            C[i][v] += cnt[w]
    tok = -sum(f * log2(f / N) for c in C for f in c.values())
    lex = sum((len(v) + 1) * log2(nsym + 1) for c in C for v in c)
    return tok + lex


def em(cnt, K, iters=40):
    """EM blando desde reparto uniforme (los valores que comparten muchas palabras ganan), luego Viterbi."""
    ws = [w for w in cnt if splits(len(w), K)]
    P = [[partes(w, c) for c in splits(len(w), K)] for w in ws]
    p = [defaultdict(lambda: 1.0) for _ in range(K)]
    for _ in range(iters):
        C = [defaultdict(float) for _ in range(K)]
        for w, opts in zip(ws, P):
            sc = np.array([np.prod([p[i][v[i]] for i in range(K)]) for v in opts])
            sc = sc / sc.sum()
            for o, x in zip(opts, sc):
                for i in range(K):
                    C[i][o[i]] += cnt[w] * x
        p = []
        for i in range(K):
            t = sum(C[i].values())
            p.append(defaultdict(float, {v: f / t for v, f in C[i].items()}))
    return {w: max(opts, key=lambda o: np.prod([p[i][o[i]] for i in range(K)])) for w, opts in zip(ws, P)}


def pule(cnt, K, nsym, seg, passes=8, seed=0):
    """Mejora voraz palabra a palabra del coste MDL (tipo Morfessor)."""
    rng = np.random.default_rng(seed)
    ws = list(seg)
    N = sum(cnt.values())
    lex = log2(nsym + 1)
    C = [Counter() for _ in range(K)]
    for w in ws:
        for i, v in enumerate(seg[w]):
            C[i][v] += cnt[w]
    for _ in range(passes):
        cambios = 0
        for j in rng.permutation(len(ws)):
            w = ws[j]
            cw = cnt[w]
            for i, v in enumerate(seg[w]):
                C[i][v] -= cw
                if C[i][v] == 0:
                    del C[i][v]
            best, bc = None, 1e18
            for c in splits(len(w), K):
                pt = partes(w, c)
                cost = 0.0
                for i, v in enumerate(pt):
                    f = C[i].get(v, 0)
                    cost -= cw * log2((f + cw) / N)
                    if f == 0:
                        cost += (len(v) + 1) * lex
                if cost < bc:
                    best, bc = pt, cost
            cambios += best != seg[w]
            seg[w] = best
            for i, v in enumerate(best):
                C[i][v] += cw
        if not cambios:
            break
    return seg


def trocea(cnt, K, nsym):
    """Mejor troceo (menor longitud de descripción) entre: EM + pulido, y cortes por longitud + pulido."""
    cands = []
    cands.append(pule(cnt, K, nsym, em(cnt, K)))
    seg = {}
    for w in cnt:
        sp = splits(len(w), K)
        if sp:
            seg[w] = partes(w, sp[len(sp) // 2])
    cands.append(pule(cnt, K, nsym, seg, seed=1))
    return min(cands, key=lambda s: coste(s, cnt, K, nsym))


def H(c):
    n = sum(c.values())
    return -sum(v / n * log2(v / n) for v in c.values() if v)


def cubre(c, frac):
    n, s = sum(c.values()), 0
    for k, (_, v) in enumerate(c.most_common(), 1):
        s += v
        if s >= frac * n:
            return k
    return len(c)


def mide(tokens, K, nsym, rng):
    cnt = Counter(tokens)
    cnt = Counter({w: c for w, c in cnt.items() if c >= 2})
    seg = trocea(cnt, K, nsym)
    cnt = Counter({w: cnt[w] for w in seg})
    N = sum(cnt.values())
    marg = [Counter() for _ in range(K)]
    joint = Counter()
    for w, c in cnt.items():
        s = seg[w]
        joint[s] += c
        for i in range(K):
            marg[i][s[i]] += c
    tc = sum(H(m) for m in marg) - H(joint)
    # mismo troceo, casillas independientes, mismo N (sesgo de muestra pequeña)
    tci = []
    for _ in range(3):
        cols = []
        for m in marg:
            vals = list(m)
            p = np.array([m[v] for v in vals], float)
            cols.append([vals[x] for x in rng.choice(len(vals), N, p=p / p.sum())])
        j = Counter(zip(*cols))
        mm = [Counter(col) for col in cols]
        tci.append(sum(H(m) for m in mm) - H(j))
    tci = float(np.mean(tci))
    # relleno de la tabla de valores frecuentes (cubren el 80 %, máx. 25 por casilla)
    top = [[v for v, _ in m.most_common(min(25, cubre(m, 0.8)))] for m in marg]
    celdas = list(np.array(np.meshgrid(*[range(len(t)) for t in top], indexing="ij")).reshape(K, -1).T)
    pr = [np.array([marg[i][v] / N for v in top[i]]) for i in range(K)]
    obs = esp = 0.0
    for cel in celdas:
        key = tuple(top[i][cel[i]] for i in range(K))
        obs += joint.get(key, 0) > 0
        p = np.prod([pr[i][cel[i]] for i in range(K)])
        esp += 1 - (1 - p) ** N
    # cuasi-independencia: con las casillas vacías como prohibidas (tabla de Llull parcial), ¿las usadas salen en proporción al producto de márgenes?
    T = np.zeros([len(t) for t in top])
    idx = [{v: k for k, v in enumerate(t)} for t in top]
    for key, c in joint.items():
        if all(key[i] in idx[i] for i in range(K)):
            T[tuple(idx[i][key[i]] for i in range(K))] += c
    kl, kl0 = cuasi(T, rng)
    tabla = "×".join(str(len(t)) for t in top)
    return {"N": N, "tipos": len(cnt), "v90": "/".join(str(cubre(m, 0.9)) for m in marg),
            "tc": tc, "tci": tci, "ratio_tc": tc / tci if tci > 0 else float("nan"),
            "tabla": tabla, "relleno": obs / len(celdas), "relleno_esp": esp / len(celdas), "kl": kl, "kl0": kl0,
            "ej": " ".join("·".join("".join(map(str, x)) or "∅" for x in seg[w]) for w, _ in cnt.most_common(8)),
            "seg": seg}


def ipf(T, iters=200):
    m = (T > 0).astype(float)
    m *= T.sum() / m.sum()
    K = T.ndim
    for _ in range(iters):
        for ax in range(K):
            oth = tuple(a for a in range(K) if a != ax)
            obj = T.sum(axis=oth)
            cur = m.sum(axis=oth)
            f = np.divide(obj, cur, out=np.zeros_like(obj), where=cur > 0)
            sh = [1] * K
            sh[ax] = -1
            m *= f.reshape(sh)
    return m


def kl_de(T, m):
    n = T.sum()
    msk = T > 0
    return float((T[msk] / n * np.log2(T[msk] / m[msk])).sum())


def cuasi(T, rng, reps=5):
    """KL (bits/token) entre la tabla observada y el modelo de cuasi-independencia (casillas vacías = prohibidas), y lo que da
    una muestra del propio modelo con el mismo N (lo esperable si la tabla fuera de Llull parcial)."""
    m = ipf(T)
    kl = kl_de(T, m)
    p = (m / m.sum()).ravel()
    sim = []
    for _ in range(reps):
        S = rng.multinomial(int(T.sum()), p).reshape(T.shape).astype(float)
        sim.append(kl_de(S, ipf(S)))
    return kl, float(np.mean(sim))


def orden(lineas, seg, K, rng, reps=5):
    """Exceso de pares seguidos en la línea que comparten todas las casillas menos una (frente a otra línea cercana, misma posición)."""
    def una(a, b):
        sa, sb = seg.get(a), seg.get(b)
        if sa is None or sb is None or sa == sb:
            return None
        return sum(x == y for x, y in zip(sa, sb)) == K - 1

    def frac(pares):
        r = [x for x in (una(a, b) for a, b in pares) if x is not None]
        return (np.mean(r) if r else float("nan")), len(r)

    real, n = frac([(a, b) for ln in lineas for a, b in zip(ln, ln[1:])])
    nul = []
    for _ in range(reps):
        d = rng.choice([-8, -6, -4, -3, 3, 4, 6, 8], len(lineas))
        Q = []
        for i, ln in enumerate(lineas):
            j = i + d[i]
            if 0 <= j < len(lineas):
                Q += [(a, lineas[j][k + 1]) for k, a in enumerate(ln[:-1]) if k + 1 < len(lineas[j])]
        nul.append(frac(Q)[0])
    return real, float(np.mean(nul)), n


# ------------------------------------------------------------------ textos
def a_lineas(words, L=9):
    return [words[i:i + L] for i in range(0, len(words) - L + 1, L)]


def lengua(lid, n):
    w = (ROOT / f"data/lang/{lid}/corpus.txt").read_text().split()
    w = w[int(len(w) * 0.3):][:n]
    return a_lineas([tuple(x) for x in w])


def llull(n, K, rng, modo="sorteo", ncon=9, parcial=0.0):
    letras = list("abcdefghilmnopqrstuxyz")
    escr = [[tuple(rng.choice(letras, rng.integers(1, 4))) for _ in range(ncon)] for _ in range(K)]
    for e in escr:                                   # que cada concepto se escriba distinto dentro de su casilla
        while len(set(e)) < ncon:
            e[rng.integers(ncon)] = tuple(rng.choice(letras, 3))
    combos = [c for c in np.ndindex(*(ncon,) * K)]
    if modo == "tabla":                              # copia de tablas: combinaciones de K de 9 en orden, desde un punto al azar
        combos = list(combinations(range(ncon), K))
        out = []
        while len(out) < n:
            s = rng.integers(len(combos))
            out += combos[s:s + rng.integers(10, 40)]
        sel = out[:n]
    else:
        pz = [rng.dirichlet(np.ones(ncon) * 2) for _ in range(K)]
        prohib = set(map(tuple, (combos[i] for i in rng.choice(len(combos), int(parcial * len(combos)), replace=False))))
        sel = []
        while len(sel) < n:
            c = tuple(int(rng.choice(ncon, p=pz[i])) for i in range(K))
            if c not in prohib:
                sel.append(c)
    words = [tuple(x for i, ci in enumerate(c) for x in escr[i][ci]) for c in sel]
    return a_lineas(words)


def voynich(sec, esquema):
    return [[tuple(tokenize(x, esquema)) for x in ln if x] for ln in pareja.voynich_lines(sec)]


def main():
    rng = np.random.default_rng(1)
    textos = [("Llull 2 casillas, sorteo (control +)", lambda: llull(24000, 2, rng), 2),
              ("Llull 2 casillas de 20 valores, sorteo (control +)", lambda: llull(24000, 2, rng, ncon=20), 2),
              ("Llull 2 casillas, 30 % de combinaciones prohibidas", lambda: llull(24000, 2, rng, parcial=0.3), 2),
              ("Llull 3 casillas, sorteo (control +)", lambda: llull(24000, 3, rng), 3),
              ("Llull 3 casillas, 30 % de combinaciones prohibidas", lambda: llull(24000, 3, rng, parcial=0.3), 3),
              ("Llull 3 de 9 copiado de la tabla (control + del orden)", lambda: llull(24000, 3, rng, modo="tabla"), 3)]
    for lid in ("la", "it", "ca", "osp_xv", "fr", "gmh", "cs_old", "enm"):
        if (ROOT / f"data/lang/{lid}/corpus.txt").exists():
            textos.append((f"{lid} (24.000 palabras)", lambda lid=lid: lengua(lid, 24000), None))
    for sm in ("", "1"):
        for sec in ("B", "A"):
            for esq in ("glyph", "eva"):
                def f(sec=sec, esq=esq, sm=sm):
                    if sm:
                        os.environ["VMS_SIN_MAYUS"] = "1"
                    else:
                        os.environ.pop("VMS_SIN_MAYUS", None)
                    r = voynich(sec, esq)
                    os.environ.pop("VMS_SIN_MAYUS", None)
                    return r
                textos.append((f"Voynich {sec} {esq} {'sin' if sm else 'con'} letra alta", f, None))
    o = ["# E125 · Combinatoria de Llull: ¿palabras = combinaciones de pocas casillas independientes?", "",
         "Troceo en K casillas aprendido del texto (palabras con ≥ 2 apariciones). v90 = valores que cubren el 90 % de los tokens en cada casilla.",
         "TC = correlación total entre casillas (bits); TC_ind = la que da el mismo troceo con casillas independientes y el mismo N (sesgo de muestra).",
         "Tabla de Llull: TC/TC_ind ≈ 1 y relleno ≈ esperado. Orden: pares seguidos que cambian UNA sola casilla, real frente a otra línea cercana.", "",
         "Cuasi-independencia: KL (bits/token) entre la tabla de valores frecuentes y el producto de márgenes con las casillas vacías como prohibidas",
         "(tabla de Llull PARCIAL); KL_sim = lo que da una muestra de ese mismo modelo. Tabla de Llull parcial: KL ≈ KL_sim.", "",
         "| texto | K | tokens | tipos | v90 | TC | TC_ind | TC/TC_ind | tabla | relleno | esperado | KL cuasi / sim | una casilla: real / nulo | 8 más frecuentes |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for nom, gen, ks in textos:
        L = gen()
        toks = [w for ln in L for w in ln]
        nsym = len({s for w in toks for s in w})
        for K in ([ks] if ks else [2, 3]):
            r = mide(toks, K, nsym, rng)
            re_, nu, n = orden(L, r["seg"], K, rng)
            fila = (f"| {nom} | {K} | {r['N']} | {r['tipos']} | {r['v90']} | {r['tc']:.2f} | {r['tci']:.2f} | {r['ratio_tc']:.1f} | {r['tabla']} | "
                    f"{r['relleno']:.2f} | {r['relleno_esp']:.2f} | {r['kl']:.3f} / {r['kl0']:.3f} | {re_:.3f} / {nu:.3f} | {r['ej']} |")
            print(fila, flush=True)
            o.append(fila)
    (ROOT / "results/llull.md").write_text("\n".join(o) + "\n")


if __name__ == "__main__":
    main()
