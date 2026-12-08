"""¿Currier A y B = misma lengua con dos ortografías/claves? (2026-12-08)
Vocabulario compartido entre dos textos de 10.000 palabras: % de tipos frecuentes (top-300) de uno presentes en el
otro y correlación de rangos (Spearman) de las frecuencias de las palabras compartidas. Calibración: dos mitades
del mismo dialecto / misma lengua (igual ortografía), y pares de lenguas emparentadas (distinta ortografía).
Si A y B fueran la misma lengua con OTRA clave, apenas compartirían palabras (como dos lenguas); si fueran el mismo
sistema, compartirían como dos mitades del mismo texto.
Reproducir: nice .venv/bin/python -I scripts/analisis/dialectos.py -> results/dialectos.md"""
import sys
from collections import Counter
import numpy as np
sys.path.insert(0, ".")
from voynich.search import pages
def sample(sec):
    ws = []
    for p in pages().values():
        if p.currier == sec and p.illustration != "combo":
            ws += [w for w in p.text_spaced.split() if "?" not in w]
    return ws
def compare(a, b, top=300):
    ca, cb = Counter(a), Counter(b)
    ta = [w for w, _ in ca.most_common(top)]
    shared = [w for w in ta if w in cb]
    ra = {w: i for i, (w, _) in enumerate(ca.most_common())}; rb = {w: i for i, (w, _) in enumerate(cb.most_common())}
    if len(shared) > 5:
        x = np.array([ra[w] for w in shared]); y = np.array([rb[w] for w in shared])
        rho = np.corrcoef(np.argsort(np.argsort(x)), np.argsort(np.argsort(y)))[0, 1]
    else:
        rho = float("nan")
    return 100 * len(shared) / top, rho
A, B = sample("A"), sample("B")
N = 10000
rows = [("Voynich A vs Voynich B", A[:N], B[:N]), ("Voynich A (1.ª mitad) vs A (2.ª mitad)", A[:N // 2 * 2][:len(A)//2][:N], A[len(A)//2:][:N]),
        ("Voynich B (1.ª mitad) vs B (2.ª mitad)", B[:len(B)//2][:N], B[len(B)//2:][:N])]
def lang(l, off=0.3):
    w = open(f"data/lang/{l}/corpus.txt").read().split(); i = int(len(w) * off); return w[i:i + N]
rows += [("latín vs latín (otra parte)", lang("la", .2), lang("la", .7)), ("castellano s. XV vs castellano antiguo", lang("osp_xv"), lang("osp_med")),
         ("galaicoportugués vs gallego/portugués s. XV", lang("gp"), lang("gl_pt_xv")), ("catalán vs occitano", lang("ca"), lang("oc")),
         ("italiano vs latín", lang("it"), lang("la")), ("francés vs occitano", lang("fr"), lang("oc"))]
out = ["# ¿Dialectos A y B = misma lengua con dos ortografías?", "", "| par | % del top-300 compartido | correlación de rangos |", "|---|---|---|"]
for name, a, b in rows:
    sh, rho = compare(a, b)
    out.append(f"| {name} | {sh:.0f} % | {rho:+.2f} |")
open("results/dialectos.md", "w").write("\n".join(out) + "\n"); print("\n".join(out))
