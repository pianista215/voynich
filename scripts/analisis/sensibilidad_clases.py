"""E71e · Paso 1 del plan E71: ¿cuánto puede cambiar la clave entre clases sin que lo veamos?
1) Reparto de glifos por clase (JS medio entre clases) frente a barajar las etiquetas DENTRO de cada página (nulo seguro:
   no depende del orden de las páginas, decisión 14).
2) Curva de sensibilidad SOBRE EL PROPIO VOYNICH: a las líneas de una clase se les aplica una clave distinta (m intercambios
   de glifos) y se mide el z con el mismo nulo. Así se sabe cuántas letras pueden cambiar sin que la prueba lo note.
Uso: .venv/bin/python scripts/analisis/sensibilidad_clases.py > results/sensibilidad_clases.md
"""
import sys; sys.path.insert(0, ".")
import re, numpy as np
from collections import Counter
from voynich import ivtff
from voynich.tokenize import tokenize
from voynich.search import pages

P = pages(); rows = []
cap = None; k = 0; lp = {}; npar = 0
for raw in open('data/raw/voynich/ZL3b-n.txt', encoding='utf-8', errors='replace'):
    m = re.match(r'<(f\w+)\.(\d+),(.)(\w+)>\s+(.*)', raw)
    if not m: continue
    fol, ln, code, typ, txt = m.groups()
    if not typ.startswith('P'): continue
    w = [x for x in re.split(r'[.,]', ivtff.clean_line(txt)) if x]
    if not w: continue
    pg = P.get(fol); sec = pg.currier if pg else '?'
    if '<%>' in txt:
        k = 0; npar += 1; cap = tokenize(w[0], 'glyph')[0] if re.fullmatch('[a-z]+', w[0]) else '?'
    else: k += 1
    lp[fol] = lp.get(fol, -1) + 1
    g = [x for ww in w[1:] if re.fullmatch('[a-z]+', ww) for x in tokenize(ww, 'glyph')]
    i0 = tokenize(w[0], 'glyph')[0] if re.fullmatch('[a-z]+', w[0]) else '?'
    rows.append(dict(sec=sec, fol=fol, lpar=k, lpag=lp[fol], cap=cap, g=g, ini=i0, par=npar))

rng = np.random.default_rng(0)
NP = 200   # permutaciones del nulo


def matriz(rs, V):
    ix = {v: i for i, v in enumerate(V)}
    M = np.zeros((len(rs), len(V)))
    for j, r in enumerate(rs):
        for x in r['g']:
            if x in ix: M[j, ix[x]] += 1
    return M


def js_medio(M, lab, cs):
    D = np.stack([M[lab == c].sum(0) for c in cs]) + .5
    D = D / D.sum(1, keepdims=True)
    t = []
    for i in range(len(cs)):
        for j in range(i + 1, len(cs)):
            a, b = D[i], D[j]; m = (a + b) / 2
            t.append((a * np.log2(a / m)).sum() / 2 + (b * np.log2(b / m)).sum() / 2)
    return float(np.mean(t))


def grupos_pagina(fols, blk):
    out = []
    for f in np.unique(fols):
        i = np.flatnonzero(fols == f)
        out.append([i[blk[i] == b] for b in np.unique(blk[i])])
    return out


def perm_pag(lab, grupos):
    """grupos: por página, lista de bloques (índices de líneas). Se barajan los BLOQUES dentro de la página
    (bloque = línea, o párrafo entero para las clases que son del párrafo, como la mayúscula)."""
    out = lab.copy()
    for bl in grupos:
        if len(bl) < 2: continue
        for dst, src in zip(bl, [bl[j] for j in rng.permutation(len(bl))]):
            out[dst] = lab[src[0]]
    return out


def z_de(M, lab, cs, grupos, np_=NP):
    real = js_medio(M, lab, cs)
    nul = np.array([js_medio(M, perm_pag(lab, grupos), cs) for _ in range(np_)])
    return real, nul.mean(), nul.std(), (real - nul.mean()) / nul.std(), (nul >= real).mean()


