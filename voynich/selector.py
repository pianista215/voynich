"""E121 · Cifra de SELECTOR (idea del usuario, 2026-12-29): un glifo marca qué glifos de alrededor valen
("toma la siguiente", "las dos siguientes", "la anterior y la siguiente", "las dos anteriores"), o un glifo de
INICIO y otro de FIN encierran lo que vale; el resto es relleno. Los espacios del manuscrito pueden ser la marca.

Reglas (dict):
  {"k": "m", "m": glifo | "#", "o": (desplazamientos), "c": bool, "s": "pal" | "flujo"}
     m = "#": la marca es el espacio (o=+1 primer glifo de cada palabra, -1 último de la anterior...).
     c = True: los glifos tomados forman UN símbolo (p.ej. "marca+siguiente" o pareja = 1 letra; verboso).
     s = "pal": lo tomado debe estar en la misma palabra que la marca; "flujo": se ignoran los espacios.
  {"k": "b", "S": inicio, "E": fin, "d": "dentro" | "fuera", "s": ...}: corchetes (S == E: interruptor).
  {"k": "u", "r": [regla, regla]}: unión de dos reglas de marca (cada marca con su desplazamiento).

Prueba sin clave (`criba`): una sustitución simple u homofónica NO puede bajar la entropía de las letras
(H1 del cifrado >= H1 del claro). Si lo seleccionado tiene menos entropía que la lengua de menos entropía, no
puede ser letra a letra (solo una cifra con pérdida). Las lecturas erróneas (decisión 17) SUBEN la entropía:
no hacen fallar la prueba.
"""
from __future__ import annotations

import json
from collections import Counter

import numpy as np

from . import langmodel
from .tokenize import tokenize

OFFS = [(1,), (2,), (-1,), (-2,), (1, 2), (-2, -1), (-1, 1)]
COMB = [(0, 1), (1, 2), (-1, 1), (-1, 0)]


def palabras(lines, scheme="glyph"):
    """-> lista de palabras (listas de glifos); las ilegibles (None) se quitan."""
    return [tokenize(w, scheme) for ln in lines for w in ln if w]


def aplana(ws):
    g = [t for w in ws for t in w]
    wid = np.repeat(np.arange(len(ws)), [len(w) for w in ws])
    ini = np.cumsum([0] + [len(w) for w in ws[:-1]])
    return g, wid, ini


def nombre(r) -> str:
    if r["k"] == "u":
        return " | ".join(nombre(x) for x in r["r"])
    if r["k"] == "b":
        return f"[{r['S']}…{r['E']}] {r['d']} {r['s']}"
    o = ",".join(f"{x:+d}" for x in r["o"])
    return f"{r['m']}{'=' if r['c'] else '@'}{o} {r['s']}"


def _destinos(r, g, wid, ini):
    """-> lista de tuplas de posiciones (una por anclaje), en orden de anclaje."""
    n = len(g)
    if r["m"] == "#":
        out = []
        for a in ini:
            t = tuple(a + o - 1 if o > 0 else a + o for o in r["o"])
            if all(0 <= x < n for x in t):
                out.append(t)
        return out
    pos = [i for i, x in enumerate(g) if x == r["m"]]
    out = []
    for i in pos:
        t = tuple(i + o for o in r["o"])
        if all(0 <= x < n for x in t) and (r["s"] == "flujo" or all(wid[x] == wid[i] for x in t)):
            out.append(t)
    return out


def extrae(ws, r):
    """-> (símbolos seleccionados, nº de glifos usados, máscara de glifos seleccionados, tr).
    tr[j] = True si los símbolos j y j+1 vienen de anclajes distintos (marcas, corchetes o huecos distintos): bajo la
    hipótesis son letras seguidas del claro, y su información mutua debe ser la de la lengua."""
    g, wid, ini = aplana(ws)
    sel = np.zeros(len(g), bool)
    if r["k"] == "b":
        out, seg, dentro, k = [], [], False, 0
        inis = _set_ini(ini)
        for i, x in enumerate(g):
            if r["s"] == "pal" and i in inis:
                dentro = False; k += 1
            if x == r["S"] and (not dentro or r["S"] != r["E"]):
                dentro = True; k += 1; continue
            if x == r["E"] and dentro:
                dentro = False; k += 1; continue
            if dentro == (r["d"] == "dentro"):
                out.append(x); seg.append(k); sel[i] = True
        seg = np.array(seg)
        return out, int(sel.sum()), sel, seg[1:] != seg[:-1]
    if r["k"] == "u":
        ts = np.array(sorted({x for q in r["r"] for t in _destinos(q, g, wid, ini) for x in t}), int)
        sel[ts] = True
        return [g[i] for i in ts], len(ts), sel, np.diff(ts) != 1
    ts = _destinos(r, g, wid, ini)
    if r["c"]:
        out = ["+".join(g[x] for x in t) for t in ts]
        anc = np.arange(len(ts))
    else:
        out = [g[x] for t in ts for x in t]
        anc = np.repeat(np.arange(len(ts)), len(r["o"]))
    for t in ts:
        sel[list(t)] = True
    return out, int(sel.sum()), sel, anc[1:] != anc[:-1]


