"""E73 · Deshacer las "manías del escriba" (idea 3, elegida por el usuario 2026-12-19). Paso previo a cualquier ataque.

Pregunta: ¿hay glifos que dependen del SITIO (1.ª línea de párrafo, borde de línea, final de la palabra anterior) y no del
mensaje? ¿Se pueden deshacer con reglas sencillas (en el sitio C: cambiar g por h / quitar g / añadir g)?
Método: referencia = palabras interiores de líneas normales. Para cada sitio, distancia JS entre sus bigramas de glifos (con
bordes de palabra) y los de la referencia. Se elige en cada paso la regla que más la reduce (voraz), aprendiendo en la MITAD de las
páginas y midiendo en la otra mitad. Suelo = JS de palabras de referencia tomadas al azar (mismo tamaño, mismas páginas).
Todo va dentro de la línea: no depende del orden de las páginas (decisión 14).
Control positivo: latín con manías inventadas (¿las recupera?). Control negativo: latín sin manías (¿inventa reglas?).
Uso: .venv/bin/python scripts/analisis/manias.py > results/manias.md
"""
import sys; sys.path.insert(0, ".")
import re
from collections import Counter, defaultdict
import numpy as np
from voynich import ivtff
from voynich.search import pages
from voynich.tokenize import tokenize

MINW = 150      # palabras mínimas por sitio
MAXR = 4        # reglas por sitio
rng = np.random.default_rng(0)


def lee_voynich(sec):
    """-> lista de (folio, nº de línea en el párrafo, ¿última del párrafo?, [palabra = tupla de glifos | None])"""
    P, L, k = pages(), [], 0
    for raw in open('data/raw/voynich/ZL3b-n.txt', encoding='utf-8', errors='replace'):
        m = re.match(r'<(f\w+)\.(\d+),(.)(\w+)>\s+(.*)', raw)
        if not m or not m.group(4).startswith('P'):
            continue
        fol, txt = m.group(1), m.group(5)
        k = 0 if '<%>' in txt else k + 1
        if fol not in P or P[fol].currier != sec:
            continue
        w = [tuple(tokenize(x, 'glyph')) if re.fullmatch('[a-z]+', x) else None
             for x in re.split(r'[.,]', ivtff.clean_line(txt)) if x]
        if w:
            L.append((fol, k, '<$>' in txt, w))
    return L


def lee_latin(npal, manias):
    ws = open('data/lang/la/corpus.txt').read().split()[50000:50000 + npal]
    L, i, n = [], 0, 0
    while i + 9 < len(ws):
        k = n % 6
        w = [tuple(x) for x in ws[i:i + 9]]; i += 9
        if manias:
            o = []
            for j, x in enumerate(w):
                x = list(x)
                if k == 0: x = ['k' if c == 't' and rng.random() < .7 else c for c in x]        # 1.ª línea: t -> k
                if j == 0 and k and rng.random() < .5: x = ['y'] + x                            # inicio de línea: añade y
                if j == 8 and x[-1] == 's' and rng.random() < .8: x[-1] = 'z'                   # fin de línea: s -> z
                if o and o[-1][-1] == 'm' and x[0] in 'ae' and rng.random() < .7: x = ['h'] + x  # tras -m: añade h
                o.append(tuple(x))
            w = o
        L.append((f"p{n // 24}", k, k == 5, w)); n += 1
    return L


def sitios(L):
    S = defaultdict(list)                 # sitio -> [(folio, palabra)]
    for fol, k, ult, w in L:
        n = len(w)
        for j, x in enumerate(w):
            if x is None: continue
            if k == 0:
                s = 'inicial de párrafo' if j == 0 else 'primera línea' if j < n - 1 else None
            elif j == 0: s = 'inicio de línea'
            elif j == n - 1: s = 'fin de párrafo' if ult else 'fin de línea'
            else:
                s = 'ref'
                if w[j - 1]: S['tras -' + w[j - 1][-1]].append((fol, x))
            if s: S[s].append((fol, x))
    return S


def big(w):
    b = ('^',) + w + ('$',)
    return list(zip(b[:-1], b[1:]))


def cuenta(tipos):
    c = Counter()
    for w, n in tipos.items():
        for b in big(w): c[b] += n
    return c


def js(a, b):
    na, nb = sum(a.values()), sum(b.values()); t = 0.0
    for k in set(a) | set(b):
        p, q = a.get(k, 0) / na, b.get(k, 0) / nb; m = (p + q) / 2
        if p > 0: t += p * np.log2(p / m) / 2
        if q > 0: t += q * np.log2(q / m) / 2
    return t


def aplica(w, r):
    op, d, g, h = r
    if op == 'cambia':
        if d == 'ini': return (h,) + w[1:] if w[0] == g else w
        if d == 'fin': return w[:-1] + (h,) if w[-1] == g else w
        return tuple(h if c == g else c for c in w) if g in w else w
    if op == 'quita':
        if len(w) < 2: return w
        if d == 'ini': return w[1:] if w[0] == g else w
        return w[:-1] if w[-1] == g else w
    if d == 'ini': return (g,) + w if w[0] == h else w          # añade g delante de h
    return w + (g,) if w[-1] == h else w


def transforma(tipos, r):
    o = Counter()
    for w, n in tipos.items(): o[aplica(w, r)] += n
    return o


