"""E121 · Ataque con clave de la cifra de SELECTOR (voynich/selector.py): para cada regla que pasa la criba sin clave
(results/selector_criba.jsonl, m1 >= -0,05), lo seleccionado se ataca con el homofónico + nulos de clave única de E60
(nulos.solve) en las 19 lenguas, leyendo hacia delante y hacia atrás; controles wshuf (palabras barajadas y después la
regla) y markov (cadena de Markov de glifos y espacios, y después la regla).
Criterio (como E60): acuerdo entre los dos mejores arranques (ac2) alto Y puntuación claramente > 0 Y > sus controles.
Añadidos (usuario 2026-12-29, "sí, añádelo"): --raros solo (corchetes con un glifo RARO de inicio o fin, criba --raros) y
--grupos "f,d 14,12" | auto (DENTRO de los corchetes, cifra AGRUPADA de E117: cada lengua -> sus derivadas <l>_g{f|d}{K}; se lee con
Viterbi en la lengua original y cuenta el número de palabras largas por 1000 letras, criterio decisivo de E114/E117). Las abreviadas (la_abr, fr_abr y sin vocales)
entran como lenguas.
Uso: nice -n 5 .venv/bin/python -W ignore scripts/selector.py --control        (control positivo)
     nice -n 5 .venv/bin/python -W ignore scripts/selector.py [--max-reglas 40]  -> results/selector.jsonl
"""
import argparse
import json
import os
import sys
import time
from collections import Counter
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from voynich import agrupada as G, derivadas, langmodel, nulos, pareja as p, selector as S, silaba  # noqa: E402
from voynich.gpu.safety import CpuGuard  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--control", action="store_true")
ap.add_argument("--informe", action="store_true")
ap.add_argument("--langs", default=",".join(derivadas.BASE))
ap.add_argument("--dirs", default="fwd,rev")
ap.add_argument("--threads", type=int, default=6)
ap.add_argument("--iters", type=int, default=50_000)
ap.add_argument("--max-reglas", type=int, default=400, help="por cabecera (troceo/sección/letra alta)")
ap.add_argument("--cabs", default="glyph/B/ma,glyph/A/ma", help="troceo/sección/letra alta (ma = con letra alta, sm = sin)")
ap.add_argument("--tipos", default="m,b,u", help="m = marca, b = corchetes, u = dos marcas")
ap.add_argument("--ambito", default="pal,flujo", help="pal = dentro de la palabra, flujo = ignorando espacios")
ap.add_argument("--jaccard", type=float, default=0.9, help="se salta una regla que selecciona casi lo mismo que otra ya hecha")
ap.add_argument("--min-n", type=int, default=2000)
ap.add_argument("--max-n", type=int, default=60_000)
ap.add_argument("--semillas", type=int, default=3)
ap.add_argument("--raros", default="no", choices=["no", "solo", "si"], help="corchetes con glifo raro de inicio/fin (criba --raros)")
ap.add_argument("--grupos", default="", help='cifra agrupada dentro: "f,d 14,12" o "auto" (lo que pasa el control de E117)')
a = ap.parse_args()
guard = CpuGuard(yaml.safe_load((ROOT / "config/search.yaml").read_text()).get("cpu_safety"), aux=True)


def secuencia(sym, d, vocab=None):
    if d == "rev":
        sym = sym[::-1]
    if vocab is None:
        vocab = [t for t, c in Counter(sym).most_common() if c >= 15]
    idx = {t: i for i, t in enumerate(vocab)}
    return np.array([idx.get(t, -1) for t in sym], np.int32), vocab


def resuelve(seq, nsym, lm):
    res = nulos.solve(seq, nsym, lm, iters=a.iters, threads=a.threads)
    x = seq[seq >= 0]; k0, k1 = res[0][1], res[1][1]
    return res, {"sc": round(res[0][0], 4), "sc2": round(res[1][0], 4), "ac2": round(float((k0[x] == k1[x]).mean()), 3),
                 "nulo": round(float((k0[x] == 24).mean()), 3)}


