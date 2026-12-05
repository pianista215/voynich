#!/usr/bin/env python3
"""Auditoría de cobertura: que NINGUNA posibilidad encolada se quede sin procesar o sin evaluar.

Comprueba, por campaña:
  1. trabajos pendientes cuya lengua no tiene modelo (el buscador los saltaría para siempre);
  2. trabajos 'running' sin proceso vivo / 'done' sin resultado / resultados con NaN;
  3. trabajos reales SIN control emparejado (nunca podrían ser hallazgo);
  4. cobertura de lenguas: campañas a las que les falta alguna lengua de config/languages.yaml
     (p. ej. la_rit, añadida después de planificar las primeras);
  5. "casi hallazgos": reales que superan a su control en legibilidad o en palabras pero se
     quedan por debajo de algún umbral (para revisarlos a mano y no perder nada).
Escribe results/auditoria.md.  Uso: .venv/bin/python scripts/auditoria.py
"""
import math
import sqlite3
import sys
import time
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

con = sqlite3.connect(ROOT / "state" / "search.db", timeout=30)
con.row_factory = sqlite3.Row
langs = list(yaml.safe_load((ROOT / "config" / "languages.yaml").read_text()).keys())
models = {p.parent.name for p in (ROOT / "data" / "lang").glob("*/model.npz")}
th = yaml.safe_load((ROOT / "config" / "search.yaml").read_text())["findings"]
out = [f"# Auditoría de cobertura ({time.strftime('%Y-%m-%d %H:%M')})", ""]
problems = 0

# 1
rows = con.execute("SELECT campaign, lang, count(*) n FROM jobs WHERE status='pending' "
                   "GROUP BY 1,2").fetchall()
bad = [r for r in rows if r["lang"] not in models]
out.append("## 1. Pendientes sin modelo de lengua")
out += [f"- **{r['campaign']} · {r['lang']}: {r['n']}**" for r in bad] or ["- ninguno ✅"]
problems += len(bad)

# 2
out += ["", "## 2. Estados incoherentes"]
n_done_nores = con.execute("SELECT count(*) FROM jobs j WHERE status='done' AND NOT EXISTS "
                           "(SELECT 1 FROM results r WHERE r.job_id=j.id)").fetchone()[0]
nan = [r[0] for r in con.execute("SELECT job_id, legibility, word_z FROM results")
       if r[1] is None or r[2] is None or math.isnan(r[1]) or math.isnan(r[2])]
running = con.execute("SELECT COALESCE(worker,'gpu') w, count(*) FROM jobs WHERE status='running' "
                      "GROUP BY 1").fetchall()
out.append(f"- 'done' sin resultado: {n_done_nores} {'✅' if not n_done_nores else '❌'}")
out.append(f"- resultados con NaN: {len(nan)} {'✅' if not nan else '❌ ' + str(nan[:20])}")
out.append(f"- 'running' ahora: {dict((r[0], r[1]) for r in running)} (≤ 16 por trabajador = 1 lote)")
problems += n_done_nores + len(nan)

# 3
ctl_cond = """c.control!='real' AND c.campaign=j.campaign AND c.page=j.page AND c.scheme=j.scheme
  AND c.transp=j.transp AND c.lang=j.lang AND c.mode=j.mode AND c.period=j.period
  AND IFNULL(c.scorer,'quad')=IFNULL(j.scorer,'quad') AND IFNULL(c.pos,'none')=IFNULL(j.pos,'none')
  AND IFNULL(c.crib,'none')=IFNULL(j.crib,'none')"""
orph = con.execute(f"""SELECT j.campaign, count(*) n FROM jobs j WHERE j.control='real'
  AND NOT EXISTS (SELECT 1 FROM jobs c WHERE {ctl_cond}) GROUP BY 1""").fetchall()
out += ["", "## 3. Reales sin control encolado (nunca podrían ser hallazgo)"]
out += [f"- **{r['campaign']}: {r['n']}**" for r in orph] or ["- ninguno ✅"]
problems += sum(r["n"] for r in orph)

# 4
out += ["", "## 4. Cobertura de lenguas por campaña"]
for camp, in con.execute("SELECT DISTINCT campaign FROM jobs ORDER BY 1"):
    have = {r[0] for r in con.execute("SELECT DISTINCT lang FROM jobs WHERE campaign=?", (camp,))}
    miss = [l for l in langs if l not in have]
    out.append(f"- {camp}: {'todas ✅' if not miss else 'faltan ' + ', '.join(miss)}")

# 5
q = f"""SELECT j.id, j.campaign, j.page, j.scheme, j.direction, j.lang, j.mode, j.period,
  IFNULL(j.pos,'none') pos, IFNULL(j.crib,'none') crib, r.legibility L, r.word_z wz, r.long_hits lh,
  (SELECT MAX(rc.legibility) FROM jobs c JOIN results rc ON rc.job_id=c.id WHERE {ctl_cond}) ctl,
  (SELECT MAX(rc.word_z) FROM jobs c JOIN results rc ON rc.job_id=c.id WHERE {ctl_cond}) cwz,
  substr(r.plaintext,1,70) txt
  FROM jobs j JOIN results r ON r.job_id=j.id WHERE j.control='real'"""
near = []
for r in con.execute(q).fetchall():
    if r["ctl"] is None:
        continue
    d, dwz = r["L"] - r["ctl"], r["wz"] - (r["cwz"] or 0)
    # la mitad de cualquiera de los umbrales y con palabras no negativas
    if r["wz"] >= 1.0 and (d >= th["min_delta_vs_control"] / 2 or
                           (dwz >= th["min_word_z_vs_control"] / 2 and r["lh"] >= 2 and d > 0)):
        near.append((d + dwz / 10, r, d, dwz))
near.sort(key=lambda x: -x[0])
out += ["", f"## 5. Casi hallazgos (≥ mitad de un umbral, word_z ≥ 1): {len(near)}",
        "Para revisión manual: no son hallazgos, pero así no se pierde nada por un umbral.", "",
        "| job | campaña | página | esquema | dir | lengua | modo | pos/crib | ΔL | Δwz | wz | largas | inicio |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
for _, r, d, dwz in near[:40]:
    out.append(f"| #{r['id']} | {r['campaign']} | {r['page']} | {r['scheme']} | {r['direction']} | "
               f"{r['lang']} | {r['mode']} p{r['period']} | {r['pos']}/{r['crib']} | {d:+.3f} | "
               f"{dwz:+.1f} | {r['wz']:.1f} | {r['lh']} | `{r['txt']}` |")
out += ["", f"**Problemas de cobertura: {problems}**"]
(ROOT / "results" / "auditoria.md").write_text("\n".join(out) + "\n")
print("\n".join(out[:40]))
print(f"... casi hallazgos: {len(near)} · problemas: {problems}")
