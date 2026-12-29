"""E121 · Criba sin clave de la cifra de SELECTOR (voynich/selector.py). ¿Puede lo seleccionado ser letra a letra?
Una sustitución (simple u homofónica) no baja la entropía: H1(seleccionado) >= H1(claro). Se compara con la lengua de
MENOS entropía (19 lenguas + abreviadas + sin vocales) en trozos del mismo largo. También H2 (condicional), la parte
de relleno (debe ser repetitiva) y la misma regla sobre un control de Markov (¿la selección es especial o da igual?).
Con y sin letra alta (decisión 16), secciones B y A, troceos glyph y eva. Control positivo: latín plantado con la regla.
Uso: nice -n 5 .venv/bin/python -W ignore scripts/analisis/selector_criba.py   -> results/selector_criba.jsonl/.md
     ... selector_criba.py --raros   (corchetes con un glifo RARO de inicio o fin; registros con "raro": true)
"""
import json
import os
import sys
import time
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from voynich import derivadas, pareja as p, selector as S  # noqa: E402
from voynich.gpu.safety import CpuGuard  # noqa: E402

OUT = ROOT / "results/selector_criba.jsonl"
MD = ROOT / "results/selector_criba.md"
LANGS = derivadas.BASE + derivadas.TODAS
guard = CpuGuard(yaml.safe_load((ROOT / "config/search.yaml").read_text()).get("cpu_safety"), aux=True)


def nb(n):  # largo agrupado (la entropía estimada cambia despacio con el largo)
    return int(round(10 ** (round(np.log10(max(n, 10)) * 20) / 20)))


def mide(ws, r, ref_cache):
    s, nus, sel, tr = S.extrae(ws, r)
    N = len(s)
    if N < 500:
        return {"N": N}
    g, _, _ = S.aplana(ws)
    rell = [x for x, k in zip(g, sel) if not k]
    ref = S.referencia(nb(N), LANGS)
    m1 = min(v[0] for v in ref.values()); m2 = min(v[1] for v in ref.values())
    a1, a2 = S.h1(s), S.h2(s)
    return {"N": N, "frac": round(nus / len(g), 3), "tipos": len(set(s)), "H1": round(a1, 3), "H2": round(a2, 3),
            "refH1": round(m1, 3), "refH2": round(m2, 3), "lenH1": min(ref, key=lambda k: ref[k][0]),
            "m1": round(a1 - m1, 3), "m2": round(a2 - m2, 3), "mi": round(S.mi_exceso(s, tr), 3),
            "rellH2": round(S.h2(rell), 3) if len(rell) > 100 else None}


RAROS = "--raros" in sys.argv


