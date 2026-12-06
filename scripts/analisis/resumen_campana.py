#!/usr/bin/env python3
"""Resumen de una campaña terminada (para contar resultados al usuario según acaban).

  .venv/bin/python -I scripts/analisis/resumen_campana.py <campaña> [<campaña> ...]

Por campaña: trabajos hechos, hallazgos vigentes, y para cada configuración real su diferencia con el
MEJOR de sus controles (ΔL legibilidad, Δwz palabras). Muestra: media de ΔL/Δwz (≈ 0 = sin señal),
% de reales que superan a su control, los 5 mejores por ΔL y por Δwz (con inicio del texto), y
desglose por lengua y por esquema (¿alguna destaca de forma sistemática? eso sería un indicio).
Escribe results/resumen_<campaña>.md.
"""
import sqlite3
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent.parent
con = sqlite3.connect(ROOT / "state" / "search.db", timeout=60)
con.row_factory = sqlite3.Row

CTL = """c.control!='real' AND c.campaign=j.campaign AND c.page=j.page AND c.scheme=j.scheme
  AND c.transp=j.transp AND c.lang=j.lang AND c.mode=j.mode AND c.period=j.period
  AND IFNULL(c.scorer,'quad')=IFNULL(j.scorer,'quad') AND IFNULL(c.pos,'none')=IFNULL(j.pos,'none')
  AND IFNULL(c.crib,'none')=IFNULL(j.crib,'none')"""


def resumen(camp: str) -> str:
    st = dict(con.execute("SELECT status, count(*) FROM jobs WHERE campaign=? GROUP BY 1", (camp,)).fetchall())
    rows = con.execute(f"""
      SELECT j.id, j.page, j.scheme, j.direction, j.lang, j.mode, j.period, IFNULL(j.pos,'none') pos,
             IFNULL(j.crib,'none') crib, IFNULL(j.transp,'none') transp, r.legibility L, r.word_z wz,
             r.long_hits lh, substr(r.plaintext,1,60) txt,
        (SELECT MAX(rc.legibility) FROM jobs c JOIN results rc ON rc.job_id=c.id WHERE {CTL}) cl,
        (SELECT MAX(rc.word_z) FROM jobs c JOIN results rc ON rc.job_id=c.id WHERE {CTL}) cw
      FROM jobs j JOIN results r ON r.job_id=j.id WHERE j.campaign=? AND j.control='real'""",
                       (camp,)).fetchall()
    rows = [r for r in rows if r["cl"] is not None]
    fnd = con.execute("SELECT count(*) FROM findings f JOIN jobs j ON j.id=f.job_id WHERE j.campaign=?",
                      (camp,)).fetchone()[0]
    out = [f"# Resumen de `{camp}`", "",
           f"Trabajos: {st}. Reales con control: {len(rows)}. **Hallazgos vigentes: {fnd}**.", ""]
    if not rows:
        return "\n".join(out + ["(sin resultados emparejados aún)"])
    dL = np.array([r["L"] - r["cl"] for r in rows])
    dW = np.array([r["wz"] - (r["cw"] or 0) for r in rows])
    out += [f"- ΔL media {dL.mean():+.3f} (mediana {np.median(dL):+.3f}); reales que superan a su control "
            f"en legibilidad: {100*(dL > 0).mean():.0f} %; ≥ +0,15: {(dL >= 0.15).sum()}",
            f"- Δwz media {dW.mean():+.2f}; reales con word_z ≥ 2: {sum(r['wz'] >= 2 for r in rows)} "
            f"({100*np.mean([r['wz'] >= 2 for r in rows]):.0f} %)", ""]

    def tabla(title, key):
        o = [f"### {title}", "", "| job | página | esquema | dir | lengua | modo | extra | ΔL | Δwz | wz | inicio |",
             "|---|---|---|---|---|---|---|---|---|---|---|"]
        for i in np.argsort(-key)[:5]:
            r = rows[i]
            extra = "/".join(x for x in (r["pos"], r["crib"], r["transp"]) if x != "none") or "-"
            o.append(f"| #{r['id']} | {r['page']} | {r['scheme']} | {r['direction']} | {r['lang']} | "
                     f"{r['mode']} p{r['period']} | {extra} | {dL[i]:+.3f} | {dW[i]:+.1f} | {r['wz']:.1f} | "
                     f"`{r['txt']}` |")
        return o + [""]
    out += tabla("Mejores por ΔL", dL) + tabla("Mejores por Δwz", dW)
    for field in ("lang", "scheme", "mode", "page"):
        g = defaultdict(list)
        for r, a, b in zip(rows, dL, dW):
            g[r[field]].append((a, b))
        if len(g) < 2:
            continue
        out += [f"### Por {field} (media ΔL / Δwz, n)", ""]
        items = sorted(g.items(), key=lambda kv: -np.mean([x[0] for x in kv[1]]))
        out.append(" · ".join(f"{k}: {np.mean([x[0] for x in v]):+.3f}/{np.mean([x[1] for x in v]):+.1f} "
                              f"({len(v)})" for k, v in items))
        out.append("")
    return "\n".join(out)


for c in sys.argv[1:]:
    txt = resumen(c)
    # polialfabéticos (period > 1): ¿la clave encontrada es una palabra? (claves_periodicas.py)
    if con.execute("SELECT 1 FROM jobs WHERE campaign=? AND period > 1 AND status='done' "
                   "AND IFNULL(scorer,'quad')!='ring' LIMIT 1", (c,)).fetchone():
        import subprocess
        subprocess.run([sys.executable, "-I", str(ROOT / "scripts" / "analisis" / "claves_periodicas.py"), c],
                       capture_output=True)
        txt += "\n\n" + (ROOT / "results" / f"claves_{c}.md").read_text()
    (ROOT / "results" / f"resumen_{c}.md").write_text(txt + "\n")
    print(txt)
    print()
