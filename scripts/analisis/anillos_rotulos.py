"""E129 · Anillos por pares/impares y por posición sobre colecciones PEQUEÑAS de rótulos (ideas del usuario, 2027-01-01).

"¿Sustituciones o anillo fácil, pero que vaya por pares e impares? Para la primera uso un anillo, para la segunda otro, para la tercera el de la
primera. Otra: lo mismo pero por posición, la primera y la última tienen su propio anillo y las del medio otro (o solo la primera, o solo la
última). … Otra: todo va con un anillo, pero la última se usa de terminación. Y todo esto podría ir mezclado." Con fuerza bruta sobre pocas
palabras, diccionario tolerante (no es 100 % de fiar) y abreviaturas.

MODELO. Alfabeto base B: glifo → letra (o nulo, ≤ 2 tipos de glifo nulos; homófonos permitidos). HORARIO: cada glifo de cada palabra usa un
anillo r = h(posición, largo, nº de palabra). ANILLO:
  · "facil": el alfabeto ORDENADO girado s_r pasos (s_0 = 0): letra = AL[(B[g] + s_r) mod 24]. Los giros van por FUERZA BRUTA (23 con dos
    anillos; con tres, 23² = 529 en el pulido final) y B por recocido.
  · "libre": cada anillo su propia sustitución (B_r independiente): el caso "sustituciones".
Horarios: uno (sustitución simple, la referencia) · letra_par (1.ª, 3.ª, 5.ª letra un anillo; 2.ª, 4.ª otro) · palabra_par (palabra 1, 3, 5 de la
rueda un anillo; 2, 4 otro; solo donde el orden es el del círculo) · ini_med_fin (primera, medio y última, 3 anillos) · ext_med (primera y última un
anillo, medio otro) · ini_resto · fin_resto. TERMINACIÓN (mezclable con todos): el ÚLTIMO glifo puede valer una terminación frecuente de la lengua
(las 24 terminaciones de 2-3 letras más frecuentes del corpus) en vez de una letra.
PUNTUACIÓN tolerante: palabra de la lengua 1; a una letra de distancia o abreviatura (suspensión/contracción) 0,5; < 2 letras o número romano 0.
Cada rótulo con su mejor variante de transcripción.
CONTROLES: nulo = colecciones SINTÉTICAS con la misma estructura (markov1 de glifos de todos los rótulos del manuscrito, mismos largos, mismas
variantes), buscadas IGUAL → p = (1 + nulos ≥ real) / (N + 1). El nulo tiene la misma libertad que el real: calibra el sobreajuste de cada
esquema. Control positivo: palabras de la lengua (mismos largos) cifradas con el esquema, buscadas igual, frente al mismo nulo.
REPLICACIÓN: el mismo esquema en otras ruedas (zodiaco, f68r1, f68r2, f69r…): un esquema de verdad debería salir en varias, no en una.
"""
import json
import os
import re
import sys
import time
from collections import Counter, defaultdict
from multiprocessing import Pool
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/analisis"))
import okodar_primero as O  # noqa: E402
import okodar_rueda as RU  # noqa: E402
from voynich import langmodel  # noqa: E402
from voynich.search import pages  # noqa: E402
from voynich.tokenize import tokenize  # noqa: E402

AL = list(langmodel.ALPHABET)
NULO = -1
ROMANO = re.compile(r"^m*(c[md]|d?c{0,3})(x[cl]|l?x{0,3})(i[xuv]|[uv]?i{0,3})$")
ALTA = RU.ALTA
PASOS = int(os.environ.get("PASOS", "15000"))
REIN = int(os.environ.get("REIN", "4"))
NNUL = int(os.environ.get("NNUL", "20"))
MAXNUL = 2

HORARIOS = {
    "uno": (1, lambda j, n, w: 0),
    "letra_par": (2, lambda j, n, w: j % 2),
    "palabra_par": (2, lambda j, n, w: w % 2),
    "ini_med_fin": (3, lambda j, n, w: 1 if j == 0 else 2 if j == n - 1 else 0),
    "ext_med": (2, lambda j, n, w: 1 if j in (0, n - 1) else 0),
    "ini_resto": (2, lambda j, n, w: 1 if j == 0 else 0),
    "fin_resto": (2, lambda j, n, w: 1 if j == n - 1 else 0),
}


# ------------------------------------------------------------------ colecciones
def _palabras(txt):
    return [w for w in re.split(r"[.,]", txt.replace("!", "").replace("*", "")) if w and "?" not in w]