def grupos_ok():
    """-> (familias, Ks) de la cifra agrupada: las pedidas o, con "auto", las que pasan el control positivo de E117."""
    txt = a.grupos
    if txt == "auto":
        import subprocess
        txt = subprocess.run([sys.executable, str(ROOT / "scripts/agrupada_pasan.py")], capture_output=True, text=True).stdout.strip()
    fams, ks = (txt.split() + ["", ""])[:2]
    return [f for f in fams.split(",") if f], [int(k) for k in ks.split(",") if k]


def lenguas(langs):
    """-> lista de (modelo, lengua original o None). Con --grupos, cada lengua se cambia por sus derivadas agrupadas."""
    if not a.grupos:
        return [(l, None) for l in langs]
    fams, ks = grupos_ok()
    if not fams or not ks:
        sys.exit(f"--grupos {a.grupos}: ninguna familia/K pasa el control de E117; no se ataca así")
    G.construye(langs, ks=ks, familias=fams)
    return [(G.nombre(l, f, K), l) for l in langs for f in fams for K in ks]


def lectura(seq, key, lid, base):
    """Texto leído (sin nulos) y palabras largas por 1000 letras (E114: lengua real 35-70, galimatías ~1-25)."""
    k = key[seq[seq >= 0]]; k = k[k < nulos.NUL].astype(int)
    t = G.lee(k, base, G.grupos(lid)["grupos"]).replace("·", "") if base else "".join(langmodel.ALPHABET[i] for i in k)
    return t, round(silaba.largas_por_1000(t, base or lid), 2)


def control():
    out = ROOT / "results/selector_control.jsonl"
    hechos = {json.loads(x)["id"] for x in out.read_text().splitlines()} if out.exists() else set()
    ws = S.palabras(p.voynich_lines("B"), "glyph")
    if a.grupos or a.raros != "no":   # controles de lo añadido: corchetes (en el texto, trocitos de palabra, glifo raro)
        rr = [{"k": "b", "S": "q", "E": "y", "d": "dentro", "s": "flujo"}, {"k": "b", "S": "o", "E": "y", "d": "dentro", "s": "pal"},
              {"k": "b", "S": "s", "E": "ckh", "d": "fuera", "s": "flujo"}, {"k": "b", "S": "ckh", "E": "y", "d": "dentro", "s": "flujo"}]
        cl = [x for x in lenguas(a.langs.split(","))]
    else:
        rr = [{"k": "m", "m": "o", "o": (1,), "c": False, "s": "pal"},
              {"k": "m", "m": "#", "o": (1,), "c": False, "s": "pal"},
              {"k": "m", "m": "ch", "o": (-1, 1), "c": False, "s": "flujo"},
              {"k": "b", "S": "q", "E": "y", "d": "dentro", "s": "flujo"},
              {"k": "m", "m": "#", "o": (-1, 1), "c": True, "s": "pal"},
              {"k": "m", "m": "o", "o": (1, 2), "c": True, "s": "flujo"}]
        cl = [(l, None) for l in ("la", "it", "cs_old")]
    for r in rr:
        for lang, base in cl:
            for seed in (1, 2, 3)[:a.semillas]:
                cid = f"{lang}/{seed}/{S.rid(r)}"
                if cid in hechos:
                    continue
                t = time.time()
                w2, verdad = S.planta(ws, r, lang, seed=seed)
                sym = S.extrae(w2, r)[0]
                sym = sym[:a.max_n]
                seq, voc = secuencia(sym, "fwd")
                res, m = resuelve(seq, len(voc), p.lang_model(lang))
                x = seq[seq >= 0]
                tv = np.array([verdad.get(v, -1) for v in voc])
                ok = tv[x] >= 0
                acc = [round(float((k[x][ok] == tv[x][ok]).mean()), 3) for _, k in res]
                # controles del mismo texto con la clave que NO es: markov del texto plantado
                mk = S.markov_palabras(w2, 1)
                sm = S.extrae(mk, r)[0]
                sq2, v2 = secuencia(sm[:a.max_n], "fwd")
                res2, mm = resuelve(sq2, len(v2), p.lang_model(lang))
                leido, lg = lectura(seq, res[0][1], lang, base)
                mm["largas"] = lectura(sq2, res2[0][1], lang, base)[1]
                rec = {"id": cid, "regla": S.nombre(r), "lang": lang, "seed": seed, "N": len(sym), "nsym": len(voc),
                       "acc": acc, **m, "largas": lg, "markov": mm, "texto": leido[:80], "s": round(time.time() - t)}
                with out.open("a") as fh:
                    fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
                print(f"{rec['regla']:24s} {lang} {seed} N={rec['N']} acc {max(acc):.3f} (1º {acc[0]:.3f}) ac2 {m['ac2']:.2f} sc {m['sc']:.3f} "
                      f"(markov {mm['sc']:.3f} ac2 {mm['ac2']:.2f}) largas {lg} (markov {mm['largas']}) {rec['s']}s {rec['texto'][:40]}", flush=True)
                guard.after_launch(time.time() - t, lambda: False)


