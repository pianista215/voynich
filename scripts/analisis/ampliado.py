"""E118b · Imágenes AMPLIADAS (usuario 2026-12-28: "Sí adelante dale caña a todo"): las 9 páginas de E99/E100 + 45 descargadas (recetas
f103r-f116r, biológica f75r-f84v, herbario A) + f1r y f49v = 56 páginas de texto. Mismo procesado que E99 (líneas y palabras emparejadas con
ZL) y E100 (cortes de glifo), pero escrito APARTE para no tocar los resultados de E99-E106:
  results/imagenes/palabras_ampliado.json, glifos_ampliado.json (mismo formato que palabras.json / glifos.json["glifos"]).
Uso: nice -n 5 .venv/bin/python -W ignore scripts/analisis/ampliado.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ)); sys.path.insert(0, str(RAIZ / "scripts/analisis"))
import imagen as I  # noqa: E402

NUEVAS = ("f103r f103v f104r f105v f107v f108r f108v f111v f112r f113r f113v f114r f114v f115r f115v f116r "
          "f75r f75v f76r f76v f77r f77v f78r f78v f79r f79v f80r f80v f81r f81v f82r f82v f83r f83v f84r f84v "
          "f1r f3r f6v f8r f8v f17v f22r f42r f42v f49r f49v").split()
FOLIOS = I.FOLIOS + NUEVAS
PAL = I.OUT / "palabras_ampliado.json"
GLI = I.OUT / "glifos_ampliado.json"


def main():
    import glifos as G
    captura = {}
    procesa0 = I.procesa

    def procesa(folios, **kw):
        r = procesa0(folios, **kw)
        captura["r"] = r
        return r
    I.procesa = procesa
    T, segs, med = G.pipeline(FOLIOS)
    datos, anch, A, y, sol = captura["r"]
    # palabras: mismo formato que imagen.guarda, en otro archivo
    out0 = I.OUT / "palabras.json"
    copia = out0.read_bytes()
    try:
        I.guarda(datos, anch, sol)
        PAL.write_bytes(out0.read_bytes())
    finally:
        out0.write_bytes(copia)                  # palabras.json de E99 intacto
    gl = []
    for t, cuts in segs:
        for k, tok in enumerate(t["toks"]):
            gl.append(dict(folio=t["f"], linea=t["linea"], palabra=t["palabra"], k=k, x0=int(t["x0"] + cuts[k]), x1=int(t["x0"] + cuts[k + 1]),
                           transcrito=tok))
    GLI.write_text(json.dumps({"anchos": dict(med), "glifos": gl}, ensure_ascii=False))
    pags = json.loads(PAL.read_text())["paginas"]
    print("RESUMEN por página (líneas imagen / ZL / emparejadas, palabras):")
    for f in FOLIOS:
        p = pags.get(f)
        if p:
            print(f"  {f}: {p['lineas_img']} / {p['lineas_zl']} / {p['lineas_emparejadas']}, {len(p['palabras'])} palabras", flush=True)
    print("guardado", PAL, GLI, len(gl), "glifos")


if __name__ == "__main__":
    main()