def mi_exceso(xs, tr, reps=3, seed=0) -> float:
    """Información mutua (bits) entre símbolos de anclajes seguidos, menos la del mismo texto barajado (quita el sesgo).
    Una sustitución homofónica con homófono al azar la CONSERVA: I(C1;C2) = I(P1;P2)."""
    xs = np.array(xs, dtype=object); j = np.flatnonzero(tr)
    if len(j) < 200:
        return float("nan")

    def mi(v):
        a, b = list(v[j]), list(v[j + 1])
        return h1(a) + h1(b) - h1(list(zip(a, b)))
    rng = np.random.default_rng(seed)
    return float(mi(xs) - np.mean([mi(xs[rng.permutation(len(xs))]) for _ in range(reps)]))


_INI_CACHE: dict = {}


def _set_ini(ini):
    k = id(ini)
    if k not in _INI_CACHE:
        _INI_CACHE.clear(); _INI_CACHE[k] = set(int(x) for x in ini)
    return _INI_CACHE[k]


# ------------------------------------------------------------------ entropías (Miller-Madow)
def h1(xs) -> float:
    c = np.array(list(Counter(xs).values()), float); n = c.sum()
    if n < 2:
        return 0.0
    p = c / n
    return float(-(p * np.log2(p)).sum() + (len(c) - 1) / (2 * n * np.log(2)))


def h2(xs) -> float:
    """Entropía condicional H(x_i | x_{i-1})."""
    return h1(list(zip(xs[:-1], xs[1:]))) - h1(xs[:-1])


_REF: dict = {}


def referencia(n: int, langs, reps: int = 3, seed: int = 0) -> dict:
    """H1/H2 de cada lengua (letras sin espacios) en trozos de n letras del 10 % final no visto; media de `reps` trozos."""
    from .pareja import ROOT
    out = {}
    for lid in langs:
        key = (lid, n)
        if key not in _REF:
            if lid not in _REF:
                w = (ROOT / "data/lang" / lid / "corpus.txt").read_text().split()
                _REF[lid] = langmodel.to_ids("".join(w[int(len(w) * 0.5):])).astype(int)
            ids, rng = _REF[lid], np.random.default_rng(seed)
            m = min(n, len(ids) - 1)
            a, b = [], []
            for _ in range(reps):
                s0 = int(rng.integers(0, len(ids) - m))
                x = list(ids[s0:s0 + m]); a.append(h1(x)); b.append(h2(x))
            _REF[key] = (float(np.mean(a)), float(np.mean(b)))
        out[lid] = _REF[key]
    return out


# ------------------------------------------------------------------ reglas
def reglas(ws, nmarcas=22, ncorch=14):
    cnt = Counter(t for w in ws for t in w)
    top = [t for t, _ in cnt.most_common(nmarcas)]
    out = []
    for m in ["#"] + top:
        scopes = ["pal"] if m == "#" else ["pal", "flujo"]
        for s in scopes:
            for o in OFFS:
                out.append({"k": "m", "m": m, "o": o, "c": False, "s": s})
            for o in COMB:
                if m == "#" and 0 in o:
                    continue
                out.append({"k": "m", "m": m, "o": o, "c": True, "s": s})
    tb = [t for t, _ in cnt.most_common(ncorch)]
    for S in tb:
        for E in tb:
            for d in ("dentro", "fuera"):
                for s in ("pal", "flujo"):
                    out.append({"k": "b", "S": S, "E": E, "d": d, "s": s})
    return out


