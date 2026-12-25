"""I3 (E103): ¿el escriba aprieta o estira al acercarse al margen derecho? (planificar la línea = sabe lo que viene: copia).

Con las cajas de palabra de E99 (results/imagenes/palabras.json). Por línea emparejada con ≥ 4 palabras y que llega al margen (no final de párrafo):
(1) ancho medido/previsto según la posición contada desde el final; (2) hueco tras cada palabra según la posición; (3) "largo natural" de la línea
(suma de anchos previstos + huecos medianos) frente al largo real: si aprieta para no pasarse, las líneas largas por naturaleza salen comprimidas
(pendiente < 1 y compresión que crece con el exceso). OJO: el corte de palabras usa los anchos previstos y amortigua el efecto (sesgo hacia 1).
"""
import json
from collections import defaultdict
from pathlib import Path
import numpy as np

RAIZ = Path(__file__).resolve().parents[2]
d = json.load(open(RAIZ / "results/imagenes/palabras.json"))
A = {"f58r", "f58v"}
res = {}
for grupo, fols in (("A", [f for f in d["paginas"] if f in A]), ("B", [f for f in d["paginas"] if f not in A])):
    porpos = defaultdict(list); huecos = defaultdict(list); nat, real, exceso = [], [], []
    for f in fols:
        P = d["paginas"][f]; r = P["px_por_glifo"]
        L = defaultdict(list)
        for w in P["palabras"]:
            L[w["linea_zl"]].append(w)
        fin = np.array([max(w["x1"] for w in ws) for ws in L.values()])
        margen = np.percentile(fin, 90)
        izq = np.percentile([min(w["x0"] for w in ws) for ws in L.values()], 20)
        for ln, ws in L.items():
            ws.sort(key=lambda w: w["x0"])
            if len(ws) < 4 or ws[-1]["x1"] < margen - 2 * r:     # no llega al margen: final de párrafo
                continue
            n = len(ws)
            for i, w in enumerate(ws):
                pos = n - 1 - i                                       # 0 = última
                porpos[min(pos, 5)].append(w["ancho_rel"])
                if i < n - 1:
                    huecos[min(pos - 1, 5)].append((ws[i + 1]["x0"] - w["x1"]) / r)
            pred = sum((w["x1"] - w["x0"]) / w["ancho_rel"] for w in ws)
            hmed = np.median([ws[i + 1]["x0"] - ws[i]["x1"] for i in range(n - 1)])
            nat.append((pred + (n - 1) * hmed) / r); real.append((ws[-1]["x1"] - ws[0]["x0"]) / r)
    nat, real = np.array(nat), np.array(real)
    s, c = np.polyfit(nat, real, 1)
    q = np.quantile(nat, [0, 1 / 3, 2 / 3, 1])
    comp = [float(np.median(real[(nat >= q[k]) & (nat <= q[k + 1])] / nat[(nat >= q[k]) & (nat <= q[k + 1])])) for k in range(3)]
    print(f"{grupo}: {len(nat)} líneas que llegan al margen")
    print("   ancho medido/previsto por posición desde el final (0 = última): " +
          ", ".join(f"{k}:{np.median(v):.3f} (n={len(v)})" for k, v in sorted(porpos.items())))
    print("   hueco tras la palabra (glifos) por posición desde el final (0 = hueco antes de la última): " +
          ", ".join(f"{k}:{np.median(v):.2f}" for k, v in sorted(huecos.items())))
    print(f"   largo real frente a natural: pendiente {s:.2f}; real/natural por tercios de largo natural {comp[0]:.3f} / {comp[1]:.3f} / {comp[2]:.3f}")
    res[grupo] = dict(lineas=len(nat), ancho_por_pos={k: float(np.median(v)) for k, v in porpos.items()},
                      hueco_por_pos={k: float(np.median(v)) for k, v in huecos.items()}, pendiente=float(s), compresion_tercios=comp)
(RAIZ / "results/imagenes/final_linea.json").write_text(json.dumps(res, indent=1))
