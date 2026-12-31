"""E128q · Juego de las 3 palabras con k = n (usuario 2026-12-31: "me da la sensación que el carácter ese de la k es una n (la que parece una pi
mayúscula)… intentemos jugar solo con estas 3 palabras. Iremos más rápido").

Clave SOLO de dos rótulos de la rueda de f67r2: okodar = W1 y ytodal = W2 (colisión o, d, a; 1 glifo de ytodal puede estar mal leído), con la
k FIJADA a una letra L. W1 recorre TODO el léxico de la lengua (sustitución con homófonos y hasta 2 glifos nulos), no una lista de cribs.
Validación en otolor|otodor, ytokar, otardy (leídos enteros con los 8 glifos; transcripción propia sobre la foto) = rótulos que salen palabra
(exacta 1 si ≥ 3 letras, a una letra 0,5 si ≥ 4; números romanos no cuentan).
CONTROL: lo mismo con k = cada una de las otras 23 letras (y k = nulo). Si n es la buena, debería quedar arriba de la tabla en
(a) la mejor validación, (b) la fracción de parejas (W1, W2) con validación ≥ 2. Sentido fwd y rev.
"""
import json
import os
import sys
from collections import defaultdict
from multiprocessing import Pool
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/analisis"))
import okodar_par as P  # noqa: E402
import okodar_primero as O  # noqa: E402
import okodar_rueda as RU  # noqa: E402
import okodar_tercera as T  # noqa: E402

FAM = "sustitucion"
LANGS = os.environ.get("LANGS", "la,la_rit,it,vec,osp_xv,osp_med,ca").split(",")
KU = (("k",), None)


def t(arg):
    lang, se = arg
    O.guard()
    lx = O.lexico(lang); tol = RU.Tol(lx, FAM)
    rev = se == "rev"
    g1 = P.G1[::-1] if rev else P.G1
    g2s = [g[::-1] if rev else g for g in P.variantes(P.G2)]
    C2 = P.claves2(g2s, FAM, [w for w in lx.pool if 3 <= len(w) <= 6])
    por_letra = defaultdict(lambda: dict(w1=0, pares=0, ge2=0, ge25=0, mejor=(-1, "", "", []),
                                         e_pares=0, e2=0, e3=0, e_mejor=(-1, "", "", [])))
    for w1 in lx.pool:
        if not 4 <= len(w1) <= 6:
            continue
        for k1 in O.claves(g1, w1, FAM):
            K1 = dict(k1)
            L = K1.get(KU)
            if L is None:
                continue
            L = L or "∅"
            d = por_letra[L]; d["w1"] += 1
            vistos = set()
            for w2, K2 in C2:
                if not P.compatibles(K1, K2):
                    continue
                v, lec = T.valida({**K1, **K2}, tol, rev)
                clave = (w2, tuple(lec))
                if clave in vistos:
                    continue
                vistos.add(clave)
                d["pares"] += 1
                if all(x for x in K1.values()) and all(x for x in K2.values()):   # ESTRICTO: sin nulos, solo palabras exactas
                    ex = sum(len(x) >= 3 and x in tol.base and not P.ROMANO.match(x) for x in lec)
                    d["e_pares"] += 1; d["e2"] += ex >= 2; d["e3"] += ex >= 3
                    if ex > d["e_mejor"][0]:
                        d["e_mejor"] = (ex, w1, w2, lec)
                    if ex >= 2:
                        d.setdefault("etop", []).append((ex, w1, w2, lec))
                d["ge2"] += v >= 2; d["ge25"] += v >= 2.5
                if v > d["mejor"][0]:
                    d["mejor"] = (v, w1, w2, lec)
                if v >= 2.5:
                    d.setdefault("top", []).append((v, w1, w2, lec))
    out = {}
    for L, d in por_letra.items():
        d["frac2"] = round(d["ge2"] / max(1, d["pares"]), 5)
        d["top"] = sorted(d.get("top", []), key=lambda x: -x[0])[:15]
        d["efrac2"] = round(d["e2"] / max(1, d["e_pares"]), 5)
        d["etop"] = sorted(d.get("etop", []), key=lambda x: -x[0])[:15]
        out[L] = d
    return dict(lang=lang, se=se, letras=out)


