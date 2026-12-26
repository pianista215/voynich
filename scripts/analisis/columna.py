"""E109: el glifo inicial de línea (a raíz de f58r, párrafo 3: E108). Tres preguntas, sobre TODO el manuscrito:

A. ¿Hay párrafos cuyo glifo inicial de línea se reduce a pocos tipos (como f58r par 3: solo y/o/s/d, ninguna q)?
   Por párrafo (≥ 10 líneas, sin la 1.ª): log-verosimilitud de sus iniciales con la distribución de su lengua (A/B) frente a simulaciones
   del mismo tamaño → p. ¿Cuántos párrafos salen raros y si sobran frente a lo esperado por azar?
B. ¿El glifo inicial es un ÍNDICE DE CLAVE por línea (como la letra índice del disco de Alberti)? Si lo fuera, las líneas con el mismo
   glifo inicial se parecerían entre sí (resto de la línea, sin su primera palabra) más que las de distinto glifo, dentro del mismo párrafo.
   Nulo: permutar los glifos iniciales dentro de cada párrafo. Control positivo: a cada glifo inicial se le asigna una permutación de 6 tipos
   de glifo (como E107) aplicada al resto de la línea.
C. ¿Las líneas son VERSOS con rima? Coincidencia del final (2 últimos glifos) entre líneas consecutivas (AABB) y a distancia 2 (ABAB),
   frente a distancias ≥ 3 en el mismo párrafo. Control positivo: un texto con pareados (versos latinos reales si los hay; si no, rima
   impuesta copiando el final de la línea anterior en un 30 % de las líneas).

Todo con y sin la letra alta inicial (decisión 16: solo afecta a la 1.ª línea de párrafo, que aquí se excluye en A y B; en C se informa
con y sin la 1.ª línea). Tokenización `glyph` (ch, sh, cth… = 1 glifo).

Uso: .venv/bin/python scripts/analisis/columna.py   → results/imagenes/columna.json
"""
from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(RAIZ / "scripts/analisis"))
from hoja58 import lee  # noqa: E402
from voynich.tokenize import tokenize  # noqa: E402

RNG = np.random.default_rng(108)


def tok(w):
    return tokenize(w.replace("?", ""), "glyph") if w.replace("?", "") else []


def parrafos(lz, vars_):
    P = defaultdict(list)
    for folio, n, p, ini, pal in lz:
        P[(folio, p)].append(dict(n=n, ini=ini, pal=pal))
    out = []
    for (folio, p), L in P.items():
        out.append(dict(folio=folio, p=p, L=vars_.get(folio, {}).get("L", "?"), lineas=sorted(L, key=lambda x: x["n"])))
    return out


# ---------- A
def prueba_A(pars, nsim=4000):
    dist = {}
    for lang in ("A", "B"):
        c = Counter()
        for P in pars:
            if P["L"] == lang:
                for l in P["lineas"][1:]:
                    t = tok(l["pal"][0])
                    if t:
                        c[t[0]] += 1
        tot = sum(c.values())
        dist[lang] = {g: k / tot for g, k in c.items()}
    filas = []
    for P in pars:
        if P["L"] not in dist:
            continue
        ini = [tok(l["pal"][0])[0] for l in P["lineas"][1:] if tok(l["pal"][0])]
        if len(ini) < 10:
            continue
        d = dist[P["L"]]
        gs = list(d); pr = np.array([d[g] for g in gs]); lp = np.log(pr)
        ix = {g: i for i, g in enumerate(gs)}
        obs = sum(lp[ix[g]] for g in ini)
        sims = lp[RNG.choice(len(gs), size=(nsim, len(ini)), p=pr)].sum(1)
        pval = float((sims <= obs).mean())
        # también: número de tipos distintos y proporción de q
        filas.append(dict(folio=P["folio"], p=P["p"], L=P["L"], n=len(ini), pval=pval, tipos=len(set(ini)),
                          q=sum(g == "q" for g in ini), col="".join(g[0] if len(g) == 1 else g[0].upper() for g in ini)))
    filas.sort(key=lambda r: r["pval"])
    N = len(filas)
    raros = sum(r["pval"] < 0.01 for r in filas)
    return dict(parrafos=N, p_menor_001=raros, esperados=round(0.01 * N, 1), top=filas[:15],
                f58r=[r for r in filas if r["folio"] in ("f58r", "f58v")], dist=dist)


# ---------- B
def vec(toks, tipos):
    c = Counter(toks)
    return np.array([c[t] for t in tipos], float)


def jsd(p, q):
    p = p / p.sum(); q = q / q.sum(); m = (p + q) / 2
    def kl(a, b):
        k = a > 0
        return float((a[k] * np.log2(a[k] / b[k])).sum())
    return 0.5 * kl(p, m) + 0.5 * kl(q, m)


def estad_B(grupos):
    """grupos: lista de (iniciales, matriz de vectores) por párrafo → media de (JSD distinto − JSD mismo) ponderada."""
    num = den = 0.0
    for ini, M, D in grupos:
        same = ini[:, None] == ini[None, :]
        iu = np.triu_indices(len(ini), 1)
        s, d = same[iu], ~same[iu]
        if s.sum() == 0 or d.sum() == 0:
            continue
        v = D[iu]
        num += (v[d].mean() - v[s].mean()) * len(ini)
        den += len(ini)
    return num / den if den else 0.0


