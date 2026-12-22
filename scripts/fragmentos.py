"""E91 · Frases conocidas, con y sin abreviaturas, contra TODO el texto (voynich/fragmentos.py). Reanudable: una línea por configuración
en results/fragmentos.jsonl; `--resumen` escribe results/fragmentos.md.
Configuraciones: agrupación (glyph, glyph_i, verbose, apr_todo) × sentido (fwd, rev, wordrev) × letra alta (puesta, quitada: decisión 16).
Uso: .venv/bin/python scripts/fragmentos.py [--threads 8] [--nnull 100] [--solo glyph/fwd/puesta] [--resumen]"""
import argparse
import hashlib
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from voynich import fragmentos as F  # noqa: E402

OUT = ROOT / "results/fragmentos.jsonl"
CONFIGS = [f"{e}/{s}/{a}" for e in ("glyph", "glyph_i", "verbose", "apr_todo") for s in ("fwd", "rev", "wordrev") for a in ("puesta", "quitada")]
MODOS = ("homo", "mono")


def semilla(*x) -> int:
    return int(hashlib.sha256(repr(x).encode()).hexdigest()[:8], 16)


def evalua(seq, prev, ns, ws, lang, rev):
    vs = F.variantes(ws, lang)
    r = F.puntua(seq, prev, ns, vs, rev) if vs else None
    return vs, r


def nulos(seq, prev, ns, P, rev, nnull, threads):
    """{(lang, cubo): {modo: array (nnull, K+1) de fuerzas}} con los MISMOS trozos de azar en todas las configuraciones."""
    cubos = sorted({(l, F.cubo(w, l)) for _, l, w in P})
    tareas = []
    for l, cb in cubos:
        rng = np.random.default_rng(semilla("nulo", l, cb))
        tareas += [(l, cb, t) for t in F.trozos_azar(l, cb, nnull, rng)]
    with ThreadPoolExecutor(threads) as ex:
        res = list(ex.map(lambda x: evalua(seq, prev, ns, x[2], x[0], rev)[1], tareas))
    out: dict = {}
    for (l, cb, _), r in zip(tareas, res):
        d = out.setdefault((l, cb), {m: [] for m in MODOS})
        for m in MODOS:
            d[m].append(r[m][0] if r else np.full(F.KMAX + 1, -1))
    return {k: {m: np.array(v[m]) for m in MODOS} for k, v in out.items()}


def corre(cfg, nnull, threads):
    esq, sentido, alta = cfg.split("/")
    rev = sentido == "rev"
    seq, prev, ns, lugar, voc = F.secuencia(esq, "wordrev" if sentido == "wordrev" else "fwd", alta == "quitada")
    P = F.piezas()
    t0 = time.time()
    N = nulos(seq, prev, ns, P, rev, nnull, threads)
    with ThreadPoolExecutor(threads) as ex:
        R = list(ex.map(lambda x: evalua(seq, prev, ns, x[2], x[1], rev), P))
    inv = {v: k for k, v in voc.items()}
    piezas = []
    for (pid, l, ws), (vs, r) in zip(P, R):
        nd = N.get((l, F.cubo(ws, l)))
        e = {"id": pid, "lengua": l, "texto": " ".join(ws), "nnull": int(len(nd["homo"])) if nd else 0}
        for m in MODOS:
            S = r[m][0] if r else np.full(F.KMAX + 1, -1)
            col = nd[m] if nd is not None and len(nd[m]) else np.full((1, F.KMAX + 1), -1)
            e[m] = {"fuerza": S.tolist(),
                    "p": [round(float((1 + (col[:, k] >= S[k]).sum()) / (1 + len(col))), 4) if S[k] >= 0 else 1.0 for k in range(F.KMAX + 1)],
                    "z": [round(float((S[k] - col[:, k].mean()) / col[:, k].std()), 2) if S[k] >= 0 and col[:, k].std() > 0 else None
                          for k in range(F.KMAX + 1)],
                    "nulo_max": col.max(axis=0).tolist()}
            k = int(np.argmin(e[m]["p"]))
            if r and r[m][1][k] >= 0:
                s, v = int(r[m][1][k]), int(r[m][2][k])
                L = len(vs[v])
                e[m]["mejor"] = {"K": k, "pos": s, "lugar": list(map(str, lugar[s])), "variante": vs[v],
                                 "signos": " ".join(inv[int(x)] for x in seq[s:s + L])}
        piezas.append(e)
    return {"id": cfg, "npiezas": len(P), "nnull": nnull, "segundos": round(time.time() - t0), "piezas": piezas}