def main():
    tareas = [(l, s) for l in LANGS for s in ("fwd", "rev")]
    res = []
    with Pool(int(os.environ.get("NPROC", "3"))) as pool:
        for r in pool.imap_unordered(t, tareas):
            res.append(r)
            L = r["letras"]
            orden = sorted(L, key=lambda x: (-L[x]["mejor"][0], -L[x]["frac2"]))
            orden2 = sorted(L, key=lambda x: -L[x]["frac2"])
            n = L.get("n")
            print(f"{r['lang']:7s} {r['se']}: k=n mejor {n['mejor'] if n else '—'} | n puesto {orden.index('n') + 1 if n else '—'}/{len(L)} por mejor, "
                  f"{orden2.index('n') + 1 if n else '—'}/{len(L)} por fracción≥2 ({n['frac2'] if n else '—'}) | arriba: "
                  + ", ".join(f"{x}:{L[x]['mejor'][0]}" for x in orden[:5]), flush=True)
            oe = sorted(L, key=lambda x: (-L[x]["e_mejor"][0], -L[x]["efrac2"]))
            print(f"        ESTRICTO k=n {n['e_mejor'] if n else '—'} | n puesto {oe.index('n') + 1 if n else '—'}/{len(L)} | arriba: "
                  + ", ".join(f"{x}:{L[x]['e_mejor'][0]}/{L[x]['efrac2']}" for x in oe[:5]), flush=True)
    res.sort(key=lambda r: (r["lang"], r["se"]))
    json.dump(res, open(ROOT / "results/okodar_kn.json", "w"), ensure_ascii=False, indent=0, default=str)
    o = ["# E128q · Juego de las 3 palabras con k = n (okodar + ytodal → otolor/otodor, ytokar, otardy)", "",
         "Clave de okodar = W1 (todo el léxico, sustitución con homófonos y ≤ 2 nulos) y ytodal = W2 (1 glifo puede estar mal leído), con la k fija "
         "a una letra. Validación = rótulos de prueba que salen palabra (exacta 1, a una letra 0,5). Control: misma búsqueda con la k = cada una de las "
         "demás letras (∅ = nulo). El puesto de n entre todas es lo que cuenta.", ""]
    for r in res:
        L = r["letras"]
        orden = sorted(L, key=lambda x: (-L[x]["mejor"][0], -L[x]["frac2"]))
        orden2 = sorted(L, key=lambda x: -L[x]["frac2"])
        pn = orden.index("n") + 1 if "n" in L else None
        o += [f"## {r['lang']} {r['se']}", "",
              f"n: puesto {pn}/{len(L)} por mejor validación; {orden2.index('n') + 1 if 'n' in L else '—'}/{len(L)} por fracción de parejas ≥ 2.", "",
              "| k = | W1 | parejas | mejor | ≥ 2 | fracción ≥ 2 | ≥ 2,5 | mejor pareja (okodar + ytodal → otolor · ytokar · otardy) |", "|---|---|---|---|---|---|---|---|"]
        for x in orden:
            d = L[x]; v, w1, w2, lec = d["mejor"]
            o.append(f"| {'**n**' if x == 'n' else x} | {d['w1']} | {d['pares']} | {v} | {d['ge2']} | {d['frac2']} | {d['ge25']} | {w1} + {w2} → {' · '.join(lec)} |")
        oe = sorted(L, key=lambda x: (-L[x]["e_mejor"][0], -L[x]["efrac2"]))
        o += ["", f"ESTRICTO (sin glifos nulos, solo palabras exactas de ≥ 3 letras): n puesto {oe.index('n') + 1 if 'n' in L else '—'}/{len(L)}.", "",
              "| k = | parejas | exactas (máx. 3) | ≥ 2 | fracción ≥ 2 | 3/3 | mejor pareja |", "|---|---|---|---|---|---|---|"]
        for x in oe:
            d = L[x]; v, w1, w2, lec = d["e_mejor"]
            o.append(f"| {'**n**' if x == 'n' else x} | {d['e_pares']} | {v} | {d['e2']} | {d['efrac2']} | {d['e3']} | {w1} + {w2} → {' · '.join(lec)} |")
        if "n" in L and L["n"]["etop"]:
            o += ["", "Estricto, mejores parejas con k = n:", ""] + [f"- {w1} + {w2} → {' · '.join(lec)} ({v})" for v, w1, w2, lec in L["n"]["etop"]]
        if "n" in L and L["n"]["top"]:
            o += ["", "Mejores parejas con k = n:", ""] + [f"- {w1} + {w2} → {' · '.join(lec)} ({v})" for v, w1, w2, lec in L["n"]["top"]]
        o.append("")
    (ROOT / "results/okodar_kn.md").write_text("\n".join(o) + "\n")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "uno":
        import time
        t0 = time.time(); r = t((sys.argv[2], sys.argv[3]))
        L = r["letras"]
        for x in sorted(L, key=lambda x: (-L[x]["mejor"][0], -L[x]["frac2"])):
            print(x, L[x]["w1"], L[x]["pares"], L[x]["mejor"], L[x]["ge2"], L[x]["frac2"], "| E", L[x]["e_pares"], L[x]["e_mejor"], L[x]["e2"], L[x]["e3"])
        print(f"{time.time() - t0:.0f}s")
    else:
        main()