def candidatas(tipos, glifos):
    ini, fin, tot = Counter(), Counter(), Counter()
    for w, n in tipos.items():
        ini[w[0]] += n; fin[w[-1]] += n
        for c in set(w): tot[c] += n
    u = max(8, 0.01 * sum(tipos.values()))
    for d, c in (('ini', ini), ('fin', fin), ('todo', tot)):
        for g in [g for g in c if c[g] >= u]:
            for h in glifos:
                if h != g: yield ('cambia', d, g, h)
            if d != 'todo': yield ('quita', d, g, '')
    for d, c in (('ini', ini), ('fin', fin)):
        for h in [h for h in c if c[h] >= u]:
            for g in glifos: yield ('añade', d, g, h)


def nombre(r):
    op, d, g, h = r
    s = {'ini': 'al empezar la palabra', 'fin': 'al acabar la palabra', 'todo': 'en toda la palabra'}[d]
    return {'cambia': f"{g}→{h} {s}", 'quita': f"quitar {g} {s}", 'añade': f"añadir {g} junto a {h} {s}"}[op]


def mitad(lista, par, fols):
    return [(f, w) for f, w in lista if fols[f] % 2 == par]


def suelo(sitio, ref, veces=20):
    """JS de muestras al azar de la referencia con las mismas páginas y tamaños."""
    por = defaultdict(list)
    for i, (f, _) in enumerate(ref): por[f].append(i)
    nf, v = Counter(f for f, _ in sitio), []
    for _ in range(veces):
        idx = [i for f, n in nf.items() if por[f] for i in rng.choice(por[f], min(n, len(por[f])), replace=False)]
        m = set(idx)
        a = Counter(ref[i][1] for i in idx); b = Counter(w for i, (_, w) in enumerate(ref) if i not in m)
        v.append(js(cuenta(a), cuenta(b)))
    return np.mean(v), np.std(v)


def conocidas(tipos, voc):
    n = sum(tipos.values())
    return sum(c for w, c in tipos.items() if w in voc) / n


def analiza(titulo, L):
    S = sitios(L); ref = S.pop('ref')
    fl = sorted({l[0] for l in L}); pm = rng.permutation(len(fl)); fols = {f: int(pm[i]) for i, f in enumerate(fl)}
    glifos = [g for g, n in Counter(c for _, w in ref for c in w).items() if n >= 50]
    print(f"\n## {titulo}\n\nReferencia: {len(ref)} palabras interiores de líneas normales.\n")
    print("| sitio | palabras | JS (suelo ± σ) | regla para deshacer | exceso quitado: aprendido | en la otra mitad | palabras conocidas |")
    print("|---|---|---|---|---|---|---|")
    for s in sorted(S, key=lambda s: (s.startswith('tras'), -len(S[s]))):
        d = S[s]
        if len(d) < MINW: continue
        # para "tras -x", la referencia incluye esas mismas palabras: se quitan
        r0 = ref
        if s.startswith('tras'):
            q = Counter(d); r0 = []
            for e in ref:
                if q[e] > 0: q[e] -= 1
                else: r0.append(e)
        mu, sd = suelo(d, r0)
        J = js(cuenta(Counter(w for _, w in d)), cuenta(Counter(w for _, w in r0)))
        A, B = (Counter(w for _, w in mitad(d, p, fols)) for p in (0, 1))
        RA, RB = (cuenta(Counter(w for _, w in mitad(r0, p, fols))) for p in (0, 1))
        voc = {w for w, n in Counter(w for _, w in r0).items() if n >= 2}
        ja0, jb0 = js(cuenta(A), RA), js(cuenta(B), RB); ja, jb = ja0, jb0; kb = conocidas(B, voc)
        pref = f"| {s} | {len(d)} | {J:.4f} ({mu:.4f} ± {sd:.4f}) "
        exc = max(J - mu, 1e-9)
        if J < mu + 4 * sd:
            print(pref + "| (no se distingue) | | | |"); continue
        puso = False
        for _ in range(MAXR):
            mejor = min(((js(cuenta(transforma(A, r)), RA), r) for r in candidatas(A, glifos)), key=lambda x: x[0])
            g = ja - mejor[0]
            B2 = transforma(B, mejor[1]); jb2 = js(cuenta(B2), RB)
            if g < max(0.03 * exc, 2 * sd) or jb2 >= jb: break       # tiene que mejorar también en la mitad no vista
            k2 = conocidas(B2, voc)
            print(pref + f"| {nombre(mejor[1])} | {g / exc:.0%} | {(jb - jb2) / exc:.0%} | {kb:.0%} → {k2:.0%} |"); sys.stdout.flush()
            A, B, ja, jb, kb = transforma(A, mejor[1]), B2, mejor[0], jb2, k2; pref, puso = "| | | ", True
        if not puso: print(pref + "| (distinto, pero ninguna regla sencilla lo arregla) | | | |")
        sys.stdout.flush()


if __name__ == '__main__':
    print("# E73 · Manías del escriba: qué glifos dependen del sitio y si se pueden deshacer\n")
    print("\"Exceso\" = JS por encima del suelo; cada regla dice qué parte quita en las páginas de aprendizaje y en las no vistas.")
    analiza("Control positivo: latín con 4 manías (1.ª línea t→k; inicio de línea +y; fin de línea s→z; tras -m +h)", lee_latin(24000, True))
    analiza("Control negativo: el mismo latín sin manías", lee_latin(24000, False))
    analiza("Voynich B", lee_voynich('B'))
    analiza("Voynich A", lee_voynich('A'))
