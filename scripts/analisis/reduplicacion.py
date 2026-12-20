"""E80 (idea del usuario, 2026-12-20): ¿repetir una palabra seguida es plural o intensidad ("flor flor" = flores)?
Predicción: unas palabras se repiten mucho más de lo esperable y otras, igual de frecuentes, nunca. Referencia: palabras barajadas dentro de
su línea y dentro de su párrafo (solo texto en párrafos; nada depende del orden del libro). -> results/reduplicacion.md"""
import sys
from collections import Counter
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT))
from voynich import ocultos as oc  # noqa: E402

rng = np.random.default_rng(0); N = 1000
o = ["# E80 · ¿Repetición = plural o intensidad?", ""]; V = {}
def pares(L):
    return Counter(a for ln in L for a, b in zip(ln, ln[1:]) if a == b and "?" not in a)
for sec in "BA":
    P = [pa for pg in oc.texto(sec) for pa in pg if pa]; L = [ln for pa in P for ln in pa]; C = Counter(w for ln in L for w in ln)
    R = pares(L); S1, S2 = [], []
    for _ in range(N):
        S1.append(pares([[ln[i] for i in rng.permutation(len(ln))] for ln in L]))
        q = []
        for pa in P:
            w = [x for ln in pa for x in ln]; w = [w[i] for i in rng.permutation(len(w))]; k = 0
            for ln in pa: q.append(w[k:k + len(ln)]); k += len(ln)
        S2.append(pares(q))
    tot = [np.array([sum(s.values()) for s in S]) for S in (S1, S2)]; r = sum(R.values())
    o += [f"## Currier {sec}", "", f"Parejas seguidas en la misma línea: **{r}**. Barajando la línea: {tot[0].mean():.0f} ± {tot[0].std():.0f} (p = {(1+(tot[0]>=r).sum())/(N+1):.3f}). "
          f"Barajando el párrafo: {tot[1].mean():.0f} ± {tot[1].std():.0f} (p = {(1+(tot[1]>=r).sum())/(N+1):.3f}).", "",
          "| palabra | veces | parejas | esperadas (línea) | esperadas (párrafo) | p más (párrafo) | p menos (párrafo) |", "|---|---|---|---|---|---|---|"]
    T = []
    for w, c in C.most_common(60):
        if "?" in w: continue
        a = np.array([s[w] for s in S1]); b = np.array([s[w] for s in S2]); T.append((w, c, R[w], a.mean(), b.mean(), (1 + (b >= R[w]).sum()) / (N + 1), (1 + (b <= R[w]).sum()) / (N + 1)))
    # ¿más desigual entre palabras que el azar? (estadístico: suma de (obs-esp)^2/esp sobre las 60)
    E = {t[0]: max(t[4], .05) for t in T}; chi = lambda s: sum((s[w] - e) ** 2 / e for w, e in E.items())  # noqa: E731
    cr = chi(R); cs = np.array([chi(s) for s in S2]); V[sec] = {t[0]: (t[2], t[4]) for t in T}
    o += [f"| {w} | {c} | {x} | {a:.1f} | {b:.1f} | {p:.3f} | {m:.3f} |" for w, c, x, a, b, p, m in sorted(T, key=lambda t: t[5])[:14] + sorted(T, key=lambda t: t[6])[:8]]
    o += ["", f"Desigualdad entre las 60 palabras más frecuentes: {cr:.0f} frente a {cs.mean():.0f} ± {cs.std():.0f} al azar (p = {(1+(cs>=cr).sum())/(N+1):.3f}).", ""]
(ROOT / "results/reduplicacion.md").write_text("\n".join(o) + "\n"); print("\n".join(o))
# lenguas: mismas medidas, líneas de 9 palabras, párrafos de 5 líneas
for l in ("la", "it", "la_rit", "oc", "gmh"):
    w = (ROOT / "data/lang" / l / "corpus.txt").read_text().split()[:30000]; L = [w[i:i + 9] for i in range(0, len(w), 9)]; R = pares(L)
    s = np.mean([sum(pares([[ln[i] for i in rng.permutation(len(ln))] for ln in L]).values()) for _ in range(50)]); print(l, "parejas", sum(R.values()), "barajando línea", round(float(s)), R.most_common(6))
