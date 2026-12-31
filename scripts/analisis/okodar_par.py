"""E128o · Dos cunas a la vez: okodar = W1 y ytodal = W2 con UNA clave (usuario 2026-12-31: "usar esa [ytodal, cara clara de arriba] y la de
inicio, que son muy similares, para buscar una combinación"; propuso unicum / animal).

okodar y ytodal comparten o, d, a: la clave de W1 deja ytodal en [y][t]·W1(o)·W1(d)·W1(a)·[l]. Para cada candidata W1 de E128k (pistas abiertas) se
buscan TODAS las palabras W2 de la lengua que leen ytodal con una clave compatible (misma familia; tolerancia de 1 glifo mal leído en ytodal,
decisión 17: esa posición queda libre). Con la clave conjunta (8 glifos) se leen las palabras del manuscrito hechas solo con esos glifos y se
cuentan las que salen palabra de la lengua. Estadístico = mejor par (W1, W2) − W1 sola: lo que AÑADE la segunda cuna.
Nulo: 50 señuelos W1' que encajan en okodar y leen el manuscrito igual o mejor que W1 (los de más tokens entre 200), con su mejor W2' buscada igual
→ p = (1 + señuelos con ganancia ≥) / 51. Familias: sustitución (homófonos, nulos), abreviada y posicional. Con y sin letra alta.
Uso: nice -n 10 .venv/bin/python -u scripts/analisis/okodar_par.py [cp]
"""
import json
import re
import sys
import time
from collections import Counter
from multiprocessing import Pool
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/analisis"))
import okodar_primero as O  # noqa: E402
from okodar_crece import CANDS  # noqa: E402
from voynich.tokenize import tokenize  # noqa: E402

NDEC = 50
FAMS = ("sustitucion", "abreviada", "posicional")
G1 = tuple(tokenize("okodar", "glyph"))
G2 = tuple(tokenize("ytodal", "glyph"))
EXTRA = {"sustitucion": [], "abreviada": [], "posicional": []}


def variantes(g2):
    """ytodal tal cual y con cada posición libre (glifo mal leído): ('*j',) no aparece en ninguna otra palabra."""
    return [g2] + [g2[:j] + (f"*{j}",) + g2[j + 1:] for j in range(len(g2))]


def compatibles(K1, K2):
    return all(K1[u] == s for u, s in K2.items() if u in K1)


ROMANO = re.compile(r"^m*(c[md]|d?c{0,3})(x[cl]|l?x{0,3})(i[xuv]|[uv]?i{0,3})$")   # ii, iii, xl, di… del corpus son números: no cuentan


def puntua_K(K, voc, lx, fam, excl):
    pos = O.FAM[fam]["pos"]; tok = 0; ej = Counter()
    for v, c in voc.items():
        if v in excl:
            continue
        ls = [s for s in O.lecturas(v, K, pos) if lx.es(s, fam) and not ROMANO.match(s)]
        if ls:
            tok += c; ej[ls[0]] += c
    return tok, ej


def claves2(g2s, fam, pool2):
    """Todas las (W2, clave de ytodal) de la lengua, una vez por tarea (no dependen de W1)."""
    out = []
    for w2 in pool2:
        for g2 in g2s:
            for k2 in O.claves(g2, w2, fam):
                out.append((w2, {u: v for u, v in k2 if not u[0][0].startswith("*")}))
    return out


def mejor_par(w1, fam, g1, g2, voc_all, lx, C2, cache):
    """-> (puntuación W1 sola, (mejor puntuación par, W2, clave, ejemplos)). C2 = claves2(...); cache: clave conjunta -> puntuación."""
    K1s = [dict(k) for k in O.claves(g1, w1, fam)]
    if not K1s:
        return None
    glif1 = set(g1)
    voc1 = {v: c for v, c in voc_all.items() if set(v) <= glif1}
    solo = max(puntua_K(K, voc1, lx, fam, {g1})[0] for K in K1s)
    voc12 = {v: c for v, c in voc_all.items() if set(v) <= glif1 | set(g2)}
    best = (solo, None, None, None)
    for K1 in K1s:
        for w2, K2 in C2:
            if not compatibles(K1, K2):
                continue
            K = {**K1, **K2}
            fk = frozenset(K.items())
            if fk not in cache:
                cache[fk] = puntua_K(K, voc12, lx, fam, {g1, g2})
            t, ej = cache[fk]
            if t > best[0]:
                best = (t, w2, K, ej.most_common(8))
    return solo, best


