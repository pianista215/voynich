"""E71c · ¿Los párrafos que empiezan con la misma "mayúscula" comparten ESTILO o son CONTINUOS? (usuario 2026-12-12)
Rasgos por párrafo (sin la 1.ª palabra): reparto de glifos, largo de palabra, palabras por línea, n.º de líneas, finales
(-y, -n, -l, -r), principios (qo, ch, sh, o, d), letras altas, series de e, riqueza (tipos en las 30 primeras palabras).
1) cada rasgo: diferencia entre mayúsculas (F de ANOVA) frente a barajar dentro de la PÁGINA y dentro de la SECCIÓN;
2) todos juntos: ¿se adivina la mayúscula por el estilo? (centroide más cercano, dejando uno fuera) frente a los mismos nulos;
3) continuidad, en el orden actual del libro: (a) parecido entre un párrafo y el SIGUIENTE con la misma mayúscula frente al
   siguiente con otra; (b) empalme: última palabra de un párrafo -> 1.ª palabra (sin la letra alta) del siguiente con la misma
   mayúscula: ¿esa pareja de palabras aparece seguida en el texto más que con párrafos al azar?
Uso: .venv/bin/python scripts/analisis/estilo_mayusculas.py > results/estilo_mayusculas.md
"""
import re, sys
from collections import Counter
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
        c = tokenize(w[0], 'glyph')[0] if re.fullmatch('[a-z]+', w[0]) else '?'
        par.append(dict(fol=fol, sec=pg.currier if pg else '?', ill=pg.illustration if pg else '?',
                        cap=c if c in 'ptkf' else 'otra', lines=[], first=w[0]))
    par[-1]['lines'].append([x for x in w if '?' not in x])
par = [q for q in par if sum(len(l) for l in q['lines']) >= 12]
for q in par:
    q['words'] = [x for l in q['lines'] for x in l]
GL = [g for g, _ in Counter(g for q in par for w in q['words'][1:] for g in tokenize(w, 'glyph')).most_common(20)]
def rasgos(q):
    ws = q['words'][1:]; gs = [g for w in ws for g in tokenize(w, 'glyph')]; cg = Counter(gs); n = len(gs)
    f = {f"glifo {g}": cg[g] / n for g in GL}
    L = [len(tokenize(w, 'glyph')) for w in ws]
    f.update({"largo palabra": np.mean(L), "desv. largo": np.std(L), "palabras/línea": len(q['words']) / len(q['lines']),
              "n.º líneas": len(q['lines']), "riqueza (30)": len(set(ws[:30])) / min(30, len(ws))})
    for e in ('y', 'n', 'l', 'r'): f[f"final -{e}"] = np.mean([w.endswith(e) for w in ws])
    for b in ('qo', 'ch', 'sh', 'o', 'd'): f[f"inicio {b}-"] = np.mean([w.startswith(b) for w in ws])
    f["letras altas"] = sum(cg[g] for g in ('k', 't', 'p', 'f', 'cth', 'ckh', 'cph', 'cfh')) / n
    f["series ee"] = sum(w.count('ee') for w in ws) / len(ws)
    return f
F = [rasgos(q) for q in par]; names = list(F[0]); X = np.array([[f[k] for k in names] for f in F])
caps = np.array([q['cap'] for q in par]); fols = np.array([q['fol'] for q in par]); secs = np.array([q['sec'] for q in par])
ills = np.array([q['ill'] for q in par])
rng = np.random.default_rng(0)
def perm(grupo):
    c2 = caps.copy()
    for g in set(grupo):
        i = np.flatnonzero(grupo == g); c2[i] = caps[rng.permutation(i)]
    return c2
def anova(x, caps):
    m = caps != 'otra'; x, c = x[m], caps[m]; g = [x[c == k] for k in ('p', 't', 'k', 'f') if (c == k).sum() > 2]
    mu = x.mean(); b = sum(len(a) * (a.mean() - mu) ** 2 for a in g) / (len(g) - 1)
    w = sum(((a - a.mean()) ** 2).sum() for a in g) / (len(x) - len(g)); return b / w
print(f"# E71c · Estilo y continuidad de los párrafos según su mayúscula\n\n{len(par)} párrafos (≥ 12 palabras); "
      + ", ".join(f"{k} {v}" for k, v in Counter(caps).most_common()) + "\n")
NP = 200
print("## 1) Rasgo a rasgo: F de ANOVA entre p/t/k/f; z frente a barajar dentro de la página / sección / ilustración\n")
print("| rasgo | F | z página | z sección | z ilustración | p | t | k | f |\n|---|---|---|---|---|---|---|---|---|")
nul = {g: [perm(v) for _ in range(NP)] for g, v in (("pág", fols), ("sec", secs), ("ill", ills))}
filas = []
for j, nm in enumerate(names):
    x = X[:, j]; r = anova(x, caps)
    z = {g: (r - np.mean(a := [anova(x, c) for c in nul[g]])) / (np.std(a) or 1) for g in nul}
    filas.append((z['pág'], nm, r, z, [x[caps == k].mean() for k in 'ptkf']))