def main():
    done = set()
    if OUT.exists():
        done = {json.loads(x)["id"] for x in OUT.read_text().splitlines()}
    fh = OUT.open("a")
    controles(fh, done)
    for sm in ("", "1"):
        if sm: os.environ["VMS_SIN_MAYUS"] = "1"
        else: os.environ.pop("VMS_SIN_MAYUS", None)
        for sch in ("glyph", "eva"):
            for sec in ("B", "A"):
                ws = S.palabras(p.voynich_lines(sec), sch)
                mk = S.markov_palabras(ws, 1)
                cab = f"{sch}/{sec}/{'sm' if sm else 'ma'}"
                t0 = time.time(); nuevos = []
                rs = S.reglas_raras(ws) if RAROS else S.reglas(ws)
                for r in rs:
                    cid = f"{cab}/{S.rid(r)}"
                    if cid in done:
                        continue
                    rec = {"id": cid, "cab": cab, "regla": S.nombre(r), "r": r, **({"raro": True} if RAROS else {}), **mide(ws, r, None)}
                    if rec["N"] >= 500:
                        c = mide(mk, r, None)
                        rec["markov"] = {k: c.get(k) for k in ("N", "H1", "H2", "m1", "mi")}
                    fh.write(json.dumps(rec, ensure_ascii=False) + "\n"); fh.flush(); nuevos.append(rec)
                    if (ROOT / "state/EMERGENCIA").exists():
                        sys.exit("EMERGENCIA")
                if RAROS:
                    print(f"{cab}: {len(rs)} reglas raras ({' '.join(S.raros(ws))}) {time.time()-t0:.0f}s", flush=True)
                    guard.after_launch(time.time() - t0, lambda: False)
                    continue
                # uniones: dos marcas, cada una con su desplazamiento (las 30 mejores reglas simples de marca)
                prev = [json.loads(x) for x in OUT.read_text().splitlines()]
                simples = [x for x in prev if x["cab"] == cab and x["r"]["k"] == "m" and not x["r"]["c"] and x["N"] >= 2000
                           and x["r"]["m"] != "#"]
                simples.sort(key=lambda x: -x["m1"])
                top = simples[:30]
                for i in range(len(top)):
                    for j in range(i + 1, len(top)):
                        if top[i]["r"]["m"] == top[j]["r"]["m"]:
                            continue
                        r = {"k": "u", "r": [top[i]["r"], top[j]["r"]]}
                        cid = f"{cab}/{S.rid(r)}"
                        if cid in done:
                            continue
                        rec = {"id": cid, "cab": cab, "regla": S.nombre(r), "r": r, **mide(ws, r, None)}
                        fh.write(json.dumps(rec, ensure_ascii=False) + "\n"); fh.flush()
                print(f"{cab}: {len(rs)} reglas {time.time()-t0:.0f}s", flush=True)
                guard.after_launch(time.time() - t0, lambda: False)
    os.environ.pop("VMS_SIN_MAYUS", None)
    informe()


def controles(fh, done):
    """Control positivo: latín escondido en el texto REAL de B con tres reglas; ¿la criba lo deja pasar?"""
    ws = S.palabras(p.voynich_lines("B"), "glyph")
    for r in ({"k": "m", "m": "o", "o": (1,), "c": False, "s": "pal"},
              {"k": "m", "m": "#", "o": (1,), "c": False, "s": "pal"},
              {"k": "m", "m": "ch", "o": (-1, 1), "c": False, "s": "flujo"},
              {"k": "b", "S": "q", "E": "y", "d": "dentro", "s": "flujo"},
              {"k": "m", "m": "#", "o": (-1, 1), "c": True, "s": "pal"},
              {"k": "m", "m": "o", "o": (1, 2), "c": True, "s": "flujo"}):
        for seed in (1, 2, 3):
            for lang in ("la", "it", "cs_old", "gmh", "cs_old_sv", "la_abr"):
                cid = f"control/{lang}/{seed}/{S.rid(r)}"
                if cid in done:
                    continue
                w2, _ = S.planta(ws, r, lang, seed=seed)
                rec = {"id": cid, "cab": "control", "regla": S.nombre(r), "r": r, "lang": lang, "seed": seed, **mide(w2, r, None)}
                fh.write(json.dumps(rec, ensure_ascii=False) + "\n"); fh.flush()
                print(f"control {lang} {seed} {S.nombre(r)}: N {rec['N']} H1 {rec.get('H1')} ref {rec.get('refH1')} m1 {rec.get('m1')} mi {rec.get('mi')}", flush=True)


def umbral(rs):
    """Mitad de la menor información mutua entre anclajes de los controles positivos (lenguas escondidas con la regla)."""
    c = [x["mi"] for x in rs if x["cab"] == "control" and x.get("mi") == x.get("mi")]
    return 0.5 * min(c) if c else 0.1


