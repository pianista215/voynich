"""Ataque por PATRÓN DE REPETICIONES a las palabras más largas (idea del usuario, 2026-12-07).

En una sustitución simple (un glifo = una letra, biyectiva), un tramo cifrado y su original tienen el MISMO
patrón de repeticiones (isomorfos). Las "palabras" más largas del Voynich (≥ 13 glifos, casi todas hápax y con
pinta de varias palabras pegadas) se buscan en el TEXTO CONTINUO de cada lengua, SIN espacios (por si los
espacios son una trampa: el tramo puede cruzar palabras). Codificación: para cada posición, distancia a la
aparición anterior del mismo símbolo; dos tramos son isomorfos si coinciden esas distancias dentro del tramo.
Comparación vectorizada sobre todo el corpus.
Después: COHERENCIA CONJUNTA — los glifos comunes a varias palabras largas deben recibir la misma letra; se
cuenta cuántas combinaciones de coincidencias son compatibles entre sí.
Control: las mismas palabras con sus glifos BARAJADOS dentro de la palabra (mismo inventario, patrón al azar).
Reproducir: nice .venv/bin/python -I scripts/analisis/patrones.py -> results/patrones.md
"""
import itertools
import sys
from collections import Counter

import numpy as np

sys.path.insert(0, ".")
from voynich import langmodel as L  # noqa: E402
from voynich.search import pages  # noqa: E402
from voynich.tokenize import tokenize  # noqa: E402

SCHEME, MINLEN, NWORDS = "glyph", 13, 12
rng = np.random.default_rng(0)


def prevdist(seq):
    last, out = {}, []
    for i, s in enumerate(seq):
        out.append(i - last[s] if s in last else 0)
        last[s] = i
    return np.array(out, np.int32)


def matches(word, text_ids, pd):
    """Inicios de tramos del texto isomorfos a `word` (lista de símbolos)."""
    d = prevdist(word)
    n, Lw = len(text_ids), len(word)
    ok = np.ones(n - Lw + 1, bool)
    for j in range(Lw):
        col = pd[j:n - Lw + 1 + j]
        ok &= (col == d[j]) if d[j] > 0 else ((col == 0) | (col > j))
        if not ok.any():
            break
    return np.flatnonzero(ok)


def consistent(maps):
    g2l, l2g = {}, {}
    for m in maps:
        for g, l in m.items():
            if g2l.setdefault(g, l) != l or l2g.setdefault(l, g) != g:
                return False
    return True


cnt = Counter()
for p in pages().values():
    if p.illustration != "combo":
        cnt.update(w for w in p.text_spaced.split() if "?" not in w)
longw = sorted(cnt, key=lambda w: -len(tokenize(w, SCHEME)))
longw = [w for w in longw if len(tokenize(w, SCHEME)) >= MINLEN][:NWORDS]
out = ["# Ataque por patrón de repeticiones (palabras más largas)", "",
       f"Esquema `{SCHEME}`, {len(longw)} palabras de ≥ {MINLEN} glifos. Coincidencias = tramos del texto continuo de "
       "la lengua (sin espacios, pueden cruzar palabras) con el MISMO patrón de repeticiones (sustitución biyectiva). "
       "`barajado` = misma palabra con sus glifos desordenados (control).", ""]
langs = ("la", "la_rit", "osp_med", "osp_xv", "ca", "gp", "gl_pt_xv", "it", "fr", "enm", "gmh")
head = "| palabra | glifos | " + " | ".join(langs) + " |"
out += [head, "|" + "---|" * (len(langs) + 2)]
texts = {}
for lang in langs:
    t = L.to_ids("".join(open(f"data/lang/{lang}/corpus.txt").read().split()))
    texts[lang] = (t, prevdist(t))
found = {}
for w in longw:
    toks = tokenize(w, SCHEME)
    row = [f"`{w}`", str(len(toks))]
    for lang in langs:
        t, pd = texts[lang]
        m = matches(toks, t, pd)
        sh = [toks[i] for i in rng.permutation(len(toks))]
        ms = matches(sh, t, pd)
        found[(w, lang)] = (toks, m)
        row.append(f"{len(m)} ({len(ms)})")
    out.append("| " + " | ".join(row) + " |")
out += ["", "Entre paréntesis, el control barajado. Corpus: 0,3-2 M letras por lengua.", "",
        "## Coherencia conjunta (glifos comunes → misma letra)", ""]
for lang in langs:
    t, _ = texts[lang]
    cands = []
    for w in longw:
        toks, m = found[(w, lang)]
        maps = []
        for s in m[:400]:
            mp = {}
            for g, l in zip(toks, t[s:s + len(toks)]):
                mp[g] = int(l)
            maps.append((mp, s))
        if maps:
            cands.append((w, maps))
    best, best_set = 0, None
    # búsqueda voraz/backtracking: cuántas palabras largas pueden tener a la vez coincidencias coherentes
    def bt(i, chosen):
        nonlocal_best = [0, None]
        return nonlocal_best
    order = sorted(cands, key=lambda c: len(c[1]))
    stack = [(0, [])]
    explored = 0
    while stack and explored < 200000:
        i, chosen = stack.pop()
        explored += 1
        if len(chosen) > best:
            best, best_set = len(chosen), list(chosen)
        if i >= len(order):
            continue
        stack.append((i + 1, chosen))  # saltar esta palabra
        w, maps = order[i]
        for mp, s in maps:
            if consistent([c[1] for c in chosen] + [mp]):
                stack.append((i + 1, chosen + [(w, mp, s)]))
    if best_set:
        desc = "; ".join(f"`{w}`→\"{L.ALPHABET[0:0]}{''.join(L.ALPHABET[i] for i in t[s:s+len(tokenize(w, SCHEME))])}\""
                         for w, mp, s in best_set)
    else:
        desc = "—"
    out.append(f"- **{lang}**: palabras con coincidencia {len(cands)}/{len(longw)}; máximo coherente a la vez: **{best}** · {desc}")
open("results/patrones.md", "w").write("\n".join(out) + "\n")
print("\n".join(out))

# ---- Con palabras de 9-11 glifos (sí hay coincidencias): ¿los patrones reales se parecen MÁS a una lengua que
# los mismos glifos barajados? Suma de coincidencias reales / barajadas (3 barajados por palabra).
mid = [w for w in cnt if 9 <= len(tokenize(w, SCHEME)) <= 11]
mid = sorted(mid, key=lambda w: -cnt[w])[:150]
out += ["", f"## Palabras de 9-11 glifos ({len(mid)} más frecuentes): coincidencias reales vs barajadas", "",
        "| lengua | coincidencias reales | barajadas (media) | cociente | palabras con ≥ 1 coincidencia |", "|---|---|---|---|---|"]
for lang in langs:
    t, pd = texts[lang]
    r = b = nz = 0
    for w in mid:
        toks = tokenize(w, SCHEME)
        k = len(matches(toks, t, pd)); r += k; nz += k > 0
        b += np.mean([len(matches([toks[i] for i in rng.permutation(len(toks))], t, pd)) for _ in range(3)])
    out.append(f"| {lang} | {r} | {b:.0f} | **{r/max(b,1):.2f}** | {nz}/{len(mid)} |")
open("results/patrones.md", "w").write("\n".join(out) + "\n")
print("\n".join(out[-14:]))