def reglas_que_pasan(cab):
    """Reglas de la cabecera que pasan la criba; primero las de una marca, después corchetes y dos marcas; las cortas antes."""
    sys.path.insert(0, str(ROOT / "scripts/analisis"))
    import selector_criba as C
    rs = [json.loads(x) for x in (ROOT / "results/selector_criba.jsonl").read_text().splitlines()]
    U, tipos = C.umbral(rs), a.tipos.split(",")
    xs = [x for x in rs if x["cab"] == cab and x["N"] >= a.min_n and C.pasa(x, U) and x["r"]["k"] in tipos
          and (a.raros == "si" or bool(x.get("raro")) == (a.raros == "solo"))
          and all(q.get("s", "pal") in a.ambito.split(",") for q in (x["r"]["r"] if x["r"]["k"] == "u" else [x["r"]]))]
    for x in xs:
        r = x["r"]
        for q in ([r] if r["k"] == "m" else r["r"] if r["k"] == "u" else []):
            q["o"] = tuple(q["o"])
    xs.sort(key=lambda x: (tipos.index(x["r"]["k"]), x["N"]))
    return xs


def main():
    out = ROOT / f"results/selector{p.sufijo_fusion()}.jsonl"
    hechos = {json.loads(x)["id"] for x in out.read_text().splitlines()} if out.exists() else set()
    langs = lenguas(a.langs.split(","))
    for cab in a.cabs.split(","):
        sch, sec, ma = cab.split("/")
        if ma == "sm": os.environ["VMS_SIN_MAYUS"] = "1"
        else: os.environ.pop("VMS_SIN_MAYUS", None)
        ws = S.palabras(p.voynich_lines(sec), sch)
        rng = np.random.default_rng(1)
        wsh, mk = [ws[i] for i in rng.permutation(len(ws))], S.markov_palabras(ws, 1)
        hechas, n = [], 0
        for x in reglas_que_pasan(cab):
            r = x["r"]
            sym, _, sel, _ = S.extrae(ws, r)
            c = bool(r.get("c"))   # verboso (lo tomado = un símbolo) es otra hipótesis aunque tome los mismos glifos
            if any(c == hc and (sel & h).sum() / max((sel | h).sum(), 1) >= a.jaccard for hc, h in hechas):
                continue
            hechas.append((c, sel)); n += 1
            if n > a.max_reglas:
                break
            sims = {"real": sym[:a.max_n], "wshuf": S.extrae(wsh, r)[0][:a.max_n], "markov": S.extrae(mk, r)[0][:a.max_n]}
            for d in a.dirs.split(","):
                for lang, base in langs:
                    cid = f"{cab}/{d}/{lang}/{S.rid(r)}"
                    if cid in hechos:
                        continue
                    if (ROOT / "state/EMERGENCIA").exists():
                        sys.exit("state/EMERGENCIA: parada")
                    t, lm = time.time(), p.lang_model(lang)
                    rec = {"id": cid, "cab": cab, "regla": x["regla"], "dir": d, "lang": lang, "m1": x["m1"], "mi": x["mi"]}
                    for kind, sq in sims.items():
                        seq, voc = secuencia(sq, d)
                        res, m = resuelve(seq, len(voc), lm)
                        leido, m["largas"] = lectura(seq, res[0][1], lang, base)
                        rec[kind] = m
                        if kind == "real":
                            rec["N"], rec["nsym"] = len(seq), len(voc)
                            rec["texto"] = leido[:200]
                            ab = G.grupos(lang)["grupos"] if base else list(langmodel.ALPHABET)
                            rec["clave"] = {v: (ab[k] if k < len(ab) else "-") for v, k in zip(voc, res[0][1])}
                    with out.open("a") as fh:
                        fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
                    R, W, M = rec["real"], rec["wshuf"], rec["markov"]
                    print(f"{cab} {x['regla']:26s} {d} {lang:8s} N={rec['N']} sym={rec['nsym']} ac2 {R['ac2']:.2f} (w {W['ac2']:.2f} "
                          f"m {M['ac2']:.2f}) sc {R['sc']:.3f} (w {W['sc']:.3f} m {M['sc']:.3f}) largas {R['largas']} (w {W['largas']} m {M['largas']}) "
                          f"{time.time()-t:.0f}s {rec['texto'][:36]}",
                          flush=True)
                    guard.after_launch(time.time() - t, lambda: False)
        print(f"{cab}: {n} reglas distintas", flush=True)


