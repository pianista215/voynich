"""E71d · ¿Qué SEÑALA la mayúscula de párrafo? (usuario 2026-12-12). Sin suponer el orden del libro (solo dentro de la página).
A) glifo SIGUIENTE a la mayúscula; B) la palabra que la lleva, sin ella; C) primeras palabras repetidas: ¿misma página o
repartidas?; D) letra ANTERIOR (fin del párrafo previo en la MISMA página) y fin del propio párrafo; E) ¿la palabra marcada se
repite en el párrafo (título/tema)?; F) posición del párrafo en la página y secuencia dentro de la página; G) ¿la letra de la
mayúscula reaparece en la 1.ª línea?; H) continuidad SIN orden: empalmes entre todas las parejas de párrafos.
Dependencias medidas con información mutua (MI) frente a barajar las mayúsculas dentro de la PÁGINA y de la SECCIÓN.
Uso: .venv/bin/python scripts/analisis/senal_mayuscula.py > results/senal_mayuscula.md
"""
import re, sys
from collections import Counter, defaultdict
import numpy as np
sys.path.insert(0, ".")
from voynich import ivtff
from voynich.tokenize import tokenize
from voynich.search import pages

P = pages(); par = []
for raw in open('data/raw/voynich/ZL3b-n.txt', encoding='utf-8', errors='replace'):
    m = re.match(r'<(f\w+)\.(\d+),(.)(\w+)>\s+(.*)', raw)
    if not m or not m.group(4).startswith('P'): continue
    fol, txt = m.group(1), m.group(5)
    w = [x for x in re.split(r'[.,]', ivtff.clean_line(txt)) if x]
    if not w: continue
    pg = P.get(fol)
    if '<%>' in txt or not par or par[-1]['fol'] != fol:
        par.append(dict(fol=fol, sec=pg.currier if pg else '?', ill=pg.illustration if pg else '?', lines=[]))
    par[-1]['lines'].append(w)
G = lambda w: tokenize(w, 'glyph') if re.fullmatch('[a-z]+', w) else None  # noqa: E731
idx = defaultdict(int)
for q in par:
    q['i'] = idx[q['fol']]; idx[q['fol']] += 1
    q['words'] = [w for l in q['lines'] for w in l]
    g = G(q['words'][0]); q['ok'] = g is not None
    q['cap'] = g[0] if g and g[0] in ('p', 't', 'k', 'f') else 'otra'
    q['sig'] = (g[1] if len(g) > 1 else '#') if g else '?'
    q['resto'] = ''.join(g[1:]) if g and q['cap'] != 'otra' else (q['words'][0] if g else '?')
    gl = G(q['words'][-1]); q['ult'] = gl[-1] if gl else '?'; q['ultw'] = q['words'][-1]
par = [q for q in par if q['ok'] and len(q['words']) >= 5]
for q in par:
    prev = [r for r in par if r['fol'] == q['fol'] and r['i'] == q['i'] - 1]
    q['ant'] = prev[0]['ult'] if prev else None
caps = np.array([q['cap'] for q in par]); fols = np.array([q['fol'] for q in par]); secs = np.array([q['sec'] for q in par])
rng = np.random.default_rng(0)
CAP4 = ('p', 't', 'k', 'f')
def perm(grupo):
    c2 = caps.copy()
    for g in set(grupo):
        i = np.flatnonzero(grupo == g); c2[i] = caps[rng.permutation(i)]
    return c2
def mi(a, b, top=8):
    keep = {x for x, _ in Counter(b).most_common(top)}
    b = [x if x in keep else 'otro' for x in b]
    ca, cb, cab = Counter(a), Counter(b), Counter(zip(a, b)); n = len(a)
    return sum(c / n * np.log2(c * n / (ca[x] * cb[y])) for (x, y), c in cab.items())
def prueba(nombre, valor, sel=None, top=8):
    sel = np.ones(len(par), bool) if sel is None else sel
    sel &= caps != 'otra'
    v = [valor(q) for q in par]
    def st(c): return mi([c[i] for i in np.flatnonzero(sel)], [v[i] for i in np.flatnonzero(sel)], top)
    r = st(caps); out = []
    for g, gr in (("página", fols), ("sección", secs)):
        a = [st(perm(gr)) for _ in range(300)]
        out.append(f"{g} {np.mean(a):.4f} (z {(r-np.mean(a))/(np.std(a) or 1):+.1f})")
    print(f"- **{nombre}** (n={sel.sum()}): MI {r:.4f} bits; nulo " + "; ".join(out))