def t(arg):
    (lang, w1, fam, se), quita = arg
    O.guard()
    lx = O.lexico(lang)
    voc = O.vocab_voynich(quita)
    if se == "rev":
        voc = Counter({v[::-1]: c for v, c in voc.items()})
    g1 = G1[::-1] if se == "rev" else G1
    g2s = [g[::-1] if se == "rev" else g for g in variantes(G2)]
    pool2 = [w for w in lx.pool if 3 <= len(w) <= (8 if O.FAM[fam]["abr"] else 6)]
    t0 = time.time()
    C2 = claves2(g2s, fam, pool2); cache = {}
    r = mejor_par(w1, fam, g1, g2s[0], voc, lx, C2, cache)
    if r is None:
        return None
    solo, (par, w2, K, ej) = r
    # señuelos: W1' que encajan en okodar y leen igual o mejor que W1 sola
    nl = [x for x in O.nulos_de(lx.pool, len(w1), 17 + len(w1), g1, fam) if x != w1]
    vs = {v: c for v, c in voc.items() if set(v) <= set(g1)}
    top = sorted(nl, key=lambda x: -O.puntua(g1, x, fam, vs, lx)[0])[:NDEC]
    gan = []
    for x in top:
        rx = mejor_par(x, fam, g1, g2s[0], voc, lx, C2, cache)
        if rx:
            gan.append((rx[1][0] - rx[0], x, rx[1][1]))
    g_real = par - solo
    pv = (1 + sum(g >= g_real for g, _, _ in gan)) / (len(gan) + 1)
    return dict(lang=lang, w1=w1, fam=fam, se=se, quita=quita, solo=solo, par=par, w2=w2, ganancia=g_real, p=round(pv, 3),
                clave={"".join(u[0]) + ("" if u[1] is None else "_" + u[1]): s for u, s in (K or {}).items()},
                ejemplos=ej, senuelos=sorted(gan, reverse=True)[:5], gan_nulo=round(float(np.mean([g for g, _, _ in gan])), 1) if gan else None,
                seg=round(time.time() - t0))


def t_cp(arg):
    """Control positivo: texto real (~37 000 palabras) cifrado por sustitución (O.cifra_control); W1 y W2 = dos palabras de 5-7 letras del texto
    que comparten ≥ 2 letras (como okodar/ytodal comparten o, d, a). Misma prueba: W1 verdadera dada, W2 buscada en todo el léxico."""
    lang, seed = arg
    O.guard()
    fam = "sustitucion"
    txt = (ROOT / f"data/lang/{lang}/corpus.txt").read_text().split()
    r = np.random.default_rng([seed, 77])
    ini = int(r.integers(0, len(txt) - 40000)); trozo = txt[ini:ini + 37000]
    lx = O.Lex(Counter(txt[:ini] + txt[ini + 37000:]))
    enc = O.cifra_control(trozo, fam, r)
    cnt = Counter(trozo)
    voc = Counter()
    for w, k in cnt.items():
        voc[enc(w)] += k
    elig = [w for w, k in cnt.items() if 5 <= len(w) <= 7 and 2 <= k <= 6 and w in lx.lex]
    r.shuffle(elig)
    w1 = elig[0]
    w2 = next(w for w in elig[1:] if len(set(w) & set(w1)) >= 2 and len(set(w) - set(w1)) >= 2)
    g1, g2 = enc(w1), enc(w2)
    g2s = variantes(g2)
    pool2 = [w for w in lx.pool if 3 <= len(w) <= 6]
    C2 = claves2(g2s, fam, pool2); cache = {}
    solo, (par, w2h, K, ej) = mejor_par(w1, fam, g1, g2, voc, lx, C2, cache)
    nl = [x for x in O.nulos_de(lx.pool, len(w1), 17 + len(w1), g1, fam) if x != w1]
    vs = {v: c for v, c in voc.items() if set(v) <= set(g1)}
    top = sorted(nl, key=lambda x: -O.puntua(g1, x, fam, vs, lx)[0])[:NDEC]
    gan = [rx[1][0] - rx[0] for rx in (mejor_par(x, fam, g1, g2, voc, lx, C2, cache) for x in top) if rx]
    pv = (1 + sum(g >= par - solo for g in gan)) / (len(gan) + 1)
    return (f"CP {lang} semilla {seed}: W1 {w1} ({cnt[w1]}×), W2 verdadera {w2} ({cnt[w2]}×) → encontrada {w2h}; sola {solo} par {par} "
            f"ganancia {par - solo} (señuelos {np.mean(gan):.0f} ± {np.std(gan):.0f}, n={len(gan)}) p {pv:.3f} {'RECUPERADA' if pv <= 0.05 else 'no'}")


