#!/usr/bin/env python3
"""Galería de REVISIÓN HUMANA por campaña (petición del usuario, 2026-12-06: "no seas muy duro con la
legibilidad: a ver si estamos cerca, nosotros lo veríamos y el algoritmo lo tira").

No filtra nada: ordena los resultados reales por un criterio pensado para el OJO, independiente de los
cuadrigramas: COBERTURA = fracción de letras del descifrado que pueden trocearse en palabras reales de
la lengua de >= 4 letras (segmentación óptima por programación dinámica, léxico de 20.000 formas del
corpus). Un descifrado a medias (frases sueltas legibles entre galimatías) sube aquí aunque su
legibilidad global sea mediocre. Se compara con la cobertura de sus controles (Δcob).

Escribe results/revision/<campaña>.md con los 15 mejores por Δcob y por cobertura, con el texto troceado
(palabras reconocidas EN MAYÚSCULAS) para leerlo a ojo.
  .venv/bin/python -I scripts/analisis/revision.py <campaña> [...]
"""
import sqlite3
import sys
from collections import Counter
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))
from voynich import langmodel as L  # noqa: E402

MINW, MAXW = 4, 14


@lru_cache(maxsize=None)
def lexicon(lang: str, n: int = 20000) -> frozenset:
    words = (ROOT / "data" / "lang" / lang / "corpus.txt").read_text().split()
    out = set()
    for w, _ in Counter(w for w in words if len(w) >= MINW).most_common(n):
        ids = L.to_ids(w)
        if len(ids) == len(w):
            out.add("".join(L.ALPHABET[i] for i in ids))
    return frozenset(out)


def segment(text: str, lex: frozenset):
    """Máxima cobertura con palabras del léxico (>= MINW). Devuelve (cobertura, texto marcado)."""
    n = len(text)
    best = [0] * (n + 1)
    back = [None] * (n + 1)
    for i in range(1, n + 1):
        best[i], back[i] = best[i - 1], None
        for L_ in range(MINW, min(MAXW, i) + 1):
            if text[i - L_:i] in lex and best[i - L_] + L_ > best[i]:
                best[i], back[i] = best[i - L_] + L_, L_
    parts, i = [], n
    while i > 0:
        if back[i]:
            parts.append(" " + text[i - back[i]:i].upper() + " "); i -= back[i]
        else:
            parts.append(text[i - 1]); i -= 1
    return (best[n] / n if n else 0.0), "".join(reversed(parts)).replace("  ", " ").strip()


CTL = """c.control!='real' AND c.campaign=j.campaign AND c.page=j.page AND c.scheme=j.scheme
  AND c.transp=j.transp AND c.lang=j.lang AND c.mode=j.mode AND c.period=j.period
  AND IFNULL(c.scorer,'quad')=IFNULL(j.scorer,'quad') AND IFNULL(c.pos,'none')=IFNULL(j.pos,'none')
  AND IFNULL(c.crib,'none')=IFNULL(j.crib,'none')"""


def review(camp: str, top: int = 15) -> str:
    con = sqlite3.connect(ROOT / "state" / "search.db", timeout=120)
    con.row_factory = sqlite3.Row
    rows = con.execute("""SELECT j.id, j.page, j.scheme, j.direction, j.lang, j.mode, j.period,
             IFNULL(j.pos,'none') pos, IFNULL(j.crib,'none') crib, j.control, r.legibility L, r.word_z wz,
             r.plaintext t FROM jobs j JOIN results r ON r.job_id=j.id WHERE j.campaign=?""",
                       (camp,)).fetchall()
    cov = {r["id"]: segment((r["t"] or "").replace(" ", "")[:1500], lexicon(r["lang"]))[0] for r in rows}
    key = lambda r: (r["page"], r["scheme"], r["lang"], r["mode"], r["period"], r["pos"], r["crib"])
    ctl = {}
    for r in rows:
        if r["control"] != "real":
            ctl[key(r)] = max(ctl.get(key(r), 0.0), cov[r["id"]])
    real = [r for r in rows if r["control"] == "real"]
    if not real:
        return f"# Revisión `{camp}`\n\n(sin resultados)"
    import numpy as np
    d = {r["id"]: cov[r["id"]] - ctl.get(key(r), 0.0) for r in real}
    out = [f"# Revisión humana de `{camp}`", "",
           "Cobertura = % de letras del descifrado que forman palabras reales de ≥ 4 letras de su lengua "
           "(MAYÚSCULAS en el texto). Δcob = frente al mejor de sus controles. No es un filtro: es para leer.",
           "", f"Reales: {len(real)}. Cobertura media real {100*np.mean([cov[r['id']] for r in real]):.1f} % · "
           f"controles {100*np.mean(list(ctl.values()) or [0]):.1f} % · Δcob medio {100*np.mean(list(d.values())):+.1f} pt", ""]
    for title, order in (("Mejores por Δcob (frente a su control)", lambda r: -d[r["id"]]),
                         ("Mejores por cobertura absoluta", lambda r: -cov[r["id"]])):
        out += [f"## {title}", ""]
        for r in sorted(real, key=order)[:top]:
            c, marked = segment((r["t"] or "").replace(" ", "")[:300], lexicon(r["lang"]))
            extra = "/".join(x for x in (r["pos"], r["crib"]) if x != "none")
            out += [f"**#{r['id']}** {r['page']} · {r['scheme']} · {r['direction']} · {r['lang']} · {r['mode']} "
                    f"p{r['period']} {extra} — cobertura {100*cov[r['id']]:.0f} % (Δ {100*d[r['id']]:+.0f} pt), "
                    f"L={r['L']:.2f}, wz={r['wz']:.1f}", "", f"> {marked[:260]}", ""]
    return "\n".join(out)


if __name__ == "__main__":
    (ROOT / "results" / "revision").mkdir(parents=True, exist_ok=True)
    for c in sys.argv[1:]:
        txt = review(c)
        (ROOT / "results" / "revision" / f"{c}.md").write_text(txt + "\n")
        print(txt[:3000])