def tabla(valor, sel=None, top=7):
    sel = np.ones(len(par), bool) if sel is None else sel
    vs = Counter(valor(q) for q, s in zip(par, sel) if s and q['cap'] != 'otra').most_common(top); cols = [x for x, _ in vs]
    print("\n| mayúscula | n | " + " | ".join(map(str, cols)) + " |\n|---|---|" + "---|" * len(cols))
    for c in CAP4:
        qs = [q for q, s in zip(par, sel) if s and q['cap'] == c]
        cc = Counter(valor(q) for q in qs)
        print(f"| {c} | {len(qs)} | " + " | ".join(f"{cc[x]/max(1,len(qs)):.0%}" for x in cols) + " |")
    print()

body = [w for q in par for w in q['words'][1:]]; bc = Counter(body)
print(f"# E71d · ¿Qué señala la mayúscula de párrafo?\n\n{len(par)} párrafos: " + ", ".join(f"{k} {v}" for k, v in Counter(caps).most_common()) + "\n")
print("## A) Glifo que sigue a la mayúscula")
tabla(lambda q: q['sig'])
ini = Counter(G(w)[0] for w in body if G(w)); n = sum(ini.values())
print("Referencia, 1.er glifo de las palabras corrientes: " + ", ".join(f"{g} {c/n:.0%}" for g, c in ini.most_common(8)))
for c in CAP4:
    dentro = Counter(G(w)[1] for w in body if G(w) and len(G(w)) > 1 and G(w)[0] == c); m = sum(dentro.values())
    print(f"Referencia, tras {c} a principio de palabra corriente (n={m}): " + ", ".join(f"{g} {x/m:.0%}" for g, x in dentro.most_common(6)))
prueba("mayúscula ~ glifo siguiente", lambda q: q['sig'])

print("\n## B) La palabra que lleva la mayúscula, sin ella")
for c in CAP4:
    rs = [q['resto'] for q in par if q['cap'] == c]
    ex = np.mean([bc[r] > 0 for r in rs]); fr = np.median([bc[r] for r in rs])
    print(f"- {c}: {len(rs)}; el resto existe como palabra {ex:.0%} (mediana de apariciones {fr:.0f}); más comunes: {Counter(rs).most_common(6)}")
prueba("mayúscula ~ resto de la palabra (8 más comunes)", lambda q: q['resto'])
prueba("mayúscula ~ último glifo del resto", lambda q: G(q['resto'])[-1] if q['resto'] and G(q['resto']) else '#')
prueba("mayúscula ~ largo del resto", lambda q: min(len(G(q['resto']) or []), 6))

print("\n## C) Primeras palabras repetidas: ¿en la misma página, en la misma sección o repartidas?")
fw = defaultdict(list)
for q in par:
    if q['cap'] != 'otra': fw[q['words'][0]].append(q)
rep = {w: qs for w, qs in fw.items() if len(qs) >= 2}
pairs = [(a, b) for qs in rep.values() for i, a in enumerate(qs) for b in qs[i+1:]]
mp = np.mean([a['fol'] == b['fol'] for a, b in pairs]); ms = np.mean([a['sec'] == b['sec'] and a['ill'] == b['ill'] for a, b in pairs])
allp = [(a, b) for i, a in enumerate(par) for b in par[i+1:] if 'otra' not in (a['cap'], b['cap']) and a['cap'] == b['cap']]
print(f"- {len(rep)} primeras palabras repetidas ({sum(len(v) for v in rep.values())} párrafos): {sorted(((len(v), w) for w, v in rep.items()), reverse=True)[:10]}")
print(f"- parejas con la misma 1.ª palabra: misma página {mp:.0%}, misma sección e ilustración {ms:.0%}; "
      f"referencia (misma mayúscula, cualquier palabra): misma página {np.mean([a['fol']==b['fol'] for a,b in allp]):.1%}, "
      f"misma sección {np.mean([a['sec']==b['sec'] and a['ill']==b['ill'] for a,b in allp]):.0%}")

print("\n## D) Letra anterior: último glifo del párrafo PREVIO en la misma página, y final del propio párrafo")
sel = np.array([q['ant'] is not None for q in par])
tabla(lambda q: q['ant'], sel)
prueba("mayúscula ~ último glifo del párrafo anterior (misma página)", lambda q: q['ant'], sel.copy())
tabla(lambda q: q['ult'])
prueba("mayúscula ~ último glifo del propio párrafo", lambda q: q['ult'])
prueba("mayúscula ~ última palabra del propio párrafo", lambda q: q['ultw'])

print("\n## E) ¿La palabra marcada se repite dentro de su párrafo (título/tema)?")
r1 = []; r2 = []
for q in par:
    if q['cap'] == 'otra' or len(q['words']) < 10: continue
    resto = q['resto']; cuerpo = q['words'][1:]
    r1.append(resto in cuerpo or q['words'][0] in cuerpo)
    w2 = q['words'][1]; r2.append(w2 in q['words'][2:])     # referencia: la 2.ª palabra