def prueba_B(pars, positivo=False, nperm=300, lang=None):
    tipos_c = Counter()
    for P in pars:
        for l in P["lineas"][1:]:
            for w in l["pal"][1:]:
                tipos_c.update(tok(w))
    tipos = [t for t, k in tipos_c.most_common(25)]
    perm_por_ini = {}
    grupos = []
    for P in pars:
        if lang and P["L"] != lang:
            continue
        ls = [l for l in P["lineas"][1:] if len(l["pal"]) >= 3 and tok(l["pal"][0])]
        if len(ls) < 6:
            continue
        ini = np.array([tok(l["pal"][0])[0] for l in ls])
        V = []
        for l, g in zip(ls, ini):
            rest = [t for w in l["pal"][1:] for t in tok(w)]
            if positivo:
                if g not in perm_por_ini:
                    sel = RNG.choice(8, 6, replace=False)          # 6 de los 8 glifos más comunes
                    perm_por_ini[g] = {tipos[a]: tipos[b] for a, b in zip(sel, RNG.permutation(sel))}
                rest = [perm_por_ini[g].get(t, t) for t in rest]
            V.append(vec(rest, tipos) + 0.5)
        V = np.array(V)
        D = np.array([[jsd(a, b) for b in V] for a in V])
        grupos.append((ini, V, D))
    obs = estad_B(grupos)
    null = []
    for _ in range(nperm):
        null.append(estad_B([(RNG.permutation(i), V, D) for i, V, D in grupos]))
    null = np.array(null)
    return dict(parrafos=len(grupos), obs=obs, z=float((obs - null.mean()) / (null.std() + 1e-12)), p=float((null >= obs).mean()))


# ---------- C
def final(l, k=2):
    t = [x for w in l["pal"][-1:] for x in tok(w)]
    return tuple(t[-k:]) if len(t) >= k else None


def prueba_C(pars, con_primera=True, k=2, imponer=0.0):
    cnt = {1: [0, 0], 2: [0, 0], 3: [0, 0]}
    for P in pars:
        ls = P["lineas"] if con_primera else P["lineas"][1:]
        fs = [final(l, k) for l in ls]
        if imponer:
            fs = list(fs)
            for i in range(1, len(fs)):
                if fs[i - 1] and RNG.random() < imponer:
                    fs[i] = fs[i - 1]
        for i in range(len(fs)):
            for j in range(i + 1, len(fs)):
                if fs[i] is None or fs[j] is None:
                    continue
                d = min(j - i, 3)
                cnt[d][0] += fs[i] == fs[j]
                cnt[d][1] += 1
    r = {d: (a / b if b else 0, b) for d, (a, b) in cnt.items()}
    base = r[3][0]
    # z aproximado (binomial) de la diferencia con la base
    out = {}
    for d in (1, 2):
        p1, n1 = r[d]; p0, n0 = r[3]
        se = np.sqrt(p0 * (1 - p0) * (1 / n1 + 1 / n0)) + 1e-12
        out[f"d{d}"] = dict(tasa=round(p1, 4), n=n1, z=round(float((p1 - p0) / se), 2))
    out["base_d3+"] = dict(tasa=round(base, 4), n=r[3][1])
    return out


def main():
    lz, vars_ = lee(RAIZ / "data/raw/voynich/ZL3b-n.txt")
    pars = parrafos(lz, vars_)
    res = {}
    A = prueba_A(pars)
    res["A"] = A
    print(f"A) párrafos con iniciales raras (p<0,01): {A['p_menor_001']} de {A['parrafos']} (esperados por azar {A['esperados']})")
    for r in A["top"][:12]:
        print(f"   {r['folio']} par {r['p']} ({r['L']}) n={r['n']} p={r['pval']:.4f} tipos={r['tipos']} q={r['q']}  {r['col']}")
    for r in A["f58r"]:
        print(f"   hoja 58: {r['folio']} par {r['p']} n={r['n']} p={r['pval']:.4f} tipos={r['tipos']} q={r['q']} {r['col']}")
    res["B"] = {}
    for lang in (None, "A", "B"):
        b = prueba_B(pars, lang=lang); bp = prueba_B(pars, positivo=True, lang=lang)
        res["B"][lang or "todo"] = dict(real=b, positivo=bp)
        print(f"B) índice de clave por glifo inicial [{lang or 'todo'}]: real z={b['z']:+.2f} (p={b['p']:.3f}, {b['parrafos']} párrafos) | "
              f"control positivo z={bp['z']:+.2f}")
    res["C"] = {}
    for cp in (True, False):
        for k in (1, 2):
            c = prueba_C(pars, cp, k); cpos = prueba_C(pars, cp, k, imponer=0.3)
            res["C"][f"primera={cp},k={k}"] = dict(real=c, positivo=cpos)
            print(f"C) rima (k={k}, con 1.ª línea={cp}): consecutivas {c['d1']['tasa']:.4f} (z={c['d1']['z']:+.1f}), a 2 {c['d2']['tasa']:.4f} "
                  f"(z={c['d2']['z']:+.1f}), base {c['base_d3+']['tasa']:.4f} | positivo consecutivas z={cpos['d1']['z']:+.1f}")
    (RAIZ / "results/imagenes/columna.json").write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str))


if __name__ == "__main__":
    main()
