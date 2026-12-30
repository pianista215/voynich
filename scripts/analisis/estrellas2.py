"""E126d · CONFIRMACIÓN de las estrellas de las recetas (f103-f116), pedida por el usuario el 2026-12-30 ("Adelante").
E126c (scripts/analisis/estrellas.py) halló que los párrafos con estrella ROJA usan palabras algo distintas que los de estrella clara (p ≈ 0,01), pero con
detección automática solo de las rojas, los párrafos de ZL (que no siempre coinciden con las estrellas: f111r tiene 17 estrellas y 6 párrafos) y 17 páginas.
Aquí: TODAS las estrellas (rojas y claras) anotadas a ojo en las 23 páginas (results/imagenes/estrellas_manual.json), cada estrella abre un grupo de líneas
que llega hasta la siguiente estrella (o hasta un comienzo de párrafo de ZL sin estrella, que no cuenta). Antes, un desplazamiento común por página (≤ 1,5 líneas)
corrige el ajuste línea -> altura; luego cada estrella se pega al comienzo de párrafo de ZL más cercano a ≤ 1,6 líneas; si no hay, a la línea más cercana.
Pruebas (con y sin letra alta, decisión 16), con permutaciones de los colores DENTRO de cada página y un nulo que conserva la alternancia (giro/inversión):
  1. las 23 páginas;  2. RÉPLICA: solo las 6 páginas nuevas (f104r f108r f111r f111v f112r f114r), datos que E126c no vio;
  3. predicción fuera de muestra: Bayes ingenuo entrenado con las 17 páginas de E126c y evaluado en las 6 nuevas (AUC frente a permutaciones).
Uso: .venv/bin/python scripts/analisis/estrellas2.py -> results/estrellas2.md   (VMS_DESPL=1: con el desplazamiento por página -> results/estrellas2_despl.md)
"""
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.stats import rankdata

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts/analisis"))
from voynich import limpia  # noqa: E402
from voynich.search import pages  # noqa: E402
import estrellas as E  # noqa: E402

import os
DESPL = {}
DESPLAZAR = os.environ.get("VMS_DESPL") == "1"     # prueba de robustez (el ajuste es ambiguo: los párrafos vienen cada ~3 líneas)
NUEVAS = ["f104r", "f108r", "f111r", "f111v", "f112r", "f114r"]


def grupos():
    an = json.load(open(ROOT / "results/imagenes/estrellas_manual.json"))
    an.pop("_nota")
    pr = limpia.primeras()
    P = pages()
    out = []
    for f, est in an.items():
        L = P[f].lines
        n = len(L)
        zl = sorted(k + 1 for k in pr.get(f, ()))
        usados, marcas = set(), {}
        # la recta línea -> altura puede ir desplazada un trozo de línea en toda la página: se corrige con el desplazamiento común que mejor
        # casa las estrellas con los comienzos de párrafo de ZL (no mira colores ni texto)
        if zl and DESPLAZAR:
            dist = lambda d: sum(min(2.0, min(abs(z - (p + d)) for z in zl)) for p, _ in est)  # noqa: E731
            d = min(np.arange(-1.0, 1.01, 0.25), key=lambda d: (dist(d), abs(d)))
            est = [(p + d, c) for p, c in est]
            DESPL[f] = float(d)
        for pos, col in est:
            c = [(abs(z - pos), z) for z in zl if abs(z - pos) <= 1.6 and z not in usados]
            ln = min(c)[1] if c else int(min(n, max(1, round(pos))))
            while ln in marcas and ln < n:
                ln += 1
            usados.add(ln)
            marcas[ln] = col
        bordes = sorted(set(marcas) | set(zl))
        for i, b in enumerate(bordes):
            if b not in marcas:
                continue
            fin = bordes[i + 1] if i + 1 < len(bordes) else n + 1
            out.append({"f": f, "l0": b, "l1": fin - 1, "col": marcas[b], "texto": " ".join(L[b - 1:fin - 1])})
    return out


def perm_pag(lab, pag, rng, giro=False):
    p = lab.copy()
    for f in set(pag):
        ix = np.where(pag == f)[0]
        if giro:
            q = np.roll(lab[ix], rng.integers(1, len(ix))) if len(ix) > 1 else lab[ix]
            p[ix] = q[::-1] if rng.random() < 0.5 else q
        else:
            p[ix] = rng.permutation(p[ix])
    return p


def prueba(G, sel, sm, rng, nperm=500):
    pars = [(g["texto"], g["f"]) for g, s in zip(G, sel) if s]
    lab = np.array([g["col"] == "R" for g, s in zip(G, sel) if s], int)
    pag = np.array([g["f"] for g, s in zip(G, sel) if s])
    real = E.medidas(pars, lab, sm)
    n1 = {k: [] for k in real}
    n2 = {k: [] for k in real}
    for _ in range(nperm):
        for nul, giro in ((n1, False), (n2, True)):
            m = E.medidas(pars, perm_pag(lab, pag, rng, giro), sm)
            for k in m:
                nul[k].append(m[k])
    return real, {k: np.array(v) for k, v in n1.items()}, {k: np.array(v) for k, v in n2.items()}, len(lab), int(lab.sum())


