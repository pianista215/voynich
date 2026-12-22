"""Idea 1 de "un monje del s. XV" (usuario 2026-12-22): texto MACARRÓNICO, latín mezclado con lengua vulgar (lo normal en recetarios
y tratados médicos del s. XV). Nuestros modelos son de UNA lengua; con un texto mixto la clave buena puntuaría mal en las dos.

Lenguas derivadas `mx_<v>` = latín (`la`) + lengua vulgar `<v>`, a partes iguales, en tramos alternos de 1-40 palabras (media ~12).
No van en languages.yaml (como las derivadas de E64) para no replanificar campañas antiguas.

Separación estricta entrenamiento / reserva (para que el control positivo sea justo con TODOS los modelos):
  - de cada lengua fuente solo se usa para entrenar lo que su propio modelo usó para entrenar (antes del 90 % en letras Y en palabras);
  - la reserva del modelo mixto sale de lo que hay después de los DOS cortes de cada fuente (~9-10 % final), que ningún modelo ha visto;
  - la reserva ocupa ~12 % del corpus mixto, así que todos los cortes al 90 % (por letras en langmodel.build, por palabras en
    bolsa.lang_model y pareja.control) caen DENTRO de ella. Se comprueba con assert.
Uso: .venv/bin/python -m voynich.macaronico          (construye data/lang/mx_*/)
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import yaml

from . import langmodel

ROOT = Path(__file__).resolve().parent.parent
VULGARES = ["it", "osp_xv", "osp_med", "ca", "gp", "gl_pt_xv", "fr", "oc", "enm", "gmh", "dum"]
MX = [f"mx_{v}" for v in VULGARES]
RES_MIX = 0.12         # peso de la reserva dentro del corpus mixto


def _partes(lid: str):
    """(entrenamiento, reserva) de una lengua fuente, coherente con los cortes de su propio modelo."""
    ws = (ROOT / "data/lang" / lid / "corpus.txt").read_text().split()
    ids_len = np.cumsum([len(w) for w in ws])
    corte_letras = int(ids_len[-1] * 0.9)                       # langmodel.build
    i_letras = int(np.searchsorted(ids_len, corte_letras))      # palabra donde cae ese corte
    i_pal = int(len(ws) * 0.9)                                  # bolsa.lang_model / pareja.control
    fin_ent = min(i_letras, i_pal)
    ini_res = max(i_letras, i_pal) + 1                          # después de LOS DOS cortes: ningún modelo la ha visto
    assert len(ws) - ini_res >= 0.05 * len(ws), (lid, ini_res, len(ws))
    return ws[:fin_ent], ws[ini_res:]


def mezcla(a: list[str], b: list[str], rng) -> tuple[list[str], list[str]]:
    """Tramos alternos de 1-40 palabras (geométrica, media ~12), empezando al azar. Misma cantidad de palabras de cada una."""
    n = min(len(a), len(b)); a, b = a[:n], b[:n]
    out, ia, ib, cual, etiq = [], 0, 0, int(rng.integers(2)), []
    while ia < n or ib < n:
        k = int(min(40, rng.geometric(1 / 12)))
        if cual == 0 and ia < n:
            out += a[ia:ia + k]; etiq += [0] * len(a[ia:ia + k]); ia += k
        elif cual == 1 and ib < n:
            out += b[ib:ib + k]; etiq += [1] * len(b[ib:ib + k]); ib += k
        cual ^= 1
    return out, etiq


def corpus_mixto(v: str, seed: int = 0):
    rng = np.random.default_rng(seed)
    la_e, la_r = _partes("la"); v_e, v_r = _partes(v)
    # el entrenamiento se recorta para que la reserva (limitada por la fuente más pequeña) llegue al 12 %
    tope = int(min(len(la_r), len(v_r)) * (1 - RES_MIX) / RES_MIX)
    ent, _ = mezcla(la_e[:tope], v_e[:tope], rng)
    res, _ = mezcla(la_r, v_r, rng)
    nres = int(len(ent) * RES_MIX / (1 - RES_MIX))
    assert len(res) >= nres, (v, len(res), nres)  # si no, la reserva pesaría menos de lo previsto
    res = res[:nres]
    todo = ent + res
    # comprobación de los tres cortes al 90 %
    L = np.cumsum([len(w) for w in todo]); c_let = int(np.searchsorted(L, int(L[-1] * 0.9))); c_pal = int(len(todo) * 0.9)
    assert min(c_let, c_pal) >= len(ent), (v, c_let, c_pal, len(ent))
    return todo, len(ent)


def construye(solo: list[str] | None = None) -> None:
    langs = yaml.safe_load((ROOT / "config/languages.yaml").read_text())
    for v in VULGARES:
        lid = f"mx_{v}"
        if solo and lid not in solo:
            continue
        todo, nent = corpus_mixto(v)
        units = list(dict.fromkeys((langs[v].get("units") or []) + (langs["la"].get("units") or [])))
        st = langmodel.build(ROOT / "data/lang" / lid, [" ".join(todo)], curated_units=units)
        st["mezcla"] = {"latin": "la", "vulgar": v, "palabras_entrenamiento": nent, "palabras_reserva": len(todo) - nent}
        (ROOT / "data/lang" / lid / "stats.json").write_text(json.dumps(st, indent=1))
        print(f"[{lid}] {st['n_words']} palabras ({nent} entrenamiento), techo {st['ceiling']:.3f} suelo {st['floor']:.3f}", flush=True)


if __name__ == "__main__":
    construye()