def colecciones():
    """{nombre: lista de rótulos (cada uno: lista de variantes = cadenas EVA)} en el orden del círculo."""
    P = pages()
    out = {}
    L = [l for t, l in P["f67r2"].items if t == "L"]
    caras, centro = L[19:31], L[31:39]
    out["f67r2_rueda"] = [[w] + RU.VARIANTES.get(w, []) for l in caras + centro for w in [l.replace(".", "").replace(",", "")]]
    for f in ("f70v2", "f71r", "f71v", "f72r2", "f72r3", "f72v1", "f72v2", "f72v3", "f73r", "f73v", "f68r1", "f68r2", "f69r"):
        ws = [w for t, l in P[f].items if t == "L" for w in _palabras(l)]
        if len(ws) >= 12:
            out[f] = [[w] for w in ws[:40]]
    return out


def a_glifos(col, quita, rev):
    out = []
    for vs in col:
        r = []
        for x in vs:
            g = list(tokenize(x, "glyph"))
            if quita and len(g) > 1 and g[0] in ALTA:
                g = g[1:]
            if g:
                r.append(tuple(g[::-1] if rev else g))
        if r:
            out.append(r)
    return out


class Markov:
    """markov1 de glifos de TODOS los rótulos del manuscrito (con inicio/fin), para colecciones nulas con los mismos largos."""
    def __init__(self):
        P = pages()
        cnt = defaultdict(Counter)
        for f, p in P.items():
            for t, l in p.items:
                if t != "L":
                    continue
                for w in _palabras(l):
                    g = ["^"] + list(tokenize(w, "glyph")) + ["$"]
                    for a, b in zip(g, g[1:]):
                        cnt[a][b] += 1
        self.t = {a: (list(c), np.array(list(c.values()), float) / sum(c.values())) for a, c in cnt.items()}

    def palabra(self, n, rng):
        for _ in range(2000):
            g, a = [], "^"
            while True:
                ks, ps = self.t[a]
                a = ks[rng.choice(len(ks), p=ps)]
                if a == "$" or len(g) > n:
                    break
                g.append(a)
            if len(g) == n and a == "$":
                return tuple(g)
        return tuple(g[:n])

    def coleccion(self, molde, rng):
        """Mismos largos que el molde y el mismo nº de variantes (variante = un glifo cambiado por el sorteo markov)."""
        out = []
        for r in molde:
            w = self.palabra(len(r[0]), rng)
            vs = [w]
            for v in r[1:]:
                j = int(rng.integers(len(w)))
                vs.append(w[:j] + (self.palabra(1, rng) or (w[j],)) + w[j + 1:])
            out.append(vs)
        return out


# ------------------------------------------------------------------ puntuación tolerante
class Punt:
    def __init__(self, lang):
        lx = O.lexico(lang)
        self.tol = RU.Tol(lx, "sustitucion")
        self.abr = lx.abr
        self.cache = {}
        fin = Counter()
        for w, c in Counter((ROOT / f"data/lang/{lang}/corpus.txt").read_text().split()).items():
            for k in (2, 3):
                if len(w) > k + 1:
                    fin[w[-k:]] += c
        self.term = [x for x, _ in fin.most_common(24)]
        self.pool = lx.pool

    def val(self, s):
        v = self.cache.get(s)
        if v is None:
            if len(s) < 2 or ROMANO.match(s):
                v = 0.0
            else:
                v = self.tol.val(s)
                if v < 1 and len(s) >= 3 and s in self.abr:
                    v = max(v, 0.5)
            self.cache[s] = v
        return v