def raros(ws, ncorch=14, minc=20):
    """Glifos poco frecuentes (fuera de los `ncorch` primeros, con >= minc apariciones): candidatos a INICIO/FIN raros
    (usuario 2026-12-29, añadido a E121: "sí, añádelo")."""
    cnt = Counter(t for w in ws for t in w)
    return [t for t, c in cnt.most_common()[ncorch:] if c >= minc]


def reglas_raras(ws, ncorch=14, minc=20):
    """Corchetes con al menos un glifo RARO como inicio o fin (los de dos glifos frecuentes ya están en `reglas`)."""
    cnt = Counter(t for w in ws for t in w)
    tb = [t for t, _ in cnt.most_common(ncorch)]
    rr = raros(ws, ncorch, minc)
    out = []
    for S in tb + rr:
        for E in tb + rr:
            if S not in rr and E not in rr:
                continue
            for d in ("dentro", "fuera"):
                for s in ("pal", "flujo"):
                    out.append({"k": "b", "S": S, "E": E, "d": d, "s": s})
    return out


def rid(r) -> str:
    return json.dumps(r, sort_keys=True, ensure_ascii=False)


def markov_palabras(ws, seed=1):
    """Control: cadena de Markov de orden 1 sobre glifos + espacio ('#'), cortada otra vez en palabras."""
    rng = np.random.default_rng(seed)
    flat = [t for w in ws for t in w + ["#"]]
    nxt: dict = {}
    for a, b in zip(flat[:-1], flat[1:]):
        nxt.setdefault(a, []).append(b)
    out, cur = [], [flat[0]]
    x = flat[0]
    for _ in range(len(flat) - 1):
        x = nxt[x][rng.integers(len(nxt[x]))] if x in nxt else flat[0]
        if x == "#":
            if cur: out.append(cur)
            cur = []
        else:
            cur.append(x)
    if cur: out.append(cur)
    return out


# ------------------------------------------------------------------ control positivo
def planta(ws, r, lang, seed=1, noise=0.02, nhom=34):
    """Esconde latín (u otra lengua) en el texto REAL con la regla r: los glifos que r selecciona se sustituyen
    por un homofónico del claro (símbolos = tipos de glifo del Voynich); el resto (relleno, marcas) queda como está.
    Después `noise` de glifos cambiados al azar (lecturas erróneas, decisión 17). -> (palabras, verdad por símbolo)."""
    from .pareja import ROOT
    rng = np.random.default_rng(seed)
    g, wid, ini = aplana(ws)
    _, _, sel, _ = extrae(ws, r)
    marca = set([r.get("m"), r.get("S"), r.get("E")]) - {None}
    comb = r.get("c", False)
    if comb:   # cada anclaje = UN símbolo de varios glifos (verboso): homófonos entre las combinaciones reales más frecuentes
        ts = _destinos(r, g, wid, ini)
        vocab = [t for t, _ in Counter(tuple(g[x] for x in t) for t in ts).most_common() if not set(t) & marca]
        nhom = max(nhom, 60)
    else:
        vocab = [t for t, _ in Counter(g).most_common() if t not in marca]
    words = (ROOT / "data/lang" / lang / "corpus.txt").read_text().split()
    ids = langmodel.to_ids("".join(words[int(len(words) * 0.9):])).astype(int)
    f = np.bincount(ids, minlength=langmodel.NL).astype(float); h = (f > 0).astype(int)
    nh = min(nhom, len(vocab))
    while h.sum() < nh: h[np.argmax(f / np.maximum(h, 1) * (h > 0))] += 1
    simb = [vocab[i] for i in rng.permutation(int(h.sum()))]; off = np.cumsum(h) - h
    verdad = {}
    for L in range(langmodel.NL):
        for j in range(h[L]):
            verdad["+".join(simb[off[L] + j]) if comb else simb[off[L] + j]] = L
    g2, k = list(g), int(rng.integers(0, len(ids) // 3))
    for t in (ts if comb else [(i,) for i in np.flatnonzero(sel)]):
        L = ids[k % len(ids)]; k += 1
        v = simb[off[L] + rng.integers(h[L])]
        for x, y in zip(t, v if comb else (v,)):
            g2[x] = y
    todos = [t for t, _ in Counter(g).most_common(40)]
    for i in np.flatnonzero(rng.random(len(g2)) < noise):
        g2[i] = todos[rng.integers(len(todos))]
    out, p = [], 0
    for w in ws:
        out.append(g2[p:p + len(w)]); p += len(w)
    return out, verdad
