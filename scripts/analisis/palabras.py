"""E69 · ¿Código de palabras? Cualquier cifrado que sustituya cada palabra por SIEMPRE la misma palabra cifrada (código,
nomenclátor puro, o un cifrado dentro de la palabra sin homófonos) conserva intactas las estadísticas a nivel de palabra:
riqueza de vocabulario, hápax, cobertura de las palabras más frecuentes, repetición inmediata y cercana, e información
mutua entre palabras consecutivas. Se comparan Voynich A y B (solo párrafos) con trozos del mismo tamaño de cada lengua.
-> results/palabras.md
"""
import sys
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from voynich import derivadas  # noqa: E402
from voynich.search import pages  # noqa: E402

N = 10_000


def voynich(sec):
    out = []
    for pg in pages().values():
        if pg.illustration == "combo" or pg.currier != sec:
            continue
        for tipo, ln in pg.items:
            if tipo == "P":
                out += [w for w in ln.replace(",", ".").split(".") if w and "?" not in w]
    return out


_PERM = {}


def mi(ws, rng, nperm=3):
    """Información mutua entre palabras consecutivas (bits), menos la media de las mismas palabras barajadas (sesgo).
    Las barajadas son FIJAS para cada largo de texto (mismas posiciones en todas las llamadas): al comparar fusiones del
    mismo texto el ruido del barajado se cancela (con una barajada nueva en cada llamada había ±0,005 bits de ruido y la
    fusión voraz lo premiaba: 'cth = m' "mejoraba" sin cambiar ni una palabra)."""
    def raw(x):
        n = len(x) - 1; b = Counter(zip(x[:-1], x[1:])); a = Counter(x[:-1]); c = Counter(x[1:])
        return sum(k / n * np.log2(k * n / (a[u] * c[v])) for (u, v), k in b.items())
    if len(ws) not in _PERM:
        g = np.random.default_rng(len(ws)); _PERM[len(ws)] = [g.permutation(len(ws)) for _ in range(nperm)]
    return raw(ws) - np.mean([raw([ws[i] for i in P]) for P in _PERM[len(ws)]])


def medidas(ws, rng):
    c = Counter(ws); n = len(ws)
    near = np.mean([ws[i] in ws[max(0, i - 5):i - 1] for i in range(2, n)])
    return {"tipos": len(c), "hapax": sum(v == 1 for v in c.values()) / len(c),
            "top10": sum(v for _, v in c.most_common(10)) / n, "top100": sum(v for _, v in c.most_common(100)) / n,
            "rep1": np.mean([a == b for a, b in zip(ws[:-1], ws[1:])]), "rep2-5": near, "mi": mi(ws, rng)}


def main():
    rng = np.random.default_rng(69); filas = []
    for sec in ("A", "B"):
        ws = voynich(sec); trozos = [ws[i:i + N] for i in range(0, len(ws) - N + 1, N)]
        M = [medidas(t, rng) for t in trozos]
        filas.append((f"**Voynich {sec}**", len(trozos), {k: (np.mean([m[k] for m in M]), np.std([m[k] for m in M])) for k in M[0]}))
    for lang in derivadas.BASE + ["la_abr", "fr_abr"]:
        ws = (ROOT / "data/lang" / lang / "corpus.txt").read_text().split()
        st = [int(x) for x in np.linspace(0, len(ws) - N, min(5, len(ws) // N))]
        M = [medidas(ws[s:s + N], rng) for s in st]
        filas.append((lang, len(M), {k: (np.mean([m[k] for m in M]), np.std([m[k] for m in M])) for k in M[0]}))
        print(lang, flush=True)
    K = list(filas[0][2])
    rep = ["# E69 · Estadística a nivel de palabra: Voynich frente a las lenguas\n",
           f"Trozos de {N} palabras (Voynich: solo líneas de párrafo; `,` cuenta como espacio). Media (± desv. entre trozos).",
           "tipos = palabras distintas; hapax = fracción de tipos que salen una vez; top10/top100 = fracción del texto cubierta por las",
           "10/100 más frecuentes; rep1 = palabra igual a la anterior; rep2-5 = palabra que ya salió 2-5 posiciones antes;",
           "mi = información mutua entre palabras consecutivas (bits) menos la del texto barajado.\n",
           "| texto | trozos | " + " | ".join(K) + " |", "|---|---|" + "---|" * len(K)]
    for nom, n, d in filas:
        rep.append(f"| {nom} | {n} | " + " | ".join(f"{d[k][0]:.0f}" if k == "tipos" else f"{d[k][0]:.3f}" for k in K) + " |")
    (ROOT / "results/palabras.md").write_text("\n".join(rep) + "\n")
    print("\n".join(rep))


if __name__ == "__main__":
    main()
