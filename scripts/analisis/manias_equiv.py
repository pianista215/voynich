"""E73b · ¿A qué equivale cada glifo "de adorno"? Se prueban sustituciones por grupos de 0-2 glifos y se mide, en TODAS las
páginas, el exceso de JS quitado (± por remuestreo de páginas) y la fracción de palabras tocadas que pasan a ser conocidas, frente a lo
que da la misma operación con un glifo cualquiera (mediana de los grupos).  Uso: ... > results/manias_equiv.md"""
import sys; sys.path.insert(0, "."); sys.path.insert(0, "scripts/analisis")
from collections import Counter
import numpy as np
import manias as M
rng = np.random.default_rng(1)
CASOS = [("primera línea", "p", "todo"), ("primera línea", "f", "todo"), ("primera línea", "cph", "todo"), ("primera línea", "cfh", "todo"),
         ("fin de línea", "m", "fin"), ("fin de línea", "g", "fin"), ("fin de párrafo", "m", "fin"),
         ("inicio de línea", "y", "ini"), ("inicio de línea", "s", "ini"), ("inicio de línea", "d", "ini"),
         ("inicial de párrafo", "p", "ini"), ("inicial de párrafo", "t", "ini"), ("inicial de párrafo", "k", "ini"), ("inicial de párrafo", "f", "ini")]
def sust(w, g, h, d):
    if d == "ini": return (h + w[1:]) or w if w[0] == g else w
    if d == "fin": return (w[:-1] + h) or w if w[-1] == g else w
    return tuple(y for c in w for y in (h if c == g else (c,))) or w
print("# E73b · Equivalencia de los glifos que dependen del sitio\n\nMejores 5 de ~350 grupos de 0-2 glifos. \"Conocidas\" = de las palabras TOCADAS, cuántas existen (≥ 2 veces) en medio de línea.\n")
for sec in "BA":
    S = M.sitios(M.lee_voynich(sec)); ref = S["ref"]; R = M.cuenta(Counter(w for _, w in ref))
    voc = {w for w, n in Counter(w for _, w in ref).items() if n >= 2}
    gl = [g for g, n in Counter(c for _, w in ref for c in w).items() if n >= 100]
    grupos = [()] + [(a,) for a in gl] + [(a, b) for a in gl for b in gl]
    print(f"\n## Voynich {sec}\n\n| sitio | glifo | palabras con él | mejores equivalencias: exceso quitado / conocidas (antes) | mediana de los grupos |\n|---|---|---|---|---|")
    for s, g, d in CASOS:
        T = Counter(w for _, w in S[s]); toc = Counter({w: n for w, n in T.items() if (w[0] == g if d == "ini" else w[-1] == g if d == "fin" else g in w)})
        n = sum(toc.values())
        if n < 25: continue
        resto = T - toc; base = M.cuenta(resto); j0 = M.js(M.cuenta(T), R); mu, _ = M.suelo(S[s], ref, 8)
        out = []
        for h in grupos:
            if h == (g,): continue
            q = Counter()
            for w, c in toc.items(): q[sust(w, g, h, d)] += c
            out.append(((j0 - M.js(base + M.cuenta(q), R)) / (j0 - mu), M.conocidas(q, voc), "".join(h) or "∅"))
        out.sort(reverse=True)
        print(f"| {s} | {g} | {n} | " + "; ".join(f"**{h}** {a:.0%}/{k:.0%}" for a, k, h in out[:5]) + f" ({M.conocidas(toc, voc):.0%}) | {np.median([x[0] for x in out]):.0%}/{np.median([x[1] for x in out]):.0%} |"); sys.stdout.flush()