print(f"- la 1.ª palabra (o su resto) reaparece en el párrafo: {np.mean(r1):.0%}; la 2.ª palabra reaparece: {np.mean(r2):.0%} (n={len(r1)})")

print("\n## F) Posición del párrafo en la página y secuencia dentro de la página (orden seguro)")
tabla(lambda q: min(q['i'], 4))
prueba("mayúscula ~ posición en la página (0..4+)", lambda q: min(q['i'], 4))
seq = [(a['cap'], b['cap']) for a in par for b in par if a['fol'] == b['fol'] and b['i'] == a['i'] + 1 and 'otra' not in (a['cap'], b['cap'])]
tr = Counter(seq); print("- transiciones dentro de la página (anterior→siguiente): " + ", ".join(f"{a}{b} {c}" for (a, b), c in tr.most_common(10)))
same = np.mean([a == b for a, b in seq]); nul = []
for _ in range(300):
    c2 = perm(fols); d = {(q['fol'], q['i']): c for q, c in zip(par, c2)}
    s2 = [(d[(a['fol'], a['i'])], d[(b['fol'], b['i'])]) for a in par for b in par if a['fol'] == b['fol'] and b['i'] == a['i'] + 1
          and d[(a['fol'], a['i'])] != 'otra' and d[(b['fol'], b['i'])] != 'otra']
    nul.append(np.mean([a == b for a, b in s2]))
print(f"- misma mayúscula que el párrafo anterior de la página: {same:.3f} frente a {np.mean(nul):.3f} ± {np.std(nul):.3f}")

print("\n## G) ¿La letra de la mayúscula reaparece en la 1.ª línea (sin la 1.ª palabra) más que las otras letras altas?")
print("| mayúscula | n | " + " | ".join(f"{g} por línea" for g in CAP4) + " |\n|---|---|" + "---|" * 4)
for c in CAP4:
    qs = [q for q in par if q['cap'] == c]
    cnt = {g: np.mean([sum(G(w).count(g) for w in q['lines'][0][1:] if G(w)) for q in qs]) for g in CAP4}
    print(f"| {c} | {len(qs)} | " + " | ".join(f"{cnt[g]:.2f}" for g in CAP4) + " |")
def ecos(c2):
    return np.mean([sum(G(w).count(c) for w in q['lines'][0][1:] if G(w)) for q, c in zip(par, c2) if c != 'otra'])
r = ecos(caps); a = [ecos(perm(fols)) for _ in range(300)]
print(f"\n- veces que la letra de la mayúscula reaparece en la 1.ª línea: {r:.3f} frente a {np.mean(a):.3f} ± {np.std(a):.3f} barajando "
      f"dentro de la página (z {(r-np.mean(a))/np.std(a):+.1f})")
a = [ecos(perm(secs)) for _ in range(300)]
print(f"- barajando dentro de la sección: {np.mean(a):.3f} ± {np.std(a):.3f} (z {(r-np.mean(a))/np.std(a):+.1f})")

print("\n## H) Continuidad SIN suponer orden: empalme última palabra de un párrafo -> 1.ª palabra (sin mayúscula) de otro")
big = Counter((a, b) for q in par for a, b in zip(q['words'], q['words'][1:]))
ok = lambda i, j: big[(par[i]['ultw'], par[j]['resto'])] > 0  # noqa: E731
m = [(i, j) for i in range(len(par)) for j in range(len(par)) if i != j and 'otra' not in (caps[i], caps[j])]
s = [ok(i, j) for i, j in m if caps[i] == caps[j]]; d = [ok(i, j) for i, j in m if caps[i] != caps[j]]
print(f"- todas las parejas: misma mayúscula {np.mean(s):.4f} (n={len(s)}) frente a distinta {np.mean(d):.4f} (n={len(d)})")

print("\n## I) ¿Regla de escritura? Parte de sh entre ch/sh tras cada letra alta: al principio de párrafo y dentro del texto")
todas = [G(w) for q in par for w in q['words'][1:] if G(w)]
for c in CAP4:
    ini = Counter(q['sig'] for q in par if q['cap'] == c)
    pal = Counter(g[1] for g in todas if len(g) > 1 and g[0] == c)
    med = Counter(g[i+1] for g in todas for i in range(1, len(g)-1) if g[i] == c)
    f = lambda C: f"{C['sh']/max(1,C['ch']+C['sh']):.0%} (e {C['e']/max(1,sum(C.values())):.0%})"  # noqa: E731
    print(f"- {c}: principio de párrafo {f(ini)}; principio de palabra {f(pal)}; dentro de palabra {f(med)}")
g0 = Counter(g[0] for g in todas)
print(f"- referencia: sh entre ch/sh a principio de palabra corriente {g0['sh']/(g0['ch']+g0['sh']):.0%}")
