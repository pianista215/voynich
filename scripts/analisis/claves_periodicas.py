#!/usr/bin/env python3
"""¿La clave de un polialfabético periódico es una PALABRA? (idea del usuario, 2026-12-06: "amor",
"deus", "dios"... claves cortas de hasta 5-6 letras).

En `alberti` (y cualquier trabajo con period > 1) el motor encuentra los desplazamientos libres de cada
posición del periodo, sobre un alfabeto mezclado. Si quien cifró usó una palabra clave, los
desplazamientos son sus letras SALVO un giro global c (desconocido) y quizá el sentido (±). Aquí se
prueban los 24 giros × 2 sentidos y todas las rotaciones de la clave (el texto puede empezar a mitad de
la palabra) contra las formas de 2-7 letras de los corpus de las 10 lenguas, y se compara con el número de
coincidencias que darían desplazamientos AL AZAR (simulado) para saber si una coincidencia significa algo.

  .venv/bin/python -I scripts/analisis/claves_periodicas.py [campaña=alberti]
"""
import json
import sqlite3
import sys
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))
from voynich import langmodel as L  # noqa: E402

ALPHA = L.ALPHABET
camp = sys.argv[1] if len(sys.argv) > 1 else "alberti"


def lexicon(maxlen=7, per_lang=20000):
    lex = {}
    for d in sorted((ROOT / "data" / "lang").glob("*/corpus.txt")):
        c = Counter(w for w in d.read_text().split() if 2 <= len(w) <= maxlen)
        for w, _ in c.most_common(per_lang):
            ids = L.to_ids(w)
            if len(ids) == len(w):
                lex.setdefault(tuple(int(x) for x in ids), set()).add(d.parent.name)
    return lex


def candidates(shifts):
    p = len(shifts)
    for sign in (1, -1):
        for c in range(24):
            letters = [(sign * s + c) % 24 for s in shifts]
            for r in range(p):  # el texto puede empezar en cualquier letra de la clave
                yield tuple(letters[r:] + letters[:r]), sign, c, r


def matches(shifts, lex):
    out = set()
    for cand, sign, c, r in candidates(shifts):
        if cand in lex:
            out.add(("".join(ALPHA[i] for i in cand), ",".join(sorted(lex[cand]))))
    return out


lex = lexicon()
con = sqlite3.connect(ROOT / "state" / "search.db", timeout=60)
con.row_factory = sqlite3.Row
rows = con.execute("""SELECT j.id, j.page, j.scheme, j.direction, j.lang, j.mode, j.period, j.control,
                      r.shifts_json, r.legibility, r.word_z FROM jobs j JOIN results r ON r.job_id=j.id
                      WHERE j.campaign=? AND j.period > 1""", (camp,)).fetchall()
rng = np.random.default_rng(0)
lines = [f"# ¿Clave = palabra? (`{camp}`)", "",
         f"Léxico: {len(lex)} formas de 2-7 letras (10 lenguas). Por trabajo se prueban 24 giros × 2 sentidos × "
         "rotaciones.", ""]
by_p = {}
for r in rows:
    sh = json.loads(r["shifts_json"] or "[]")[: r["period"]]
    if len(sh) != r["period"]:
        continue
    if len(set(sh)) == 1:  # todos iguales (= 0): el óptimo es monoalfabético, no hay clave periódica
        by_p.setdefault(r["period"], {"real": [0, 0], "control": [0, 0], "hits": [], "degen": [0, 0]})
        by_p[r["period"]].setdefault("degen", [0, 0])[r["control"] != "real"] += 1
        continue
    m = matches(sh, lex)
    by_p.setdefault(r["period"], {"real": [0, 0], "control": [0, 0], "hits": [], "degen": [0, 0]})
    k = "real" if r["control"] == "real" else "control"
    by_p[r["period"]][k][0] += 1
    by_p[r["period"]][k][1] += bool(m)
    if m and r["control"] == "real":
        by_p[r["period"]]["hits"].append((r, m))
lines += ["| periodo | sin desplazamientos (reales / controles) | reales con clave-palabra | controles con clave-palabra | azar (simulado) |", "|---|---|---|---|---|"]
for p in sorted(by_p):
    sim = np.mean([bool(matches(list(rng.integers(0, 24, p)), lex)) for _ in range(400)])
    d = by_p[p]
    dg = d.get("degen", [0, 0])
    lines.append(f"| {p} | {dg[0]} / {dg[1]} | {d['real'][1]}/{d['real'][0]} | {d['control'][1]}/{d['control'][0]} | {100*sim:.1f} % |")
lines += ["", "Una clave-palabra solo es indicio si aparece MÁS en reales que en controles y que por azar, y si el "
          "trabajo además tiene buena legibilidad frente a su control.", ""]
for p in sorted(by_p):
    for r, m in by_p[p]["hits"][:15]:
        lines.append(f"- #{r['id']} {r['page']} {r['scheme']} {r['direction']} {r['lang']} {r['mode']} p{p} "
                     f"L={r['legibility']:.3f} wz={r['word_z']:.1f}: " + "; ".join(f"{w} ({ls})" for w, ls in sorted(m)[:6]))
(ROOT / "results" / f"claves_{camp}.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