# ------------------------------------------------------------------ búsqueda
class Problema:
    """Colección en glifos + horario + anillo + terminación. Índices precalculados para la puntuación incremental."""
    def __init__(self, rot, horario, anillo, term, punt):
        self.rot, self.punt, self.term = rot, punt, term
        self.nr, h = HORARIOS[horario]
        self.libre = anillo == "libre"
        self.glifos = sorted({g for r in rot for v in r for g in v})
        gi = {g: i for i, g in enumerate(self.glifos)}
        self.G = len(self.glifos)
        self.pos = [[[(gi[g], h(j, len(v), w)) for j, g in enumerate(v)] for v in r] for w, r in enumerate(rot)]
        self.finales = sorted({p[-1][0] for r in self.pos for p in r})
        self.donde = defaultdict(set)
        for k, r in enumerate(self.pos):
            for p in r:
                for g, _ in p:
                    self.donde[g].add(k)
        self.TERM = [None] + punt.term

    def lee(self, p, B, s, T):
        out = []
        last = len(p) - 1
        for j, (g, r) in enumerate(p):
            if j == last and T is not None and T[g]:
                out.append(self.TERM[T[g]])
                continue
            b = B[r][g] if self.libre else B[0][g]
            if b == NULO:
                continue
            out.append(AL[b] if self.libre else AL[(b + s[r]) % 24])
        return "".join(out)

    def sc_rot(self, k, B, s, T):
        return max(self.punt.val(self.lee(p, B, s, T)) for p in self.pos[k])

    def nnul(self, B):
        return len({g for row in B for g in range(self.G) if row[g] == NULO}) if self.libre else sum(1 for x in B[0] if x == NULO)

    def busca(self, rng, s_fijo=None):
        nB = self.nr if self.libre else 1
        B = [list(rng.integers(0, 24, self.G)) for _ in range(nB)]
        s = [0] + ([int(x) for x in rng.integers(0, 24, self.nr - 1)] if s_fijo is None else list(s_fijo))
        T = [0] * self.G if self.term else None
        per = [self.sc_rot(k, B, s, T) for k in range(len(self.pos))]
        cur = best = sum(per); bst = ([list(x) for x in B], list(s), list(T) if T else None)
        giros_libres = (not self.libre) and self.nr > 1 and s_fijo is None
        for it in range(PASOS):
            temp = 1.0 * (1 - it / PASOS) + 0.02
            u = rng.random()
            if giros_libres and u < 0.05:
                r = 1 + int(rng.integers(self.nr - 1)); old = s[r]; s[r] = int(rng.integers(24))
                toc = range(len(self.pos))
                deshaz = lambda r=r, old=old: s.__setitem__(r, old)  # noqa: E731
            elif self.term and u < 0.15:
                g = self.finales[int(rng.integers(len(self.finales)))]; old = T[g]
                T[g] = int(rng.integers(len(self.TERM))) if rng.random() < 0.7 else 0
                toc = self.donde[g]
                deshaz = lambda g=g, old=old: T.__setitem__(g, old)  # noqa: E731
            else:
                r = int(rng.integers(nB)); g = int(rng.integers(self.G)); old = B[r][g]
                B[r][g] = NULO if rng.random() < 0.04 else int(rng.integers(24))
                if B[r][g] == NULO and self.nnul(B) > MAXNUL:
                    B[r][g] = old
                    continue
                toc = self.donde[g]
                deshaz = lambda r=r, g=g, old=old: B[r].__setitem__(g, old)  # noqa: E731
            nuevo = {k: self.sc_rot(k, B, s, T) for k in toc}
            d = sum(nuevo[k] - per[k] for k in toc)
            if d >= 0 or rng.random() < np.exp(d / temp):
                for k, v in nuevo.items():
                    per[k] = v
                cur += d
                if cur > best + 1e-9:
                    best = cur; bst = ([list(x) for x in B], list(s), list(T) if T else None)
            else:
                deshaz()
        B, s, T = bst
        return self.pule(B, s, T, s_fijo is None)

    def total(self, B, s, T):
        return sum(self.sc_rot(k, B, s, T) for k in range(len(self.pos)))

    def pule(self, B, s, T, giros):
        """Coordenadas: cada glifo a su mejor letra; giros por FUERZA BRUTA (todas las combinaciones con 2-3 anillos fáciles)."""
        cur = self.total(B, s, T)
        mejora = True
        while mejora:
            mejora = False
            if giros and not self.libre and self.nr > 1:
                import itertools
                for comb in itertools.product(range(24), repeat=self.nr - 1):
                    v = self.total(B, [0, *comb], T)
                    if v > cur + 1e-9:
                        cur, s, mejora = v, [0, *comb], True
            for r in range(len(B)):
                for g in range(self.G):
                    old = B[r][g]
                    base = {k: self.sc_rot(k, B, s, T) for k in self.donde[g]}
                    for L in [NULO] + list(range(24)):
                        B[r][g] = L
                        if L == NULO and self.nnul(B) > MAXNUL:
                            continue
                        nuevo = {k: self.sc_rot(k, B, s, T) for k in self.donde[g]}
                        v = cur + sum(nuevo[k] - base[k] for k in nuevo)
                        if v > cur + 1e-9:
                            cur, old, mejora, base = v, L, True, nuevo
                    B[r][g] = old
            if T is not None:
                for g in self.finales:
                    old = T[g]
                    for x in range(len(self.TERM)):
                        T[g] = x
                        v = self.total(B, s, T)
                        if v > cur + 1e-9:
                            cur, old, mejora = v, x, True
                    T[g] = old
        return cur, B, s, T

    def mejor(self, rng):
        if not self.libre and self.nr == 2:                      # dos anillos fáciles: fuerza bruta del giro, recocido de B para cada uno
            res = [self.busca(rng, (k,)) for k in range(24) for _ in range(max(1, REIN // 2))]
        else:
            res = [self.busca(rng) for _ in range(REIN)]
        cur, B, s, T = max(res, key=lambda x: x[0])
        lect = [max((self.lee(p, B, s, T) for p in r), key=self.punt.val) for r in self.pos]
        exactas = sum(self.punt.val(x) == 1 for x in lect)
        return cur, s, lect, exactas


# ------------------------------------------------------------------ tareas
def esquemas():
    out = []
    for h in HORARIOS:
        for a in (("facil",) if h == "uno" else ("facil", "libre")):
            for t in (False, True):
                out.append((h, a, t))
    return out


def t_real(arg):
    lang, colname, quita, rev, (h, a, term), seed = arg
    O.guard()
    if h == "palabra_par" and not colname.startswith(("f67r2", "f7")):
        return None
    rng = np.random.default_rng(seed)
    punt = PUNT(lang)
    rot = a_glifos(COLS()[colname], quita, rev)
    t0 = time.time()
    real = Problema(rot, h, a, term, punt).mejor(rng)
    mk = MK()
    nul, nex = [], []
    for i in range(NNUL):
        r2 = mk.coleccion(rot, np.random.default_rng(seed * 1000 + i))
        x = Problema(r2, h, a, term, punt).mejor(rng)
        nul.append(x[0]); nex.append(x[3])
    nul, nex = np.array(nul), np.array(nex)
    p = (1 + (nul >= real[0]).sum()) / (len(nul) + 1)
    pex = (1 + (nex >= real[3]).sum()) / (len(nex) + 1)
    return dict(lang=lang, col=colname, quita=quita, se="rev" if rev else "fwd", horario=h, anillo=a, term=term, sc=real[0], giros=real[1],
                lecturas=real[2], exactas=real[3], nulo_ex=round(float(nex.mean()), 2), p_ex=round(float(pex), 3), nulo=round(float(nul.mean()), 2), desv=round(float(nul.std()), 2), nmax=float(nul.max()), p=round(float(p), 3),
                n=len(rot), seg=round(time.time() - t0))


def t_cp(arg):
    """Control positivo: palabras de la lengua con los largos de la rueda, cifradas con el esquema (alfabeto base al azar, 1-2 glifos por letra,
    giros al azar; terminación: la última letra/terminación del corpus con su propio glifo), buscadas igual, frente a nulos markov."""
    lang, (h, a, term), seed = arg
    O.guard()
    rng = np.random.default_rng(seed)
    punt = PUNT(lang)
    molde = a_glifos(COLS()["f67r2_rueda"], False, False)
    nr, hf = HORARIOS[h]
    pool = [w for w in punt.pool if len(w) >= 3]
    pal = []
    for r in molde:
        n = len(r[0])
        c = [w for w in pool if len(w) == n] or pool
        pal.append(str(c[rng.integers(len(c))]))
    simb = {}
    def glifo(r, L):
        k = (r if a == "libre" else 0, L)
        if k not in simb:
            simb[k] = [f"g{len(simb)}_{j}" for j in range(1 + (rng.random() < 0.3))]
        return simb[k][rng.integers(len(simb[k]))]
    s = [0] + [int(x) for x in rng.integers(1, 24, nr - 1)]
    rot = []
    for w_i, w in enumerate(pal):
        ws = w
        tfin = None
        if term:
            for x in punt.term:
                if ws.endswith(x) and len(ws) > len(x) + 1:
                    tfin, ws = x, ws[:-len(x)]
                    break
        n = len(ws) + (1 if tfin else 0)
        g = []
        for j, L in enumerate(ws):
            r = hf(j, n, w_i)
            base = AL.index(L) if a == "libre" else (AL.index(L) - s[r]) % 24
            g.append(glifo(r, base))
        if tfin:
            g.append(f"T_{tfin}")
        rot.append([tuple(g)])
    real = Problema(rot, h, a, term, punt).mejor(rng)
    mk = MK()
    xs = [Problema(mk.coleccion(molde, np.random.default_rng(seed * 1000 + i)), h, a, term, punt).mejor(rng) for i in range(NNUL)]
    nul, nex = np.array([x[0] for x in xs]), np.array([x[3] for x in xs])
    p = (1 + (nul >= real[0]).sum()) / (len(nul) + 1)
    pex = (1 + (nex >= real[3]).sum()) / (len(nex) + 1)
    return f"CP {lang} {h}/{a}{'+term' if term else ''} semilla {seed}: {real[0]:.1f} de {len(rot)} (nulos {nul.mean():.1f} ± {nul.std():.1f}, máx {nul.max():.1f}) " \
           f"p {p:.3f} · exactas {real[3]} (nulos {nex.mean():.1f}) p {pex:.3f} {'RECUPERADO' if min(p, pex) <= 0.05 else 'no'} | {' '.join(pal[:7])} -> {' '.join(real[2][:7])}"


_C = {}
def PUNT(lang):
    if ("p", lang) not in _C:
        _C[("p", lang)] = Punt(lang)
    return _C[("p", lang)]


def COLS():
    if "c" not in _C:
        _C["c"] = colecciones()
    return _C["c"]


def MK():
    if "m" not in _C:
        _C["m"] = Markov()
    return _C["m"]


def main():
    modo = sys.argv[1] if len(sys.argv) > 1 else "real"
    langs = os.environ.get("LANGS", "la,la_rit,it,osp_xv,vec,ca,osp_med").split(",")
    npr = int(os.environ.get("NPROC", "2"))
    if modo == "cp":
        sel = os.environ.get("ESQ")
        esq = [e for e in esquemas() if not sel or f"{e[0]}/{e[1]}/{int(e[2])}" in sel.split(",")]
        tareas = [(l, e, s) for l in langs for e in esq for s in range(1, 1 + int(os.environ.get("SEM", "2")))]
        with Pool(npr) as pool:
            for r in pool.imap_unordered(t_cp, tareas):
                print(r, flush=True)
        return
    cols = os.environ.get("COLS", "f67r2_rueda").split(",")
    JL = ROOT / f"results/anillos_rotulos{os.environ.get('TAG', '')}.jsonl"
    hechos = set()
    if JL.exists():
        for x in open(JL):
            r = json.loads(x)
            hechos.add((r["lang"], r["col"], r["quita"], r["se"], r["horario"], r["anillo"], r["term"]))
    tareas = [(l, c, q, rv, e, 7 + i) for i, (l, c, q, rv, e) in enumerate(
        (l, c, q, rv, e) for c in cols for l in langs for q in (False, True) for rv in (False, True) for e in esquemas())
        if (l, c, q, "rev" if rv else "fwd", *e) not in hechos]
    print(f"{len(hechos)} hechos, {len(tareas)} por hacer", flush=True)
    with Pool(npr) as pool:
        for r in pool.imap_unordered(t_real, tareas):
            if not r:
                continue
            with open(JL, "a") as f:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
            print(f"{r['lang']:7s} {r['col']:12s} {'sin' if r['quita'] else 'con'} {r['se']} {r['horario']:11s} {r['anillo']:5s} {'term' if r['term'] else '    '}: "
                  f"{r['sc']:.1f}/{r['n']} (nulos {r['nulo']} ± {r['desv']}, máx {r['nmax']}) p {r['p']:.3f} · exactas {r['exactas']} (nulos {r['nulo_ex']}) p {r['p_ex']:.3f} giros {r['giros']} {r['seg']}s | {' '.join(r['lecturas'])}", flush=True)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "uno":       # prueba de velocidad: uno <lang> <horario> <anillo> <term 0/1>
        punt = Punt(sys.argv[2]); rot = a_glifos(colecciones()["f67r2_rueda"], False, False)
        t0 = time.time()
        pr = Problema(rot, sys.argv[3], sys.argv[4], sys.argv[5] == "1", punt)
        print(pr.mejor(np.random.default_rng(1)), f"{time.time() - t0:.1f}s")
        t0 = time.time(); print(Problema(Markov().coleccion(rot, np.random.default_rng(5)), sys.argv[3], sys.argv[4], sys.argv[5] == "1", punt).mejor(
            np.random.default_rng(2))[0], f"nulo {time.time() - t0:.1f}s")
    else:
        main()
