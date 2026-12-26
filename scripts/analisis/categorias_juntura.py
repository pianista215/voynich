"""E111b: ¿el orden entre clases del Voynich es solo la JUNTURA (último glifo de una palabra ↔ primer glifo de la siguiente)?

Nulo "juntura": en las líneas de prueba, cada palabra interior se cambia por otra al azar (de la misma mitad del texto) con el MISMO primer y
último carácter; así se conservan las dos junturas y todo lo demás se rompe. Si la IM entre clases baja poco → el orden es juntura (tipo
fonético/ortográfico); si baja mucho → hay orden más allá de la juntura. Mismo cálculo en latín e italiano para comparar.
También: matriz observado/esperado entre clases del Voynich (qué clase sigue a cuál).
Uso: .venv/bin/python scripts/analisis/categorias_juntura.py → results/categorias_juntura.json
"""
import json, sys
from collections import defaultdict
from pathlib import Path
import numpy as np
RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ)); sys.path.insert(0, str(RAIZ / "scripts/analisis"))
from categorias import aprende, im_clases, lineas_voynich, lineas_corpus

rng = np.random.default_rng(112); K = 8
def juntura(lineas, pool):
    out = []
    for l in lineas:
        if len(l) <= 2:
            out.append(l); continue
        m = [l[0]]
        for w in l[1:-1]:
            c = pool.get((w[0], w[-1]))
            m.append(c[rng.integers(len(c))] if c else w)
        out.append(m + [l[-1]])
    return out

res = {}
V = lineas_voynich()
ntok = sum(map(len, V))
for nom, L in {"voynich": V, "voynich_B": lineas_voynich(solo="B"), "latin": lineas_corpus("la", ntok), "italiano": lineas_corpus("it", ntok)}.items():
    par, imp = L[0::2], L[1::2]
    cls, frec = aprende(par, K, rng)
    pool = defaultdict(list)
    for l in imp:
        for w in l[1:-1]:
            pool[(w[0], w[-1])].append(w)
    real = im_clases(imp, cls, K)[0]
    bar = np.mean([im_clases(imp, cls, K, rng, True)[0] for _ in range(100)])
    jun = np.mean([im_clases(juntura(imp, pool), cls, K)[0] for _ in range(100)])
    frac = (jun - bar) / (real - bar)
    res[nom] = dict(real=real, barajado=float(bar), juntura=float(jun), fraccion_explicada_por_juntura=float(frac))
    print(f"{nom:10s} IM real {real:.4f} | barajado {bar:.4f} | conservando junturas {jun:.4f} → la juntura explica {frac:.0%} del orden")

# matriz observado/esperado del Voynich (clases sobre todo el texto)
cls, frec = aprende(V, K, rng)
J = np.zeros((K, K))
for l in V:
    for a, b in zip(l, l[1:]):
        if a in cls and b in cls:
            J[cls[a], cls[b]] += 1
E = J.sum(1, keepdims=True) * J.sum(0, keepdims=True) / J.sum()
R = J / E
ej = {c: sorted([w for w in cls if cls[w] == c], key=lambda w: -frec[w])[:6] for c in range(K)}
print("clases:", {c: " ".join(v) for c, v in ej.items()})
print("obs/esp (fila = palabra, columna = la siguiente):")
for i in range(K):
    print(f"  {i}: " + " ".join(f"{R[i, j]:4.2f}" for j in range(K)))
res["voynich_obs_esp"] = R.round(2).tolist(); res["voynich_ejemplos"] = ej
(RAIZ / "results/categorias_juntura.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