def resumen():
    rs = [json.loads(x) for x in OUT.read_text().splitlines()] if OUT.exists() else []
    o = ["# E91 · Frases conocidas con y sin abreviaturas, contra todo el texto", "",
         "Cada pieza (<= 6 palabras) se compara con trozos al azar de su lengua del mismo largo, con las mismas reglas de abreviatura.",
         "«p mínimo» = la pieza encaja mejor que TODOS sus trozos de azar; por puro azar lo hace 1 de cada nnull+1 piezas.", "",
         "| configuración | modo | K=0 | K=1 | K=2 | K=3 | esperadas por azar |", "|---|---|---|---|---|---|---|"]
    top = []
    for r in rs:
        n, nn = r["npiezas"], r["nnull"]
        for m in MODOS:
            c = [sum(1 for e in r["piezas"] if e[m]["p"][k] <= 1 / (nn + 1) + 1e-9) for k in range(F.KMAX + 1)]
            o.append(f"| {r['id']} | {m} | " + " | ".join(map(str, c)) + f" | {n / (nn + 1):.1f} |")
            for e in r["piezas"]:
                for k in range(F.KMAX + 1):
                    if e[m]["fuerza"][k] >= 0:
                        top.append((e[m]["fuerza"][k] - e[m]["nulo_max"][k], e[m]["z"][k], e[m]["fuerza"][k], e[m]["nulo_max"][k], k, m, r["id"], e["id"], e.get(m, {}).get("mejor", {})))
    # coherencia: dos piezas DISTINTAS de la misma frase, ambas mejor que todo su azar, en la misma página y a la distancia que les toca
    # (la que hay entre sus comienzos en la frase, ± 40 %). Por azar es rarísimo; una frase de verdad lo da casi siempre (control 2: 12/12).
    coh = []
    for r in rs:
        nn = r["nnull"]
        for m in MODOS:
            ok = [e for e in r["piezas"] if min(e[m]["p"]) <= 1 / (nn + 1) + 1e-9 and "mejor" in e[m]]
            for i, a1 in enumerate(ok):
                for a2 in ok[i + 1:]:
                    f1, o1 = a1["id"].split("@"); f2, o2 = a2["id"].split("@")
                    if f1 != f2 or a1[m]["mejor"]["lugar"][0] != a2[m]["mejor"]["lugar"][0]:
                        continue
                    pal = a1["texto"].split() if int(o1) < int(o2) else a2["texto"].split()
                    esper = sum(map(len, pal[:abs(int(o2) - int(o1))]))
                    d = abs(a2[m]["mejor"]["pos"] - a1[m]["mejor"]["pos"])
                    if 0.5 * esper <= d <= 1.4 * esper + 2:
                        coh.append((r["id"], m, f1, o1, o2, a1[m]["mejor"]["lugar"], a2[m]["mejor"]["lugar"], esper))
    o += ["", f"## Coherencia: piezas de la misma frase halladas en la misma página y a su distancia: {len(coh)}", ""]
    o += [f"- {c} · {m} · {f} piezas @{o1} y @{o2} · {'.'.join(l1)} / {'.'.join(l2)} · distancia esperada {e} letras" for c, m, f, o1, o2, l1, l2, e in coh]
    top.sort(key=lambda t: -t[0])
    o += ["", "## Las 30 piezas que más superan al MEJOR de sus trozos de azar (margen = fuerza − máx. azar)", "",
          "| margen | z | fuerza | máx. azar | K | modo | configuración | pieza | lugar | variante | signos |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for mg, z, f, nm, k, m, c, pid, b in top[:30]:
        o.append(f"| {mg} | {z} | {f} | {nm} | {k} | {m} | {c} | {pid} | {'.'.join(b.get('lugar', []))} | `{b.get('variante', '')}` | `{b.get('signos', '')}` |")
    (ROOT / "results/fragmentos.md").write_text("\n".join(o) + "\n")
    print("\n".join(o[:60]))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--threads", type=int, default=8)
    ap.add_argument("--nnull", type=int, default=100)
    ap.add_argument("--solo", nargs="*")
    ap.add_argument("--resumen", action="store_true")
    a = ap.parse_args()
    if a.resumen:
        resumen(); sys.exit()
    hechas = {json.loads(x)["id"] for x in OUT.read_text().splitlines()} if OUT.exists() else set()
    for cfg in a.solo or CONFIGS:
        if cfg in hechas:
            continue
        if (ROOT / "state/EMERGENCIA").exists():
            sys.exit("EMERGENCIA")
        r = corre(cfg, a.nnull, a.threads)
        with open(OUT, "a") as fh:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
        print(cfg, r["segundos"], "s", flush=True)
    resumen()
