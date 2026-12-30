"""E127b · ¿El rótulo de cada CARA de f67r2 tiene que ver con el texto de SU sector? (seguimiento de E127, usuario 2026-12-30: "vamos a pensar sobre él").
f67r2 tiene 12 sectores (ZL: numerados desde las 9-10 en el sentido del reloj, como las caras): en cada uno un párrafo corto (anillo del medio, loci Pb, a
veces con una palabra de "encabezado" L0) y, por fuera, un rótulo rojo (loci L0 1-12, "empezando a las 10"). Para cada rótulo de cara k: distancia de
edición (glifos, normalizada) a la palabra más parecida del párrafo del sector j y al rótulo rojo j. ¿Es menor para j = k que para los demás sectores?
Nulo: los 12 giros del círculo (j = k + d) y 5000 asignaciones al azar. Con y sin letra alta.
Uso: .venv/bin/python scripts/analisis/caras_sector.py -> results/caras_sector.md
"""
import re
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts/analisis"))
from caras_f67r2 import ed, glif, limpio  # noqa: E402
from voynich.search import pages  # noqa: E402

RAW = ROOT / "data/raw/voynich/ZL3b-n.txt"


def sectores():
    """Lee los loci de f67r2 en el orden de ZL: 12 rojos de fuera, 12 bloques Pb (+ encabezado L0 que les sigue), 12 Ls (caras)."""
    rojos, bloques, caras = [], [], []
    for ln in RAW.read_text(errors="ignore").splitlines():
        m = re.match(r"<f67r2\.(\d+),([@+&])(\w+)>\s+(.*)", ln)
        if not m:
            continue
        n, sig, loc, txt = int(m.group(1)), m.group(2), m.group(3), m.group(4)
        txt = re.sub(r"<[^>]*>", "", txt)
        txt = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", txt)
        txt = re.sub(r"\{[^}]*\}", "", txt)
        ws = [w for w in re.split(r"[.,]", txt) if re.fullmatch("[a-z]+", w)]
        if n <= 12:
            rojos.append(ws)
        elif loc == "Pb":
            if sig == "@":
                bloques.append({"texto": [], "enc": []})
            bloques[-1]["texto"] += ws
        elif loc == "L0" and n < 52:
            bloques[-1]["enc"] += ws
        elif loc == "Ls":
            caras.append(ws)
    assert len(rojos) == 12 and len(bloques) == 12 and len(caras) == 12, (len(rojos), len(bloques), len(caras))
    return rojos, bloques, caras


def dmin(a, B, sm):
    """distancia del rótulo a (lista de palabras) a la lista B: media, sobre las palabras de a de >= 3 letras, de la mínima distancia a una palabra de B."""
    xs = [w for w in a if len(w) >= 3] or a
    return float(np.mean([min(ed(glif(x, sm), glif(y, sm)) for y in B) for x in xs]))


def main():
    rojos, bloques, caras = sectores()
    rng = np.random.default_rng(0)
    o = ["# E127b · ¿El rótulo de cada cara de f67r2 se parece al texto de su sector?", "",
         "| sector | cara | rótulo rojo de fuera | encabezado | párrafo del sector |", "|---|---|---|---|---|"]
    for k in range(12):
        o.append(f"| {k + 1} | {' '.join(caras[k])} | {' '.join(rojos[k])} | {' '.join(bloques[k]['enc'])} | {' '.join(bloques[k]['texto'])} |")
    for sm in (False, True):
        o += ["", f"## {'Sin' if sm else 'Con'} letra alta inicial", "",
              "| comparado con | propio sector (d = 0) | media otros | mejor giro d | p (giros) | p (5000 al azar) |", "|---|---|---|---|---|---|"]
        for nom, dest in (("párrafo del sector", [b["texto"] + b["enc"] for b in bloques]), ("rótulo rojo de fuera", rojos)):
            D = np.array([[dmin(caras[k], dest[j], sm) for j in range(12)] for k in range(12)])
            gir = np.array([np.mean([D[k, (k + d) % 12] for k in range(12)]) for d in range(12)])
            al = np.array([np.mean(D[np.arange(12), rng.permutation(12)]) for _ in range(5000)])
            o.append(f"| {nom} | {gir[0]:.3f} | {np.mean(D[~np.eye(12, dtype=bool)]):.3f} | {int(np.argmin(gir))} ({gir.min():.3f}) | "
                     f"{np.mean(gir <= gir[0]):.3f} | {np.mean(al <= gir[0]):.3f} |")
            if nom == "párrafo del sector" and not sm:
                o.append("")
                o.append("Palabra más parecida del propio sector: " + "; ".join(
                    f"{' '.join(caras[k])} → {min(dest[k], key=lambda y: min(ed(glif(x), glif(y)) for x in caras[k] if len(x) >= 3 or len(caras[k]) == 1))}"
                    for k in range(12)))
                o.append("")
            print(sm, nom, gir.round(3), flush=True)
    (ROOT / "results/caras_sector.md").write_text("\n".join(o) + "\n")
    print("\n".join(o))


if __name__ == "__main__":
    main()