def informe():
    """results/selector.md: control positivo y configuraciones del Voynich que superan a sus controles."""
    L = ["# E121 · Cifra de selector: ataque con clave (homofónico + nulos de clave única sobre lo seleccionado)", "",
         "Señal = ac2 ≥ 0,8 Y puntuación ≥ 0,05 Y ≥ la de los dos controles + 0,05 (control positivo: ac2 1,00, sc ~0,25-0,32;",
         "sus controles de Markov ~ −0,3).", "", "## Control positivo", "",
         "| regla | lengua | semilla | N | símbolos | acierto | ac2 | sc | markov sc | largas (markov) |", "|---|---|---|---|---|---|---|---|---|---|"]
    f = ROOT / "results/selector_control.jsonl"
    for x in ([json.loads(y) for y in f.read_text().splitlines()] if f.exists() else []):
        L.append(f"| `{x['regla']}` | {x['lang']} | {x['seed']} | {x['N']} | {x['nsym']} | {max(x['acc'])} | {x['ac2']} | {x['sc']} | {x['markov']['sc']} | {x.get('largas', '—')} ({x['markov'].get('largas', '—')}) |")
    for f in sorted(ROOT.glob("results/selector*.jsonl")):
        if "control" in f.name or "criba" in f.name:
            continue
        rs = [json.loads(y) for y in f.read_text().splitlines()]
        sen = [x for x in rs if x["real"]["ac2"] >= 0.8 and x["real"]["sc"] >= 0.05
               and x["real"]["sc"] >= max(x["wshuf"]["sc"], x["markov"]["sc"]) + 0.05]
        L += ["", f"## {f.name}: {len(rs)} configuraciones, {len({x['regla'] + x['cab'] for x in rs})} reglas; con señal: {len(sen)}", "",
              "| config | regla | N | ac2 (w, m) | sc (w, m) | largas/1000 (w, m) | texto |", "|---|---|---|---|---|---|---|"]
        for x in sorted(rs, key=lambda x: -(x["real"]["sc"] - max(x["wshuf"]["sc"], x["markov"]["sc"])))[:25]:
            R, W, M = x["real"], x["wshuf"], x["markov"]
            L.append(f"| {x['cab']}/{x['dir']}/{x['lang']} | `{x['regla']}` | {x['N']} | {R['ac2']} ({W['ac2']}, {M['ac2']}) | "
                     f"{R['sc']} ({W['sc']}, {M['sc']}) | {R.get('largas', '—')} ({W.get('largas', '—')}, {M.get('largas', '—')}) | {x['texto'][:50]} |")
    (ROOT / "results/selector.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    informe() if a.informe else control() if a.control else main()