# La 1.ª línea de cada párrafo es distinta (efecto conocido de "primera línea": más letras altas), así que la mayoría de
# clases se miden SIN ella para no confundir. La mayúscula es del párrafo: su nulo baraja PÁRRAFOS dentro de la página.
CLASES = {
    "línea en párrafo 0..4,5+": (lambda r: min(r['lpar'], 5), 'linea'),
    "línea en párrafo 1..4,5+ (sin 1.ª)": (lambda r: min(r['lpar'], 5) if r['lpar'] > 0 else None, 'linea'),
    "línea en página 0..9,10+ (sin 1.ª de párrafo)": (lambda r: min(r['lpag'], 10) if r['lpar'] > 0 else None, 'linea'),
    "mayúscula p/t/k/f/otra (nulo: párrafos)": (lambda r: r['cap'] if r['cap'] in ('p', 't', 'k', 'f') else 'otra', 'parrafo'),
    "mayúscula, sin 1.ª línea (nulo: párrafos)":
        (lambda r: (r['cap'] if r['cap'] in ('p', 't', 'k', 'f') else 'otra') if r['lpar'] > 0 else None, 'parrafo'),
    "inicial de la línea (sin 1.ª de párrafo)": (lambda r: r['ini'] if r['lpar'] > 0 else None, 'linea'),
}


def prepara(sec, clase, bloque):
    rs = [r for r in rows if r['sec'] == sec and clase(r) is not None]
    cl = [clase(r) for r in rs]
    cs = [c for c, n in Counter(cl).most_common() if n >= 40]
    rs = [r for r, c in zip(rs, cl) if c in cs]
    lab = np.array([clase(r) for r in rs], dtype=object)
    V = [v for v, n in Counter(x for r in rs for x in r['g']).most_common()]
    fols = np.array([r['fol'] for r in rs])
    blk = np.array([r['par'] if bloque == 'parrafo' else j for j, r in enumerate(rs)])
    return rs, lab, cs, V, grupos_pagina(fols, blk)


print("# E71e · Sensibilidad de la prueba de \"clave por clase\" (nulo: barajar etiquetas dentro de la página)\n")
print(f"{NP} permutaciones dentro de cada página. JS medio entre clases (glifos sin la 1.ª palabra de cada línea).\n")
print("## 1) Voynich real\n")
print("| sección | clase | clases | JS real | JS nulo | z | p |")
print("|---|---|---|---|---|---|---|")
prep = {}
for sec in "BA":
    for nombre, (clase, bloque) in CLASES.items():
        rs, lab, cs, V, gr = prepara(sec, clase, bloque)
        M = matriz(rs, V); prep[(sec, nombre)] = (rs, lab, cs, V, gr, M)
        real, mu, sd, z, p = z_de(M, lab, cs, gr)
        print(f"| {sec} | {nombre} | {len(cs)} ({len(rs)} líneas) | {real:.4f} | {mu:.4f}±{sd:.4f} | {z:+.1f} | {p:.3f} |")
        sys.stdout.flush()

print("\n## 2) Curva de sensibilidad: clave distinta inyectada en UNA clase del propio Voynich\n")
print("A las líneas de UNA clase (2.ª línea de párrafo, mayúscula `t`, línea 2 de página, inicial `o`) se les aplican m")
print("intercambios de glifos elegidos entre los 12 más frecuentes (o entre los raros, rango 13-25). Mediana de z en 10")
print("repeticiones (50 permutaciones cada una). m=0 = sin tocar. Detectable si sube claramente sobre m=0 (≥ 3 por encima).\n")


def inyecta(rs, lab, objetivo, V, pares):
    sw = {}
    for a, b in pares:
        sw[a], sw[b] = b, a
    out = []
    for r, c in zip(rs, lab):
        if c == objetivo:
            r = dict(r, g=[sw.get(x, x) for x in r['g']])
        out.append(r)
    return out


print("| sección | clase (clase alterada) | glifos | m=0 | m=1 | m=2 | m=3 | m=4 | m=6 |")
print("|---|---|---|---|---|---|---|---|---|")
for sec in "BA":
    for nombre, objetivo in (("línea en párrafo 1..4,5+ (sin 1.ª)", 1), ("mayúscula p/t/k/f/otra (nulo: párrafos)", 't'),
                             ("línea en página 0..9,10+ (sin 1.ª de párrafo)", 2), ("inicial de la línea (sin 1.ª de párrafo)", 'o')):
        rs, lab, cs, V, gr, M0 = prep[(sec, nombre)]
        if objetivo not in cs: continue
        for zona, pool in (("frecuentes", V[:12]), ("raros 13-25", V[12:25])):
            cel = []
            for m in (0, 1, 2, 3, 4, 6):
                zs = []
                for rep in range(10 if m else 3):
                    gl = list(rng.choice(pool, 2 * m, replace=False))
                    pares = [(gl[2 * i], gl[2 * i + 1]) for i in range(m)]
                    r2 = inyecta(rs, lab, objetivo, V, pares)
                    zs.append(z_de(matriz(r2, V), lab, cs, gr, 50)[3])
                cel.append(f"{np.median(zs):+.1f}")
            print(f"| {sec} | {nombre} ({objetivo}) | {zona} | " + " | ".join(cel) + " |")
            sys.stdout.flush()
