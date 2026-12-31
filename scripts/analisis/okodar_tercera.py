"""E128p · Prueba con palabras de VALIDACIÓN (usuario 2026-12-31: "usa una tercera palabra como test… coges esas dos que tienen varias letras
comunes y compruebas que encaje en la tercera (que sea de la ruleta) y que sea transcripción propia").

La clave sale SOLO de okodar = W1 y ytodal = W2 (colisión: o, d, a compartidas; 1 glifo de ytodal puede estar mal leído). Con esos 8 glifos
(o k d a r y t l) quedan leídos ENTEROS, sin ningún glifo libre, tres rótulos de la misma rueda que no se han usado: otolor, ytokar, otardy.
Transcripción propia sobre la foto (Voynich-New-121.jpg, 2026-12-31): otardy y ytokar como ZL; otolor con el 4.º glifo dudoso (l o d) → se
prueban otolor y otodor. Puntuación de validación = rótulos que salen palabra de la lengua (exacta 1 si ≥ 3 letras, a una letra 0,5 si ≥ 4; mejor variante).
Por cada W1 (pistas abiertas, sustitución) el mejor W2; nulo = 50 señuelos W1' que encajan en okodar y leen el manuscrito igual o mejor, con su
mejor W2' → p = (1 + señuelos con validación ≥) / 51. Con y sin letra alta no cambia nada aquí (ningún rótulo de prueba empieza por galgo
salvo ytokar/ytodal por y, que no es letra alta).
"""
import json
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/analisis"))
import okodar_par as P  # noqa: E402
import okodar_primero as O  # noqa: E402
import okodar_rueda as RU  # noqa: E402
from okodar_crece import CANDS  # noqa: E402
from voynich.tokenize import tokenize  # noqa: E402

PRUEBA = [["otolor", "otodor"], ["ytokar"], ["otardy"]]
NDEC = 50


def valida(K, tol, rev):
    tot, lec = 0.0, []
    for vs in PRUEBA:
        best = (0.0, "")
        for x in vs:
            g = tuple(tokenize(x, "glyph"))
            g = g[::-1] if rev else g
            if all(((u,), None) in K for u in g):
                s = "".join(K[((u,), None)] for u in g)
                v = 0.0 if P.ROMANO.match(s) or len(s) < 3 else tol.val(s)   # con nulos los rótulos encogen a 2 letras y "aciertan" solos
                if v == 0.5 and len(s) < 4:
                    v = 0.0
                if v > best[0] or not best[1]:
                    best = (v, s)
        tot += best[0]; lec.append(best[1])
    return tot, lec


def mejor(w1, fam, g1, C2, tol, rev):
    K1s = [dict(k) for k in O.claves(g1, w1, fam)]
    best = (-1, None, None)
    for K1 in K1s:
        for w2, K2 in C2:
            if P.compatibles(K1, K2):
                v, lec = valida({**K1, **K2}, tol, rev)
                if v > best[0]:
                    best = (v, w2, lec)
    return best


def t(arg):
    lang, w1, fam, se = arg
    O.guard()
    lx = O.lexico(lang); tol = RU.Tol(lx, fam)
    rev = se == "rev"
    g1 = P.G1[::-1] if rev else P.G1
    g2s = [g[::-1] if rev else g for g in P.variantes(P.G2)]
    C2 = P.claves2(g2s, fam, [w for w in lx.pool if 3 <= len(w) <= 6])
    v, w2, lec = mejor(w1, fam, g1, C2, tol, rev)
    voc = O.vocab_voynich(True)
    voc = {(x[::-1] if rev else x): c for x, c in voc.items()}
    vs = {x: c for x, c in voc.items() if set(x) <= set(g1)}
    nl = [x for x in O.nulos_de(lx.pool, len(w1), 17 + len(w1), g1, fam) if x != w1]
    top = sorted(nl, key=lambda x: -O.puntua(g1, x, fam, vs, lx)[0])[:NDEC]
    dec = [(mejor(x, fam, g1, C2, tol, rev), x) for x in top]
    vals = np.array([d[0][0] for d in dec])
    pv = (1 + (vals >= v).sum()) / (len(vals) + 1)
    return dict(lang=lang, w1=w1, fam=fam, se=se, val=v, w2=w2, lecturas=lec, nulo=round(float(vals.mean()), 2), p=round(float(pv), 3),
                senuelos=[(x, d[1], d[0], d[2]) for d, x in sorted(dec, key=lambda r: -r[0][0])[:4]])


def main():
    tareas = [c for c in CANDS + [("la", "inicio", "sustitucion", "fwd"), ("la", "initio", "sustitucion", "fwd")] if c[2] == "sustitucion"]
    res = []
    with Pool(3) as pool:
        for r in pool.imap_unordered(t, tareas):
            res.append(r)
            print(f"{r['lang']:7s} {r['w1']:8s} {r['se']}: ytodal = {r['w2']} → otolor/ytokar/otardy = {' '.join(r['lecturas'])} "
                  f"validación {r['val']} (señuelos {r['nulo']}) p {r['p']} | {r['senuelos'][:2]}", flush=True)
    res.sort(key=lambda r: (r["p"], -r["val"]))
    json.dump(res, open(ROOT / "results/okodar_tercera.json", "w"), ensure_ascii=False, indent=0, default=str)
    o = ["# E128p · Validación con terceras palabras de la rueda (otolor, ytokar, otardy)", "",
         "Clave sacada solo de okodar = W1 y ytodal = W2; los tres rótulos de prueba quedan leídos enteros con ella. Validación = rótulos que salen "
         "palabra (exacta 1, a una letra 0,5). Frente a 50 señuelos W1' con su mejor W2'. Transcripción propia sobre la foto (otolor dudoso: también otodor).", "",
         f"{len(res)} pruebas; p ≤ 0,05 en {sum(r['p'] <= 0.05 for r in res)} (por azar ≈ {0.05 * len(res):.1f}).", "",
         "| lengua | okodar | ytodal | sentido | otolor · ytokar · otardy | validación | señuelos | p | mejores señuelos |", "|---|---|---|---|---|---|---|---|---|"]
    for r in res:
        o.append(f"| {r['lang']} | {r['w1']} | {r['w2']} | {r['se']} | {' · '.join(r['lecturas'])} | {r['val']} | {r['nulo']} | {r['p']:.3f} | "
                 + "; ".join(f"{a}+{b}: {' '.join(lc or [])} ({v})" for a, b, v, lc in r["senuelos"]) + " |")
    (ROOT / "results/okodar_tercera.md").write_text("\n".join(o) + "\n")


if __name__ == "__main__":
    main()
