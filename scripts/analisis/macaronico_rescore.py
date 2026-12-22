"""E90 · Texto macarrónico (latín + lengua vulgar): re-puntuar con los modelos mixtos las claves YA encontradas por E54/E56/E69/E73
(results/pareja*.jsonl). Motivo (control positivo, state/macaronico_cp.jsonl): con un modelo de una sola lengua el solver recupera
el 96-99 % de la clave de un texto mixto, pero la legibilidad se queda en 0,57-0,79 (frente a ~1,0 con el modelo mixto) y puede pasar
por ruido. Si alguna clave ya encontrada fuera de un texto mixto, con el modelo mixto subiría a ~1.
Comprobaciones: el texto reconstruido debe coincidir con el guardado y la legibilidad con la lengua original con la guardada.
Control positivo: texto mixto cifrado, resuelto con el modelo de UNA lengua y re-puntuado con el mixto. -> results/macaronico.md"""
import json
import os
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT))
from voynich import langmodel, macaronico as M, pareja as p  # noqa: E402
FUS = "k=t,ch=sh,l=r,a=o,e+"
ENTORNOS = {"pareja": {}, "pareja_lim": {"VMS_LIMPIO": "1"}, "pareja_fus": {"VMS_FUSION": FUS}}


def objetivos(lang):
    if lang in ("la", "la_rit"):
        return M.MX
    return [f"mx_{lang}"] if lang in M.VULGARES else []


def control(v="gmh", seeds=(1, 2), nword=24000):
    """Texto mx_v cifrado como E54, resuelto con el modelo de la lengua vulgar sola y con latín; re-puntuado con mx_v."""
    out = []
    words = (ROOT / "data/lang" / f"mx_{v}" / "corpus.txt").read_text().split()
    ids = langmodel.to_ids("".join(words[int(len(words) * 0.9):])).astype(np.int64)
    for seed in seeds:
        seq, truth, cls = p.encrypt(ids, nword, np.random.default_rng(seed), noise=0.15)
        for mod in (v, "la"):
            res = p.solve(seq, cls, p.lang_model(mod), seed=seed, threads=6)
            k = res[0][1]; s = seq[seq >= 0]
            out.append((v, mod, seed, float((k[s] == truth[s]).mean()), p.leg(seq, k, p.lang_model(mod)), p.leg(seq, k, p.lang_model(f"mx_{v}"))))
    return out


def main():
    filas, malos, cache = [], defaultdict(int), {}
    for fich, env in ENTORNOS.items():
        f = ROOT / "results" / f"{fich}.jsonl"
        if not f.exists():
            continue
        for k in ("VMS_LIMPIO", "VMS_FUSION"):
            os.environ.pop(k, None)
        os.environ.update(env)
        for ln in f.read_text().splitlines():
            r = json.loads(ln)
            split, sec, d, lang = r["id"].split("/")
            mx = objetivos(lang)
            if not mx or "clave" not in r:
                continue
            ck = (fich, split, sec, d)
            if ck not in cache:
                cache[ck] = p.build(p.voynich_lines(sec), split, d)
            seq, cls, vocab, ws = cache[ck]
            try:
                key = np.array([langmodel.A2I[r["clave"][f"{c}:{x}"]] for c, x in vocab], np.int64)
            except KeyError:
                malos["clave distinta"] += 1; continue
            if p.text(seq, key)[:200] != r["texto"][:200]:
                malos["texto distinto"] += 1; continue
            l0 = p.leg(seq, key, p.lang_model(lang))
            if abs(l0 - r["real"]["leg"]) > 2e-3:
                malos["legibilidad distinta"] += 1; continue
            for m in mx:
                filas.append((fich, r["id"], m, r["real"]["leg"], p.leg(seq, key, p.lang_model(m)), r["delta"], r["real"]["acuerdo"], r["texto"][:70]))
    cp = control()
    out = ["# E90 · ¿Alguna clave ya encontrada es de un texto macarrónico (latín + lengua vulgar)?", "",
           "Script: `scripts/analisis/macaronico_rescore.py`. Modelos mixtos: `voynich/macaronico.py` (latín + lengua vulgar a partes iguales, tramos de",
           "1-40 palabras; reserva que ningún modelo ha visto). Se re-puntúan las claves guardadas en `results/pareja*.jsonl` (sin volver a resolver).", "",
           "## Control positivo (texto mixto cifrado como E54, 24.000 palabras)", "",
           "| texto | modelo del solver | semilla | acierto de la clave | legibilidad con ese modelo | con el modelo mixto |", "|---|---|---|---|---|---|"]
    out += [f"| mx_{v} | {m} | {s} | {a:.3f} | {l1:.2f} | **{l2:.2f}** |" for v, m, s, a, l1, l2 in cp]
    out += ["", f"## Voynich: {len(filas)} re-puntuaciones de {len({f[1] + f[0] for f in filas})} claves",
            f"Descartadas por no reproducirse: {dict(malos) or 'ninguna'}.", ""]
    sube = np.array([f[4] - f[3] for f in filas]); nuevo = np.array([f[4] for f in filas])
    if len(filas):
        out += [f"Legibilidad con el modelo mixto: mediana {np.median(nuevo):.2f}, máxima {nuevo.max():.2f}. "
                f"Cambio frente a la original: mediana {np.median(sube):+.2f}, máximo {sube.max():+.2f}.", "",
                "### Las 15 que más suben", "", "| fichero | configuración | modelo mixto | leg. original | leg. mixta | Δ control original | acuerdo | texto |", "|---|---|---|---|---|---|---|---|"]
        for f in sorted(filas, key=lambda f: -(f[4] - f[3]))[:15]:
            out.append(f"| {f[0]} | {f[1]} | {f[2]} | {f[3]:.2f} | **{f[4]:.2f}** | {f[5]:+.3f} | {f[6]:.2f} | `{f[7]}` |")
        out += ["", "### Las 10 con legibilidad mixta más alta", "", "| fichero | configuración | modelo mixto | leg. original | leg. mixta | texto |", "|---|---|---|---|---|---|"]
        for f in sorted(filas, key=lambda f: -f[4])[:10]:
            out.append(f"| {f[0]} | {f[1]} | {f[2]} | {f[3]:.2f} | {f[4]:.2f} | `{f[7]}` |")
    (ROOT / "results/macaronico.md").write_text("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
