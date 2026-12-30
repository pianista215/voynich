"""E122 · Regla florentina CON NULOS (hueco abierto de E74). Clave de Capponi (h. 1487): c_i = c_{i-1} + 1 + p_i en un alfabeto de signos en
orden secreto, más signos NULOS que no mueven el estado. Sin los nulos, cada fila P(signo | anterior) es la MISMA distribución cambiada de sitio:
todas las filas con la misma entropía (dispersión ~0) y signos casi equiprobables. Con nulos metidos, la huella se emborrona (E74 no lo midió).
Prueba: para cada conjunto Z de 0-4 tipos de glifo candidatos a nulo (entre los 18 más frecuentes), quitar Z y medir la dispersión de la entropía
por fila (como E74, filas con >= 300 casos, submuestreadas al mismo n) y la uniformidad H1/log2(K). Control positivo: latín cifrado así con 3
nulos al 20 % y 2 % de signos cambiados (decisión 17): el Z verdadero debe salir el primero con dispersión ~0. Con y sin letra alta (decisión 16).
Uso: .venv/bin/python scripts/analisis/florentino_nulos.py  -> results/florentino_nulos.md
"""
import itertools
import os
import sys
import time
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/analisis"))
from voynich import pareja  # noqa: E402
from voynich.langmodel import ALPHABET  # noqa: E402
from voynich.tokenize import tokenize  # noqa: E402

POOL, KMAX = 18, 4


def filas(L, minimo=300, rng=None):
    """-> (filas, dispersión de la entropía por fila, uniformidad H1/log2 K). Mismo criterio que E74, vectorizado."""
    rng = rng or np.random.default_rng(0)
    syms = sorted({x for ln in L for x in ln}); ix = {s: i for i, s in enumerate(syms)}; K = len(syms)
    T = np.zeros((K, K))
    for ln in L:
        if len(ln) > 1:
            a = np.array([ix[x] for x in ln]); np.add.at(T, (a[:-1], a[1:]), 1)
    n = T.sum(1); ok = n >= minimo
    if ok.sum() < 3:
        return int(ok.sum()), float("nan"), float("nan")
    H = []
    for r in np.flatnonzero(ok):
        S = rng.multinomial(minimo, T[r] / n[r], 30) / minimo
        H.append(np.mean(-(np.where(S > 0, S * np.log2(np.maximum(S, 1e-12)), 0)).sum(1)))
    H = np.array(H); w = n[ok] / n[ok].sum(); m = w @ H
    f = Counter(x for ln in L for x in ln); p = np.array(list(f.values()), float); p /= p.sum()
    return int(ok.sum()), float(np.sqrt(w @ (H - m) ** 2)), float(-(p * np.log2(p)).sum() / np.log2(K))


def criba(L, etiqueta, verdad=None):
    cnt = Counter(x for ln in L for x in ln)
    pool = [t for t, _ in cnt.most_common(POOL)]
    res = []
    t0 = time.time()
    for k in range(KMAX + 1):
        for Z in itertools.combinations(pool, k):
            z = set(Z)
            L2 = [[x for x in ln if x not in z] for ln in L]
            nf, disp, uni = filas(L2)
            if nf >= 3:
                res.append((disp, uni, nf, Z))
    res.sort(key=lambda r: r[0])
    base = next(r for r in res if not r[3])
    rv = next((r for r in res if verdad is not None and set(r[3]) == set(verdad)), None)
    pos = res.index(rv) + 1 if rv else None
    print(f"{etiqueta}: {len(res)} conjuntos {time.time()-t0:.0f}s · sin quitar nada {base[0]:.3f} · mejor {res[0][0]:.3f} {res[0][3]}"
          + (f" · verdad {rv[0]:.3f} puesto {pos}" if rv else ""), flush=True)
    return {"etiqueta": etiqueta, "base": base, "top": res[:5], "verdad": rv, "puesto": pos, "n": len(res)}


def capponi(letras, nlen=45, n=24, nnul=3, frac=0.2, ruido=0.02, seed=1):
    """Latín -> regla florentina sobre n signos (orden secreto irrelevante para la huella) + nnul signos nulos (no mueven el estado) + ruido."""
    rng = np.random.default_rng(seed); L = []
    for i in range(0, len(letras), nlen):
        c, o = -1, []
        for p in letras[i:i + nlen]:
            while rng.random() < frac:
                o.append(f"N{rng.integers(nnul)}")
            c = (c + 1 + p) % n; o.append(f"s{c}")
        L.append([f"s{rng.integers(n)}" if rng.random() < ruido else x for x in o])
    return L, [f"N{j}" for j in range(nnul)]


def lineas(sec, esq):
    L = []
    for ln in pareja.voynich_lines(sec):
        cur = []
        for w in ln:
            if w is None:
                L.append(cur); cur = []
            else:
                cur += list(tokenize(w, esq))
        L.append(cur)
    return [x for x in L if x]


def main():
    out = []
    txt = (ROOT / "data/lang/la/corpus.txt").read_text()
    txt = txt[int(len(txt) * 0.9):]
    ix = {c: i for i, c in enumerate(ALPHABET)}; s = [ix[c] for c in txt if c in ix][:110_000]
    for seed in (1, 2, 3):
        L, Z = capponi(s, seed=seed)
        out.append(criba(L, f"control + latín Capponi, 3 nulos al 20 %, 2 % ruido, semilla {seed}", Z))
    plano = [s[i:i + 45] for i in range(0, len(s), 45)]
    out.append(criba(plano, "control − latín sin cifrar"))
    for sm in ("", "1"):
        if sm:
            os.environ["VMS_SIN_MAYUS"] = "1"
        else:
            os.environ.pop("VMS_SIN_MAYUS", None)
        for sec in ("B", "A"):
            for esq in ("glyph", "verbose"):
                out.append(criba(lineas(sec, esq), f"Voynich {sec} {esq} {'sin' if sm else 'con'} letra alta"))
    os.environ.pop("VMS_SIN_MAYUS", None)
    o = ["# E122 · Regla florentina CON nulos: ¿quitando 0-4 tipos de glifo, las filas P(signo | anterior) se igualan?", "",
         f"Conjuntos Z de 0-{KMAX} tipos entre los {POOL} más frecuentes. Dispersión = desviación de la entropía por fila (E74); uniformidad = H1/log2 K",
         "(la regla da signos casi equiprobables, ~1). Control positivo: el Z verdadero debe salir primero con dispersión ~0.", "",
         "| texto | conjuntos | sin quitar | mejor Z | dispersión | uniformidad | Z verdadero (puesto) |", "|---|---|---|---|---|---|---|"]
    for r in out:
        b, t = r["base"], r["top"][0]
        v = f"{r['verdad'][0]:.3f} ({r['puesto']})" if r["verdad"] else "—"
        o.append(f"| {r['etiqueta']} | {r['n']} | {b[0]:.3f} | {' '.join(map(str, t[3])) or '∅'} | {t[0]:.3f} | {t[1]:.2f} | {v} |")
    o += ["", "## Los 5 mejores de cada texto del Voynich", ""]
    for r in out:
        if r["etiqueta"].startswith("Voynich"):
            o.append(f"- {r['etiqueta']}: " + "; ".join(f"{' '.join(map(str, t[3])) or '∅'} {t[0]:.3f} (unif. {t[1]:.2f})" for t in r["top"]))
    (ROOT / "results/florentino_nulos.md").write_text("\n".join(o) + "\n")
    print("\n".join(o))


if __name__ == "__main__":
    main()
