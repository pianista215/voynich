"""I9 (E107): ¿la columna de signos sueltos del margen de f49v es un ÍNDICE de clave por línea (como la letra índice del disco de Alberti)?
(1) Las líneas con el mismo signo de margen, ¿se parecen más (frecuencias de glifos) que las de signos distintos? Permutación de los signos.
(2) Homogeneidad: si cada línea tuviera su propia clave, sus frecuencias serían permutaciones distintas: χ² de homogeneidad de las líneas frente
    al de líneas sacadas al azar de un mismo texto (las líneas de f49v barajadas glifo a glifo entre sí). Control positivo: las mismas líneas con
    una sustitución distinta por línea (o por signo de margen) deben dar heterogeneidad clara y parecido por signo.
"""
import re, sys, json
from collections import Counter
from pathlib import Path
import numpy as np
RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ))
from voynich.tokenize import tokenize
L = [l for l in open(RAIZ / "data/raw/voynich/ZL3b-n.txt", encoding="latin-1") if l.startswith("<f49v.")]
idx, lines = [], []
pend = None
for l in L:
    m = re.match(r"^<f49v\.(\d+),(.)(.)(\d)>\s*(.*)$", l.rstrip())
    code, txt = m.group(3), m.group(5)
    txt = re.sub(r"<[^>]*>", "", txt); txt = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", txt).replace("{", "").replace("}", "").replace("'", "")
    if code == "L":
        pend = txt.strip()
    elif code == "P" and pend is not None:
        idx.append(pend); lines.append([t for w in re.split(r"[.,]", txt) if re.fullmatch("[a-z]+", w) for t in tokenize(w, "glyph")]); pend = None
print(len(lines), "líneas con signo:", " ".join(idx))
tipos = sorted({t for l in lines for t in l})
def mat(ls): return np.array([[Counter(l)[t] for t in tipos] for l in ls], float)
def jsd(p, q):
    p = p / p.sum(); q = q / q.sum(); m = (p + q) / 2
    f = lambda a: np.sum(a[a > 0] * np.log2(a[a > 0] / m[a > 0]))
    return 0.5 * f(p) + 0.5 * f(q)
def parecido(M, ix):
    n = len(M); s, d = [], []
    for i in range(n):
        for j in range(i + 1, n):
            (s if ix[i] == ix[j] else d).append(jsd(M[i] + 0.01, M[j] + 0.01))
    return np.mean(d) - np.mean(s)          # > 0: las del mismo signo se parecen más
def chi2(M):
    E = M.sum(1, keepdims=True) * M.sum(0, keepdims=True) / M.sum()
    return float(((M - E) ** 2 / np.maximum(E, 1e-9)).sum())
rng = np.random.default_rng(0)
def pruebas(ls, ix, nombre):
    M = mat(ls)
    obs = parecido(M, ix); nul = [parecido(M, list(rng.permutation(ix))) for _ in range(2000)]
    c = chi2(M)
    pool = [t for l in ls for t in l]; cn = []
    for _ in range(500):
        rng.shuffle(pool); k = 0; ll = []
        for l in ls:
            ll.append(pool[k:k + len(l)]); k += len(l)
        cn.append(chi2(mat(ll)))
    r = dict(parecido=float(obs), parecido_z=float((obs - np.mean(nul)) / np.std(nul)), chi2=c, chi2_nulo=float(np.mean(cn)), chi2_z=float((c - np.mean(cn)) / np.std(cn)))
    print(f"{nombre}: mismo signo se parece más: {obs:+.4f} bits (z={r['parecido_z']:+.1f}) | heterogeneidad χ² {c:.0f} frente a {np.mean(cn):.0f}±{np.std(cn):.0f} (z={r['chi2_z']:+.1f})")
    return r
res = {"real": pruebas(lines, idx, "f49v real")}
# control positivo: sustitución distinta POR SIGNO de margen (misma clave en las líneas con el mismo signo)
claves = {s: dict(zip(tipos, rng.permutation(tipos))) for s in set(idx)}
res["control_por_signo"] = pruebas([[claves[s][t] for t in l] for l, s in zip(lines, idx)], idx, "control (clave por signo)")
# control positivo débil: solo se permutan 6 glifos por signo (clave que cambia poco)
def parcial(s):
    sub = list(rng.choice(tipos, 6, replace=False)); perm = list(rng.permutation(sub)); d = {t: t for t in tipos}; d.update(zip(sub, perm)); return d
claves2 = {s: parcial(s) for s in set(idx)}
res["control_parcial"] = pruebas([[claves2[s][t] for t in l] for l, s in zip(lines, idx)], idx, "control (6 glifos permutados por signo)")
json.dump(res, open(RAIZ / "results/imagenes/margen_f49v.json", "w"), indent=1)