def pasa(x, U):
    """Corchetes: solo m1. Si cada trocito fuera una palabra ENTERA del claro, entre trocitos seguidos hay un cambio de palabra, y la
    información mutua entre la última letra de una palabra y la primera de la siguiente es casi 0 también en las lenguas (0,006-0,095):
    ahí la prueba mi no vale (y las lenguas sin vocales tienen palabras de 2-3 letras, como los trocitos)."""
    if x["N"] < 500 or x["m1"] < -0.05:
        return False
    return x["r"]["k"] == "b" or x.get("mi", -1) >= U


def informe():
    rs = [json.loads(x) for x in OUT.read_text().splitlines()]
    U = umbral(rs)
    L = ["# E121 · Cifra de selector: criba sin clave", "",
         "Dos condiciones necesarias para que lo seleccionado sea letra a letra (simple u homofónico con homófono al azar):",
         "- **m1** = H1 − ref ≥ −0,05: la sustitución no baja la entropía (ref = la lengua de MENOS entropía, trozo del mismo largo).",
         f"- **mi** ≥ {U:.3f} bits: lo que toman dos marcas seguidas son letras seguidas del claro y deben estar ligadas como en la lengua",
         "  (información mutua, que el homofónico conserva; se resta la del mismo texto barajado). Umbral = mitad del menor control.",
         "  NO se exige a los corchetes: si cada trocito fuera una palabra entera del claro, entre trocitos la ligazón es ~0 también en las lenguas.",
         "frac = parte del texto que se aprovecha; rellH2 = entropía condicional del relleno. `@` = cada glifo tomado es una letra;",
         "`=` = lo tomado en cada marca es UN símbolo (verboso). `#` = el espacio como marca. pal/flujo = dentro de la palabra / ignorando espacios.", ""]
    ctl = [x for x in rs if x["cab"] == "control"]
    L += ["## Control positivo (lengua escondida con la regla en el texto real de B, homofónico, 2 % de glifos cambiados)", "",
          "| regla | lengua | semilla | N | H1 | ref | m1 | mi |", "|---|---|---|---|---|---|---|---|"]
    L += [f"| `{x['regla']}` | {x['lang']} | {x['seed']} | {x['N']} | {x.get('H1')} | {x.get('refH1')} | {x.get('m1')} | {x.get('mi')} |" for x in ctl]
    L += ["", "## Resumen", "", "| troceo/sección/letra alta | reglas | pasan m1 | pasan m1 y mi | de ellas verbosas (=) | mi máx. de una letra por glifo (@) |",
          "|---|---|---|---|---|---|"]
    cabs = sorted({x["cab"] for x in rs} - {"control"})
    for cab in cabs:
        xs = [x for x in rs if x["cab"] == cab and x["N"] >= 500]
        p1 = [x for x in xs if x["m1"] >= -0.05]; p2 = [x for x in xs if pasa(x, U)]
        un = [x["mi"] for x in xs if not (x["r"]["k"] == "m" and x["r"]["c"]) and x.get("mi") == x.get("mi")]
        L.append(f"| {cab} | {len(xs)} | {len(p1)} | {len(p2)} | {sum(1 for x in p2 if x['r']['k'] == 'm' and x['r']['c'])} | {max(un) if un else '—'} |")
    for cab in cabs:
        xs = [x for x in rs if x["cab"] == cab and x["N"] >= 500 and x.get("mi") == x.get("mi")]
        L += ["", f"## {cab}: las 20 de más información mutua", "",
              "| regla | N | frac | tipos | H1 | ref (lengua) | m1 | mi | markov mi | pasa |", "|---|---|---|---|---|---|---|---|---|---|"]
        for x in sorted(xs, key=lambda x: -x["mi"])[:20]:
            L.append(f"| `{x['regla']}` | {x['N']} | {x['frac']} | {x['tipos']} | {x['H1']} | {x['refH1']} ({x['lenH1']}) | {x['m1']} | "
                     f"{x['mi']} | {(x.get('markov') or {}).get('mi')} | {'sí' if pasa(x, U) else 'no'} |")
    MD.write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    if "--informe" in sys.argv:
        informe()
    else:
        main()