def auc(s, y):
    r = rankdata(s)
    n1 = y.sum()
    n0 = len(y) - n1
    return (r[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)


def nb(entr, prueb):
    """entr/prueb: listas de (palabras, etiqueta). Devuelve puntuaciones log-razón por palabra."""
    C = {0: Counter(), 1: Counter()}
    for ws, y in entr:
        C[y].update(ws)
    V = set(C[0]) | set(C[1])
    n = {c: sum(C[c].values()) for c in C}
    return np.array([sum(np.log((C[1][w] + .5) / (n[1] + .5 * len(V))) - np.log((C[0][w] + .5) / (n[0] + .5 * len(V))) for w in ws) / max(1, len(ws))
                     for ws, _ in prueb])


def fuera_de_muestra(G, sm, rng, nperm=2000):
    tr = [(E.palabras(g["texto"], sm), int(g["col"] == "R")) for g in G if g["f"] not in NUEVAS]
    te = [(E.palabras(g["texto"], sm), int(g["col"] == "R")) for g in G if g["f"] in NUEVAS]
    pag = np.array([g["f"] for g in G if g["f"] in NUEVAS])
    s = nb(tr, te)
    y = np.array([t[1] for t in te])
    real = auc(s, y)
    nul = np.array([auc(s, perm_pag(y, pag, rng)) for _ in range(nperm)])
    return real, nul


def main():
    rng = np.random.default_rng(0)
    G = grupos()
    an = json.load(open(ROOT / "results/imagenes/estrellas_manual.json"))
    an.pop("_nota")
    seqs = [[c for _, c in v] for v in an.values()]
    r0 = E.rachas(seqs)
    rn = np.array([E.rachas([list(rng.permutation(s)) for s in seqs]) for _ in range(2000)])
    nr = sum(len(s) for s in seqs)
    o = ["# E126d · Confirmación: estrellas de las recetas anotadas a ojo (rojas y claras), 23 páginas", "",
         f"{nr} estrellas en {len(an)} páginas: {sum(c == 'R' for s in seqs for c in s)} rojas y {sum(c == 'C' for s in seqs for c in s)} claras "
         "(anotación a ojo, `results/imagenes/estrellas_manual.json`).", "",
         f"Alternancia: {r0} rachas (al azar {rn.mean():.1f} ± {rn.std():.1f}); "
         f"{sum(a != b for s in seqs for a, b in zip(s, s[1:]))} de {sum(len(s) - 1 for s in seqs)} estrellas seguidas cambian de color.", "",
         "| página | secuencia |", "|---|---|"]
    for f, v in an.items():
        o.append(f"| {f}{' (nueva)' if f in NUEVAS else ''} | {''.join(c if c == 'R' else '·' for _, c in v)} |")
    o += ["", f"{len(G)} grupos de líneas con estrella ({sum(g['col'] == 'R' for g in G)} rojos).", "",
          "## Diferencias de texto entre colores (p = fracción del nulo ≥ real)", "",
          "| conjunto | letra alta | n (rojos) | medida | real | nulo permutado | p | nulo con alternancia | p |", "|---|---|---|---|---|---|---|---|---|"]
    conj = {"23 páginas": [True] * len(G),
            "6 nuevas (réplica)": [g["f"] in NUEVAS for g in G],
            "17 de E126c": [g["f"] not in NUEVAS for g in G]}
    for nom, sel in conj.items():
        for sm in (False, True):
            real, n1, n2, n, nr_ = prueba(G, sel, sm, rng)
            for k in real:
                o.append(f"| {nom} | {'sin' if sm else 'con'} | {n} ({nr_}) | {k} | {real[k]:.4f} | {n1[k].mean():.4f} ± {n1[k].std():.4f} | "
                         f"{np.mean(n1[k] >= real[k]):.3f} | {n2[k].mean():.4f} | {np.mean(n2[k] >= real[k]):.3f} |")
            print(nom, sm, {k: (round(real[k], 4), round(float(np.mean(n1[k] >= real[k])), 3)) for k in real}, flush=True)
    o += ["", "## Predicción fuera de muestra (entrenar con las 17 páginas de E126c, adivinar el color en las 6 nuevas)", "",
          "| letra alta | AUC | nulo (permutación dentro de página) | p |", "|---|---|---|---|"]
    for sm in (False, True):
        real, nul = fuera_de_muestra(G, sm, rng)
        o.append(f"| {'sin' if sm else 'con'} | {real:.3f} | {nul.mean():.3f} ± {nul.std():.3f} | {np.mean(nul >= real):.4f} |")
        print("AUC", sm, real, nul.mean(), np.mean(nul >= real), flush=True)
    # palabras más ligadas a cada color (23 páginas, sin letra alta)
    C = {"R": Counter(), "C": Counter()}
    for g in G:
        C[g["col"]].update(E.palabras(g["texto"], True))
    nR, nC = sum(C["R"].values()), sum(C["C"].values())
    filas = []
    for w in set(C["R"]) | set(C["C"]):
        a, b = C["R"][w], C["C"][w]
        if a + b >= 15:
            filas.append((np.log((a + .5) / nR) - np.log((b + .5) / nC), w, a, b))
    filas.sort()
    o += ["", f"## Palabras más desequilibradas (≥ 15 apariciones; palabras en grupos rojos {nR}, claros {nC})", "",
          "| más en claros | rojo / claro | más en rojos | rojo / claro |", "|---|---|---|---|"]
    for (x1, w1, a1, b1), (x2, w2, a2, b2) in zip(filas[:12], filas[::-1][:12]):
        o.append(f"| {w1} | {a1} / {b1} | {w2} | {a2} / {b2} |")
    (ROOT / f"results/estrellas2{'_despl' if DESPLAZAR else ''}.md").write_text("\n".join(o) + "\n")
    json.dump(G, open(ROOT / "results/imagenes/estrellas_grupos.json", "w"), ensure_ascii=False, indent=0)
    print("\n".join(o))


if __name__ == "__main__":
    main()
