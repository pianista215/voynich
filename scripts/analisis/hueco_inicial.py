"""E109b: ¿el primer glifo de la línea está más SEPARADO del resto de su palabra que en las palabras de dentro de la línea?

Cortes de glifo de E100 y hueco físico de E106 en la 1.ª frontera de cada palabra. Comparación para la MISMA pareja de glifos (permutación
del rótulo inicial/no inicial dentro de cada pareja), en las 9 fotos y en f58r párrafo 3 aparte (sin la 1.ª línea de párrafo: decisión 16).

Uso: .venv/bin/python scripts/analisis/hueco_inicial.py → results/imagenes/hueco_inicial.json
"""
import json, sys
from pathlib import Path
import numpy as np
RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ)); sys.path.insert(0, str(RAIZ / "scripts/analisis"))
import glifos as G
from unidades import frontera_hueco, prueba_rotulo
from margen_izq import parrafos

T, segs, med = G.pipeline()
pp = {f: parrafos(f) for f in {t["f"] for t, _ in segs}}
filas, f58 = [], []
for t, cuts in segs:
    if len(t["toks"]) < 2:
        continue
    pi = pp[t["f"]].get(t["linea"])
    if pi and pi[1] and t["nw"] == 0:
        continue                                   # 1.ª palabra de 1.ª línea de párrafo (letra alta): fuera
    h = frontera_hueco(t, cuts[1])
    par = f"{t['toks'][0]}|{t['toks'][1]}"
    filas.append((par, t["nw"] == 0, h))
    if t["f"] == "f58r" and t["linea"] >= 27 and t["nw"] == 0:
        f58.append((t["linea"], t["palabra"], round(h, 2)))
R = prueba_rotulo(filas)
h0 = np.array([h for p, r, h in filas if r]); h1 = np.array([h for p, r, h in filas if not r])
print(f"inicial de línea: hueco medio {h0.mean():.3f} (n={len(h0)}), unidas {np.mean(h0==0):.0%} | resto {h1.mean():.3f} (n={len(h1)}), unidas {np.mean(h1==0):.0%}")
print(f"misma pareja: diferencia {R['dif_hueco']:+.3f} glifos z={R['z_hueco']:+.1f}; unión {R['dif_union']:+.1%} z={R['z_union']:+.1f} ({R['pares']} parejas)")
print("f58r par 3 (1.ª frontera de la 1.ª palabra):", sorted(f58))
(RAIZ / "results/imagenes/hueco_inicial.json").write_text(json.dumps(dict(prueba=R, media_ini=float(h0.mean()), media_resto=float(h1.mean()),
    n_ini=len(h0), f58r_par3=sorted(f58)), ensure_ascii=False, indent=1, default=float))