for zp, nm, r, z, mu in sorted(filas, key=lambda t: -t[0]):
    print(f"| {nm} | {r:.2f} | {z['pág']:+.1f} | {z['sec']:+.1f} | {z['ill']:+.1f} | " + " | ".join(f"{v:.3f}" for v in mu) + " |")

print("\n## 2) ¿Se adivina la mayúscula por el estilo? (centroide más cercano, dejando uno fuera, rasgos tipificados)\n")
Z = (X - X.mean(0)) / (X.std(0) + 1e-9)
def acierto(caps):
    m = caps != 'otra'; Zm, c = Z[m], caps[m]; ok = 0
    for i in range(len(c)):
        best, bk = 1e9, None
        for k in ('p', 't', 'k', 'f'):
            s = (c == k); s[i] = False
            if s.sum() < 3: continue
            d = ((Zm[i] - Zm[s].mean(0)) ** 2).sum()
            if d < best: best, bk = d, k
        ok += bk == c[i]
    return ok / len(c)
r = acierto(caps)
for g, v in (("página", fols), ("sección", secs), ("ilustración", ills)):
    a = [acierto(perm(v)) for _ in range(40)]
    print(f"- real {r:.3f}; barajando dentro de la {g}: {np.mean(a):.3f} ± {np.std(a):.3f} (z {(r-np.mean(a))/np.std(a):+.1f})")
pt = Counter(caps[caps != 'otra']).most_common(1)[0]
print(f"- (siempre la más frecuente, '{pt[0]}': {pt[1]/(caps!='otra').sum():.3f})")

print("\n## 3) Continuidad en el orden actual del libro\n")
G = np.array([[f[k] for k in names if k.startswith('glifo')] for f in F])
def dist(i, j): return float(np.abs(G[i] - G[j]).sum())
same, diff = [], []
for i in range(len(par)):
    if caps[i] == 'otra': continue
    nxt_same = next((j for j in range(i + 1, len(par)) if caps[j] == caps[i]), None)
    nxt_diff = next((j for j in range(i + 1, len(par)) if caps[j] not in (caps[i], 'otra')), None)
    if nxt_same is not None and nxt_diff is not None and secs[nxt_same] == secs[i] == secs[nxt_diff]:
        same.append((dist(i, nxt_same), nxt_same - i)); diff.append((dist(i, nxt_diff), nxt_diff - i))
print(f"(a) distancia de glifos al SIGUIENTE párrafo con la misma mayúscula {np.mean([d for d,_ in same]):.4f} "
      f"(a {np.mean([g for _,g in same]):.1f} párrafos) frente al siguiente con otra {np.mean([d for d,_ in diff]):.4f} "
      f"(a {np.mean([g for _,g in diff]):.1f}); n={len(same)}")
# corregir por la distancia en el libro: comparar a igual separación
by_gap = {}
for i in range(len(par)):
    for g in range(1, 6):
        j = i + g
        if j < len(par) and secs[i] == secs[j] and 'otra' not in (caps[i], caps[j]):
            by_gap.setdefault(g, {True: [], False: []})[caps[i] == caps[j]].append(dist(i, j))
print("    a igual separación (g párrafos): " + "  ".join(
    f"g={g}: misma {np.mean(v[True]):.4f} / distinta {np.mean(v[False]):.4f}" for g, v in sorted(by_gap.items())))
big = Counter(); 
for q in par:
    for a, b in zip(q['words'], q['words'][1:]): big[(a, b)] += 1
uni = Counter(w for q in par for w in q['words'])
def empalme(pares):
    return np.mean([big[(par[i]['words'][-1], par[j]['words'][0][1:] if caps[j] != 'otra' else par[j]['words'][0])] > 0 for i, j in pares])
pares = []
for i in range(len(par)):
    j = next((j for j in range(i + 1, len(par)) if caps[j] == caps[i] and caps[i] != 'otra'), None)
    if j is not None: pares.append((i, j))
r = empalme(pares)
idx = [i for i in range(len(par)) if caps[i] != 'otra']
a = [empalme([(i, idx[rng.integers(len(idx))]) for i, _ in pares]) for _ in range(200)]
print(f"(b) empalme (última palabra -> 1.ª palabra sin la letra alta del siguiente con la misma mayúscula) aparece seguida en "
      f"el texto: {r:.3f} frente a párrafos al azar {np.mean(a):.3f} ± {np.std(a):.3f} (n={len(pares)})")
def ventaja(caps):
    d = []
    for g in range(1, 6):
        v = {True: [], False: []}
        for i in range(len(par) - g):
            j = i + g
            if secs[i] == secs[j] and 'otra' not in (caps[i], caps[j]):
                v[caps[i] == caps[j]].append(dist(i, j))
        d.append(np.mean(v[False]) - np.mean(v[True]))
    return np.mean(d)
r = ventaja(caps)
for g, v in (("página", fols), ("sección", secs)):
    a = [ventaja(perm(v)) for _ in range(100)]
    print(f"    ventaja media (distinta − misma, g=1..5) {r:+.4f}; barajando dentro de la {g}: {np.mean(a):+.4f} ± {np.std(a):.4f} "
          f"(z {(r-np.mean(a))/np.std(a):+.1f})")