def main():
    tareas = [((lang, w, fam, se), q) for lang, w, fam, se in CANDS + [("la", "inicio", "sustitucion", "fwd"), ("la", "initio", "sustitucion", "fwd")]
              for q in (True, False) if fam in FAMS]
    res = []
    with Pool(3) as pool:
        for r in pool.imap_unordered(t, tareas):
            if not r:
                continue
            res.append(r)
            print(f"{r['lang']:7s} {r['w1']:8s} {r['fam']:11s} {r['se']} {'sin' if r['quita'] else 'con'}: sola {r['solo']} → par {r['par']} "
                  f"con ytodal = {r['w2']} (ganancia {r['ganancia']}, señuelos {r['gan_nulo']}) p {r['p']} {r['seg']}s | {r['ejemplos'][:6]}", flush=True)
    res.sort(key=lambda r: (r["p"], -r["ganancia"]))
    json.dump(res, open(ROOT / "results/okodar_par.json", "w"), ensure_ascii=False, indent=0, default=str)
    o = ["# E128o · okodar = W1 y ytodal = W2 con una sola clave", "",
         "Ganancia = tokens del manuscrito leídos como palabra con la clave conjunta (8 glifos) − con la de W1 sola. Frente a 50 señuelos W1' que "
         f"encajan en okodar y leen igual o mejor, con su mejor W2' buscada igual. {len(res)} pruebas: p ≤ 0,05 en "
         f"{sum(r['p'] <= 0.05 for r in res)} (por azar ≈ {0.05 * len(res):.1f}).", "",
         "| lengua | W1 (okodar) | familia | sentido | letra alta | W1 sola | par | W2 (ytodal) | ganancia | señuelos (media) | p | clave | lecturas | mejores señuelos |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in res:
        o.append(f"| {r['lang']} | {r['w1']} | {r['fam']} | {r['se']} | {'quitada' if r['quita'] else 'puesta'} | {r['solo']} | {r['par']} | {r['w2']} | "
                 f"{r['ganancia']} | {r['gan_nulo']} | {r['p']:.3f} | {' '.join(f'{u}→{s or chr(8709)}' for u, s in r['clave'].items())} | "
                 + ", ".join(f"{s} {c}" for s, c in r["ejemplos"]) + " | " + "; ".join(f"{x}+{y} {g}" for g, x, y in r["senuelos"]) + " |")
    (ROOT / "results/okodar_par.md").write_text("\n".join(o) + "\n")


if __name__ == "__main__":
    if sys.argv[1:] == ["cp"]:
        with Pool(3) as pool:
            for x in pool.imap_unordered(t_cp, [(l, s) for l in ("la", "it", "osp_xv") for s in (1, 2, 3)]):
                print(x, flush=True)
    else:
        main()
