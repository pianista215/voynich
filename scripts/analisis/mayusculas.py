"""E71b · ¿Relación entre párrafos que empiezan con la misma "mayúscula" (p/t/k/f)? (usuario 2026-12-12)
1) dónde aparece cada mayúscula (sección, ilustración, 1.er párrafo de la página);
2) parecido de vocabulario (coseno de palabras) entre párrafos con la MISMA mayúscula frente a DISTINTA, dentro de la misma
   página y entre páginas de la misma sección; nulo = barajar las mayúsculas dentro de cada página;
3) secuencia: ¿la mayúscula del párrafo siguiente depende de la anterior?; 4) largo del párrafo; 5) palabra tras la mayúscula.
Uso: .venv/bin/python scripts/analisis/mayusculas.py
"""
import re, sys
from collections import Counter, defaultdict
import numpy as np
sys.path.insert(0, ".")
from voynich import ivtff
from voynich.tokenize import tokenize
from voynich.search import pages

P = pages(); par = []   # dict: fol, sec, ill, cap, words, idx en página
for raw in open('data/raw/voynich/ZL3b-n.txt', encoding='utf-8', errors='replace'):
    m = re.match(r'<(f\w+)\.(\d+),(.)(\w+)>\s+(.*)', raw)
    if not m or not m.group(4).startswith('P'): continue
    fol, txt = m.group(1), m.group(5)
    w = [x for x in re.split(r'[.,]', ivtff.clean_line(txt)) if x]
    if not w: continue
    pg = P.get(fol)
    if '<%>' in txt or not par or par[-1]['fol'] != fol:
        c = tokenize(w[0], 'glyph')[0] if re.fullmatch('[a-z]+', w[0]) else '?'
        par.append(dict(fol=fol, sec=pg.currier if pg else '?', ill=pg.illustration if pg else '?',
                        cap=c if c in 'ptkf' else 'otra', words=[], first=w[0]))
    par[-1]['words'] += [x for x in w if '?' not in x]
cnt = Counter(); pi = defaultdict(int)
for q in par:
    q['i'] = pi[q['fol']]; pi[q['fol']] += 1
print("párrafos", len(par))
print("\n== 1) mayúscula por ilustración (sección temática) y por posición")
by = defaultdict(Counter)
for q in par: by[q['ill']][q['cap']] += 1
for k, c in sorted(by.items(), key=lambda x: -sum(x[1].values())):
    n = sum(c.values()); print(f"  {k:12s} n={n:4d} " + " ".join(f"{x} {c[x]/n:.0%}" for x in ('p', 't', 'k', 'f', 'otra')))
for nm, f in (("1.er párrafo de página", lambda q: q['i'] == 0), ("resto", lambda q: q['i'] > 0)):
    c = Counter(q['cap'] for q in par if f(q)); n = sum(c.values())
    print(f"  {nm:22s} n={n:4d} " + " ".join(f"{x} {c[x]/n:.0%}" for x in ('p', 't', 'k', 'f', 'otra')))

# 2) parecido de vocabulario
V = {w: i for i, w in enumerate({w for q in par for w in q['words']})}
def vec(q):
    v = np.zeros(len(V)); 
    for w in q['words'][1:]: v[V[w]] += 1          # sin la 1.ª palabra (la de la mayúscula)
    return v / (np.linalg.norm(v) or 1)
X = np.array([vec(q) for q in par]); S = X @ X.T
caps = np.array([q['cap'] for q in par]); fols = np.array([q['fol'] for q in par]); secs = np.array([q['sec'] for q in par])
rng = np.random.default_rng(0)
def stat(caps, misma_pag):
    out = {}
    for c in ('p', 't', 'k', 'f'):
        a = []; b = []
        for i in range(len(par)):
            for j in range(i + 1, len(par)):
                if secs[i] != secs[j] or (fols[i] == fols[j]) != misma_pag: continue
                if caps[i] == c and caps[j] == c: a.append(S[i, j])
                elif (caps[i] == c) != (caps[j] == c) and 'otra' not in (caps[i], caps[j]): b.append(S[i, j])
        out[c] = (np.mean(a) if a else np.nan) - (np.mean(b) if b else np.nan)
    return out
def perm():
    c2 = caps.copy()
    for f in set(fols):
        i = np.flatnonzero(fols == f); c2[i] = caps[rng.permutation(i)]
    return c2
print("\n== 2) parecido (coseno) misma mayúscula − distinta; nulo = barajar dentro de la página (50)")
for mp, nm in ((True, "misma página"), (False, "páginas distintas, misma sección")):
    r = stat(caps, mp); nul = [stat(perm(), mp) for _ in range(50)]
    print(f"  {nm}: " + "  ".join(f"{c}: {r[c]:+.4f} (z {(r[c]-np.nanmean([n[c] for n in nul]))/(np.nanstd([n[c] for n in nul]) or 1):+.1f})" for c in r))
print("\n== 3) secuencia en la página: P(misma mayúscula que el párrafo anterior)")
def same(caps):
    s = [caps[i] == caps[i-1] for i in range(1, len(par)) if fols[i] == fols[i-1] and 'otra' not in (caps[i], caps[i-1])]
    return np.mean(s), len(s)
r, n = same(caps); nul = [same(perm())[0] for _ in range(200)]
print(f"  real {r:.3f} (n={n}) azar {np.mean(nul):.3f} ± {np.std(nul):.3f}")
print("\n== 4) largo del párrafo (palabras) por mayúscula")
for sec in "BA":
    print(f"  {sec}: " + "  ".join(f"{c} {np.median([len(q['words']) for q in par if q['cap']==c and q['sec']==sec]):.0f}" for c in ('p','t','k','f','otra')))
print("\n== 5) primera palabra: lo que queda tras la letra alta, ¿es palabra corriente? (frecuencia en el resto del texto)")
resto = Counter(w for q in par for w in q['words'][1:])
for c in ('p', 't', 'k', 'f'):
    fw = [q['first'] for q in par if q['cap'] == c and q['first'].startswith(c)]
    cola = [w[len(c):] for w in fw]
    print(f"  {c}: {len(fw)} primeras palabras; entera existe en el resto {np.mean([resto[w]>0 for w in fw]):.0%}; "
          f"sin la letra alta existe {np.mean([resto[w]>0 for w in cola]):.0%}; ej: {Counter(fw).most_common(4)}")
# referencia: palabras al azar de dentro del texto con una letra alta inicial
mid = [w for q in par for w in q['words'][1:] if w[:1] in 'ptkf' and len(w) > 2]
print(f"  referencia (palabras con alta inicial dentro del texto): entera {np.mean([resto[w]>1 for w in mid]):.0%}, "
      f"sin la alta {np.mean([resto[w[1:]]>0 for w in mid]):.0%}")
