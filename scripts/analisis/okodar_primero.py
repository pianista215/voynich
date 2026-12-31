"""E128k · ¿okodar = "primero / comienzo / principio / oriente / uno"? (usuario 2026-12-30: "Si usamos primero o comienzo o como se diga en todos los
idiomas para esa palabra que se repite en ambas ruedas, ¿sale algo potable?" y "aquí no estamos intentando adivinar el cifrado, estamos intentando adivinar
si una palabra significa X y de ahí sacar el cifrado… revisa esto bien… para no perder posibles resultados buenos").

Método (cuna o "crib"): suponer okodar = W en la lengua L. Para CADA FAMILIA de cifrado, se enumeran TODAS las claves parciales con las que los glifos de
okodar se leen W; con cada clave se leen todas las palabras del manuscrito (texto y rótulos) hechas solo con unidades de esa clave (ar, or, dar, okar, kar,
dor, okor…) y se cuentan los tokens que salen palabra de L (≥ 2 letras). Se queda la mejor clave. Nulo: 200 palabras al azar de L con la MISMA longitud que
W que TAMBIÉN encajan en okodar con esa familia, mismo proceso (también se quedan con su mejor clave) → p = (1 + nº con tanto o más) / (n + 1).

Familias (lo que una palabra conocida PUEDE haber sufrido al cifrarse):
  sustitucion   glifo → letra o nulo (≤ 2 nulos); homófonos permitidos (dos glifos pueden dar la misma letra)
  verbosa       además DOS glifos seguidos → 1 letra (≤ 2) y glifo → 2 letras (≤ 2) (decisión 17: segmentación dudosa)
  posicional    la clave depende de si el glifo está al principio, en medio o al final de la palabra (o sola): las dos o de okodar pueden
                ser letras distintas (es lo que pasa con la estructura rígida de las palabras del Voynich)
  posic_verbosa posicional + verbosa
  abreviada     W abreviada al cifrarla (faltan letras, siempre se escribe la primera; suspensión o contracción, como los copistas);
                al leer el resto, cuenta también la palabra abreviada (prefijo de ≥ 3 letras o le faltan 1-2 letras de dentro)
  anagrama      letras desordenadas dentro de la palabra (bolsa de letras), clave de sustitución con nulos
Cada una en los dos sentidos (palabra escrita al revés: se invierten los glifos de okodar y de todas las palabras; anagrama no lo necesita) y con y sin la
letra alta inicial de párrafo (decisión 16). Glyph y eva coinciden en estos glifos (o k d a r).
Control positivo por familia (`control`): texto conocido cifrado CON ESA FAMILIA (latín e italiano, 3 semillas), okodar sintética = palabra del texto.
Uso: nice -n 10 .venv/bin/python scripts/analisis/okodar_primero.py [control] -> results/okodar_primero{_control}.md
"""
import json
import sys
import time
import zlib
from collections import Counter
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from voynich import ocultos as oc  # noqa: E402
from voynich.gpu.safety import CpuGuard  # noqa: E402
from voynich.langmodel import normalize_words  # noqa: E402
from voynich.search import pages  # noqa: E402
from voynich.tokenize import tokenize  # noqa: E402

NNULO = 200
FAM = {   # nulos, parejas de glifos → letra, glifo → 2 letras, posicional, abreviada
    "sustitucion": dict(nul=2, par=0, dos=0, pos=False, abr=False),
    "verbosa": dict(nul=2, par=2, dos=2, pos=False, abr=False),
    "posicional": dict(nul=2, par=0, dos=0, pos=True, abr=False),
    "posic_verbosa": dict(nul=2, par=2, dos=2, pos=True, abr=False),
    "abreviada": dict(nul=1, par=0, dos=0, pos=False, abr=True),
    "anagrama": dict(nul=2, par=0, dos=0, pos=False, abr=False, bolsa=True),
    # Añadidas 2026-12-31 (usuario: "analiza si hay alguna transposición o idea que convierta okodar en inicio y que no estemos teniendo en cuenta"):
    # SILÁBICA: unidades de 1-2 glifos → 1-3 letras (cifra de sílabas / verbosa generalizada: ok→"in", dar→"cio"…).
    "silabica": dict(nul=1, par=4, dos=4, sil=3, pos=False, abr=False),
    # PROGRESIVA: César progresivo DENTRO de la palabra (letra i = base[glifo] + K·i, K = 1..23; K = 0 es la sustitución): las dos o y la a pueden
    # ser letras distintas sin homófonos.
    "progresiva": dict(nul=0, par=0, dos=0, pos=False, abr=False, prog=True),
}

import os  # noqa: E402
GRUPO = os.environ.get("GRUPO", "comienzo")   # comienzo | llave (llave, arranque, inicio…) | fin (fin, final, último, cénit, occidente…)
# CUNA: la lectura de okodar que se prueba (decisión 17, glifos mal leídos): okodar (ZL), okadar (Takahashi, cara de f67r2), okodas (Takahashi, centro),
# ykodar (Rosa ×2 y f90r1), okodor (confusión a/o: inicio sin homófonos), otodar (confusión k/t). FAMS: familias a probar (por defecto todas).
CUNA = os.environ.get("CUNA", "okodar")
FAMS = [f for f in os.environ.get("FAMS", ",".join(FAM)).split(",") if f]
SUF = ("" if GRUPO == "comienzo" else "_" + GRUPO) + ("" if CUNA == "okodar" else "_" + CUNA) + os.environ.get("TAG", "")

# Grafías aproximadas de la época (sin fuente para cada una). "oriente" porque en un círculo astronómico el comienzo suele ser el este; "uno" porque primero = 1.
CAND = {
    "la": "primus prima primum primo principium principio initium origo caput exordium oriens ortus incipit unus una",
    "la_rit": "primus prima principium initium incipit unus",
    "it": "primo prima principio cominciamento comincia capo oriente leuante uno",
    "vec": "primo prima prinzipio principio cao leuante uno",
    "fr": "premier premiere primier commencement commence chief orient un",
    "pcd": "premier premiers commenchement kief orient un",
    "oc": "premier primier comensamen comenssa cap orien un",
    "ca": "primer primera comensament comença cap orient lleuant u un",
    "osp_med": "primero primera primer comienço comiença principio cabo oriente uno",
    "osp_xv": "primero primera primer comienço comiença principio cabo oriente leuante uno",
    "gp": "primeiro primeira começo começa cabo oriente un",
    "gl_pt_xv": "primeiro primeira começo começa começamento cabo oriente hum",
    "enm": "first firste furst bigynnyng begynnyng bigynneth heed est oon",
    "gmh": "erst erste ersten anegenge anvanc anfang beginne ursprunc osten ein",
    "fnhd": "erst erste ersten anfang anbegin anheben ursprung osten ein",
    "gml": "erste ersten anbeginne begin osten en",
    "dum": "eerst eerste beghin beghinsel ierst oost een",
    "nl_xv": "eerst eerste begin beghinsel oost een",
    "cs_old": "prwni prwy pocziatek poczatek wychod jeden",
}
# Usuario 2026-12-30: "si no sale nada (en todos los idiomas) prueba también: llave comienzo inicio primero arranque. Y si no sale nada asumamos lo
# contrario: fin final último cénit etc"
LLAVE = {
    "la": "clauis clauem claues initio inicio initia inicia initium inicium incipit exordium primus principium",
    "la_rit": "clauis clauem initio inicio initia initium incipit primus",
    "it": "chiaue chiaui inizio inicio cominciamento comincia principio primo mossa",
    "vec": "chiaue inizio inicio prinzipio primo",
    "fr": "clef clef clez commencement commence debut premier primier",
    "pcd": "clef clef commenchement commenche premier",
    "oc": "clau claus comensamen comenssa comensar premier",
    "ca": "clau claus comensament comença començar inici inicio primer",
    "osp_med": "llaue llaues claue comienço comiença inicio principio primero arranque",
    "osp_xv": "llaue llaues comienço comiença inicio principio primero arranque",
    "gp": "chaue chaues começo começa inicio primeiro",
    "gl_pt_xv": "chaue chaues começo começa começamento inicio primeiro",
    "enm": "keye key kay bigynnyng bigynne first",
    "gmh": "sluzzel slussel anevanc anegenge beginne erste",
    "fnhd": "schlussel schlüssel anfang anheben beginnen erste",
    "gml": "slotel slutel anbegin begin erste",
    "dum": "slotel sleutel beghin beghinne eerste",
    "nl_xv": "slotel sleutel begin beghinne eerste",
    "cs_old": "klicz kljucz pocziatek poczatek zaczatek prwni",
}
FIN = {
    "la": "finis finem fine ultimus ultima ultimum extremus postremus terminus occidens occasus zenith zenit summum consummatum explicit",
    "la_rit": "finis finem ultimus terminus explicit amen",
    "it": "fine fino finale ultimo ultima estremo termine ponente occidente zenit",
    "vec": "fin fine ultimo ultima ponente zenit",
    "fr": "fin final finable derrain derrenier dernier darrenier terme occident couchant zenith",
    "pcd": "fin dererain darrain terme occident",
    "oc": "fin fi darrier derrier ultim terme ponen occident",
    "ca": "fi fin final darrer derrer ultim terme ponent occident zenit",
    "osp_med": "fin final postrero postrimero ultimo cabo termino occidente poniente zenit cenit",
    "osp_xv": "fin final postrero postrimero ultimo cabo termino occidente poniente zenit cenit",
    "gp": "fin fim cabo derradeiro postremeiro termo ocidente",
    "gl_pt_xv": "fin fim cabo derradeiro postremeiro derradeira termo ocidente",
    "enm": "ende end laste last fynal terme west occident zenith",
    "gmh": "ende jungeste lest leste letste zil west abent",
    "fnhd": "ende end letst letzt zil west abend zenit",
    "gml": "ende leste lateste west",
    "dum": "ende einde leste lest laetste west",
    "nl_xv": "einde ende leste laetste west",
    "cs_old": "konec skonanie posledni poslednie zapad",
}
if GRUPO == "llave":
    CAND = LLAVE
elif GRUPO == "fin":
    CAND = FIN

NSEN = 4


def senuelos(lang):
    """Control de sesgo (2026-12-30): por cada candidata de los tres grupos, NSEN palabras de la misma longitud y frecuencia parecida en el corpus que NO
    significan nada de eso. Las candidatas son palabras frecuentes (letras y trozos frecuentes) y el nulo son palabras al azar: si los señuelos también
    salen con p baja más de lo esperado, el exceso de las candidatas es sesgo y no señal."""
    cnt = Counter((ROOT / f"data/lang/{lang}/corpus.txt").read_text().split())
    todas = set()
    for d in (CAND, LLAVE, FIN):
        todas |= set(normalize_words(d.get(lang, "")))
    rango = {w: i for i, (w, _) in enumerate(cnt.most_common())}
    out = []
    for w in sorted(todas):
        r = rango.get(w, len(rango))
        pool = sorted((abs(rango[x] - r), x) for x in rango if len(x) == len(w) and x not in todas and cnt[x] >= 5)
        out += [x for _, x in pool[:NSEN]]
    return list(dict.fromkeys(out))


def guard():
    return CpuGuard(yaml.safe_load((ROOT / "config/search.yaml").read_text()).get("cpu_safety"), aux=True)


AL = "".join(__import__("voynich.langmodel", fromlist=["ALPHABET"]).ALPHABET)


def clase(i, k, n):
    """Posición de una unidad de k glifos que empieza en i dentro de una palabra de n glifos."""
    return "sol" if k == n else "ini" if i == 0 else "fin" if i + k == n else "med"


# ------------------------------------------------------------------ léxico
class Lex:
    def __init__(self, palabras_cnt: Counter):
        self.lex = {w for w, k in palabras_cnt.items() if k >= 2 and len(w) >= 2}
        self.bolsa = {"".join(sorted(w)) for w in self.lex}
        self.pool = [w for w, k in palabras_cnt.items() if k >= 5 and 2 <= len(w) <= 12]
        ab = set()
        for w, k in palabras_cnt.items():
            if k >= 5 and 4 <= len(w) <= 12:
                ab.update(w[:m] for m in range(3, len(w)))                          # suspensión
                for a in range(1, len(w) - 1):                                       # contracción: faltan 1-2 de dentro
                    ab.add(w[:a] + w[a + 1:])
                    for b in range(a + 1, len(w) - 1):
                        ab.add(w[:a] + w[a + 1:b] + w[b + 1:])
        self.abr = ab | self.lex

    def es(self, s, fam):
        if len(s) < 2:
            return False
        if FAM[fam].get("bolsa"):
            return "".join(sorted(s)) in self.bolsa
        return s in (self.abr if FAM[fam]["abr"] else self.lex)


def lexico(lang):
    return Lex(Counter((ROOT / f"data/lang/{lang}/corpus.txt").read_text().split()))


# ------------------------------------------------------------------ texto del Voynich
def vocab_voynich(quita):
    """Tokens de palabra del texto (párrafos) y de los rótulos, en glifos; con quita=True sin la letra alta inicial de párrafo."""
    c = Counter()
    for pg in oc.texto("X"):
        for par in pg:
            for i, ln in enumerate(par):
                for j, w in enumerate(ln):
                    if "?" in w:
                        continue
                    g = tuple(tokenize(w, "glyph"))
                    if quita and i == 0 and j == 0 and g and g[0] in "ptkf":
                        g = g[1:]
                    if g:
                        c[g] += 1
    for f, p in pages().items():
        if f.startswith("C_"):
            continue
        for t, l in p.items:
            if t == "L" and "?" not in l:
                for w in l.replace(",", ".").split("."):
                    if w:
                        c[tuple(tokenize(w, "glyph"))] += 1
    return c


# ------------------------------------------------------------------ claves que leen g0 como w
def claves(g0, w, fam):
    P = FAM[fam]
    out = set()
    if P.get("bolsa"):   # anagrama: cada glifo distinto → letra o nulo; la bolsa de letras resultante = la de w
        mult = Counter(g0); us = list(mult)
        def rb(k, resto, K, nn):
            if k == len(us):
                if not +resto:
                    out.add(tuple(sorted(K.items())))
                return
            u, m = us[k], mult[us[k]]
            if nn < P["nul"]:
                rb(k + 1, resto, {**K, ((u,), None): ""}, nn + 1)
            for ch in [c for c in resto if resto[c] >= m]:
                r2 = resto.copy(); r2[ch] -= m
                rb(k + 1, r2, {**K, ((u,), None): ch}, nn)
        rb(0, Counter(w), {}, 0)
        return out
    n = len(g0)
    if P.get("prog"):
        if len(w) != n or any(ch not in AL for ch in w):
            return out
        for k in range(1, 24):
            K = {}
            for i, (g, ch) in enumerate(zip(g0, w)):
                b = AL[(AL.index(ch) - k * i) % 24]
                if K.setdefault(((g,), None), b) != b:
                    break
            else:
                K[(("#K",), None)] = str(k)
                out.add(tuple(sorted(K.items())))
        return out
    maxl1 = P.get("sil") or (2 if P["dos"] else 1)
    maxl2 = P.get("sil") or 1

    def rec(i, j, K, nn, npar, ndos):
        if i == n:
            if j == len(w) or (P["abr"] and j >= 1):
                out.add(tuple(sorted(K.items())))
            return
        if P["abr"] and 1 <= j < len(w):          # abreviada: se salta una letra de w (nunca la primera)
            rec(i, j + 1, K, nn, npar, ndos)
        for k in ((1, 2) if P["par"] else (1,)):
            if i + k > n:
                continue
            u = (tuple(g0[i:i + k]), clase(i, k, n) if P["pos"] else None)
            if k == 2 and u not in K and npar >= P["par"]:
                continue
            if u in K:
                sal = [K[u]] if w.startswith(K[u], j) else []
            else:
                sal = [w[j:j + 1]] if j < len(w) else []
                if k == 1 and nn < P["nul"]:
                    sal.append("")
                if ndos < P["dos"]:
                    sal += [w[j:j + L] for L in range(2, (maxl1 if k == 1 else maxl2) + 1) if j + L <= len(w)]
            for s in sal:
                nuevo = u not in K
                rec(i + k, j + len(s), {**K, u: s} if nuevo else K, nn + (nuevo and s == ""), npar + (nuevo and k == 2),
                    ndos + (nuevo and len(s) >= 2))
    rec(0, 0, {}, 0, 0, 0)
    return out


def lecturas(v, K, pos):
    """Lecturas posibles de v con la clave K ({(glifos, clase|None): salida}); vacío si no se puede leer entera."""
    n = len(v)
    if (("#K",), None) in K:                     # progresiva
        k = int(K[(("#K",), None)])
        try:
            return {"".join(AL[(AL.index(K[((g,), None)]) + k * i) % 24] for i, g in enumerate(v))}
        except KeyError:
            return set()
    memo = {}

    def r(i):
        if i == n:
            return {""}
        if i in memo:
            return memo[i]
        res = set()
        for k in (1, 2):
            if i + k > n:
                continue
            u = (tuple(v[i:i + k]), clase(i, k, n) if pos else None)
            if u in K:
                for t in r(i + k):
                    res.add(K[u] + t)
                    if len(res) > 32:
                        break
        memo[i] = res
        return res
    return r(0)


def puntua(g0, w, fam, voc, lx):
    """Mejor (tokens leídos como palabra, tipos, clave, ejemplos) entre todas las claves de g0 → w. voc ya filtrado a glifos de g0."""
    best = (0, 0, None, [])
    pos = FAM[fam]["pos"]
    for Kt in claves(g0, w, fam):
        K = dict(Kt)
        tok = tip = 0; ej = []
        for v, c in voc.items():
            if v == g0:
                continue
            ls = [s for s in lecturas(v, K, pos) if lx.es(s, fam)]
            if ls:
                tok += c; tip += 1; ej.append((c, "".join(v), ls[0]))
        if tok > best[0] or best[2] is None:
            best = (tok, tip, Kt, sorted(ej, reverse=True)[:6])
    return best


def nulos_de(pool, n, seed, g0=None, fam=None):
    """NNULO palabras al azar de la misma longitud (±1-2 si faltan) que TAMBIÉN encajan en g0 con la familia (corregido 2026-12-30: antes las que no
    encajaban contaban como 0 y cualquier candidata que encajara parecía buena)."""
    rng = np.random.default_rng(seed)
    for d in (0, 1, 2):
        cand = [w for w in pool if abs(len(w) - n) <= d]
        rng.shuffle(cand)
        if g0 is not None:
            ok = []
            for w in cand:
                if claves(g0, w, fam):
                    ok.append(w)
                    if len(ok) >= NNULO:
                        break
            cand = ok
        if len(cand) >= NNULO or d == 2:
            return cand[:NNULO]


def prueba(g0, cands, fam, voc, lx, semilla, g=None):
    """-> [(w, tok, tipos, clave, ejemplos, media nulo, desv., p)] con nulos de la misma longitud que cada candidata."""
    voc = {v: c for v, c in voc.items() if set(v) <= set(g0)}
    cache, filas = {}, []
    for w in cands:
        if len(w) not in cache:
            t = time.time()
            nl = nulos_de(lx.pool, len(w), semilla * 31 + len(w), g0, fam)
            cache[len(w)] = np.array([puntua(g0, x, fam, voc, lx)[0] for x in nl]) if nl else np.zeros(0)
            if g:
                g.after_launch(time.time() - t, lambda: False)
        nul = cache[len(w)]
        tok, tip, K, ej = puntua(g0, w, fam, voc, lx)
        filas.append((w, tok, tip, K, ej, float(nul.mean()) if len(nul) else 0.0, float(nul.std()) if len(nul) else 0.0,
                      float((1 + (nul >= tok).sum()) / (len(nul) + 1)) if K and len(nul) else 1.0, len(nul)))
    return filas


# ------------------------------------------------------------------ control positivo
def cifra_control(trozo, fam, r):
    """Cifra las palabras de `trozo` con la familia `fam` -> función palabra → tupla de símbolos (la misma palabra siempre igual)."""
    letras = sorted({ch for w in trozo for ch in w})
    simb = [f"g{i}" for i in range(200)]; r.shuffle(simb)
    base = {ch: (simb[i],) for i, ch in enumerate(letras)}
    if fam in ("verbosa", "posic_verbosa"):
        for k, ch in enumerate(r.choice(letras, 3, replace=False)):
            base[ch] = (simb[60 + 2 * k], simb[61 + 2 * k])
    if fam == "silabica":                       # 6 bigramas frecuentes → 1 símbolo; 3 letras → 2 símbolos
        big = Counter(w[i:i + 2] for w in trozo for i in range(len(w) - 1))
        silab = {b: (simb[150 + i],) for i, (b, _) in enumerate(big.most_common(6))}
        for k, ch in enumerate(r.choice(letras, 3, replace=False)):
            base[ch] = (simb[60 + 2 * k], simb[61 + 2 * k])
    kprog = int(r.integers(1, 24))
    inv = {AL[i]: (simb[170 + i],) for i in range(24)}     # progresiva: símbolo de la letra base
    porpos = {c: {ch: (simb[100 + 25 * j + i],) for i, ch in enumerate(letras)} for j, c in enumerate(("ini", "med", "fin", "sol"))}
    cache = {}

    def enc(w):
        if w in cache:
            return cache[w]
        x = w
        if fam == "abreviada" and len(w) >= 5:          # faltan 1-3 letras de dentro (siempre las mismas para esa palabra)
            rr = np.random.default_rng(zlib.crc32(w.encode()))
            quita = set(rr.choice(range(1, len(w) - 1), int(rr.integers(1, 4)), replace=False))
            x = "".join(c for i, c in enumerate(w) if i not in quita)
        if fam == "anagrama":
            rr = np.random.default_rng(zlib.crc32(w.encode()))
            x = "".join(rr.permutation(list(w)))
        if fam == "silabica":
            out, i = [], 0
            while i < len(x):
                if x[i:i + 2] in silab:
                    out += list(silab[x[i:i + 2]]); i += 2
                else:
                    out += list(base[x[i]]); i += 1
            cache[w] = tuple(out)
        elif fam == "progresiva":
            cache[w] = tuple(inv[AL[(AL.index(ch) - kprog * i) % 24]][0] for i, ch in enumerate(x))
        elif fam.startswith("posic"):
            out = []
            for i, ch in enumerate(x):
                c = clase(i, 1, len(x))
                out += list(base[ch]) if fam == "posic_verbosa" and len(base[ch]) == 2 else list(porpos[c][ch])
            cache[w] = tuple(out)
        else:
            cache[w] = tuple(s for ch in x for s in base[ch])
        return cache[w]
    return enc


def t_control(arg):
    lang, fam, s, sentido = arg
    g = guard()
    txt = (ROOT / f"data/lang/{lang}/corpus.txt").read_text().split()
    r = np.random.default_rng([s, len(fam), len(lang), sentido == "rev"])
    ini = int(r.integers(0, len(txt) - 40000)); trozo = txt[ini:ini + 37000]
    lx = Lex(Counter(txt[:ini] + txt[ini + 37000:]))     # el léxico NO incluye el trozo cifrado
    enc = cifra_control(trozo, fam, r)
    cnt = Counter(trozo)
    elig = [w for w, k in cnt.items() if 5 <= len(w) <= 7 and k >= 3 and w in lx.lex]
    w0 = elig[int(r.integers(len(elig)))]
    voc = Counter()
    for w, k in cnt.items():
        e = enc(w)
        voc[e[::-1] if sentido == "rev" else e] += k
    g0 = enc(w0)[::-1] if sentido == "rev" else enc(w0)
    # la prueba invierte la okodar y el vocabulario para leer "al revés": aquí se cifra al revés y la prueba lo deshace
    g0p = g0[::-1] if sentido == "rev" else g0
    vocp = Counter({v[::-1] if sentido == "rev" else v: k for v, k in voc.items()})
    (w, tok, tip, K, ej, m, sd, p, nn), = prueba(g0p, [w0], fam, vocp, lx, s, g)
    return lang, fam, s, sentido, w0, len(g0), tok, m, sd, p, nn


def control():
    tareas = [(lang, fam, s, se) for fam in FAMS for lang in ("la", "it") for s in range(3) for se in (("fwd", "rev") if fam == "sustitucion" else ("fwd",))]
    o = ["# E128k · Control positivo de «okodar = primero», por familia de cifrado", "",
         "Texto conocido (~37 000 palabras) cifrado con la familia; la okodar sintética es una palabra de 5-7 letras del texto (frecuencia ≥ 3); léxico SIN el "
         "trozo cifrado. Misma prueba que la real (200 palabras al azar de la misma longitud que TAMBIÉN encajan). `rev`: palabras escritas al revés.", "",
         "| familia | lengua | semilla | sentido | palabra | glifos | leídos | nulo | p |", "|---|---|---|---|---|---|---|---|---|"]
    with Pool(3) as pool:
        for lang, fam, s, se, w0, ng, tok, m, sd, p, nn in pool.imap(t_control, tareas):
            o.append(f"| {fam} | {lang} | {s} | {se} | {w0} | {ng} | {tok} | {m:.0f} ± {sd:.0f} (n={nn}) | {p:.3f} |"); print(o[-1], flush=True)
    (ROOT / f"results/okodar_primero_control{os.environ.get('TAG', '')}.md").write_text("\n".join(o) + "\n")


# ------------------------------------------------------------------ prueba real
def t_real(arg):
    lang, quita = arg
    g = guard()
    lx = lexico(lang)
    voc = vocab_voynich(quita)
    cands = senuelos(lang) if GRUPO == "senuelo" else list(dict.fromkeys(normalize_words(CAND[lang])))
    g0 = tuple(tokenize(CUNA, "glyph"))
    res = []
    for fam in FAMS:
        for se in (("fwd",) if FAM[fam].get("bolsa") else ("fwd", "rev")):
            gg = g0[::-1] if se == "rev" else g0
            vv = Counter({(v[::-1] if se == "rev" else v): c for v, c in voc.items()})
            for w, tok, tip, K, ej, m, sd, p, nn in prueba(gg, cands, fam, vv, lx, sum(map(ord, lang + fam + se)) + quita, g):
                res.append((p, lang, w, fam, se, "quitada" if quita else "puesta", tok, tip, m, sd, K, ej, nn))
    return res


def main():
    tareas = [(lang, q) for lang in CAND for q in (False, True)]
    res = []
    with Pool(3) as pool:
        for r in pool.imap_unordered(t_real, tareas):
            res += r
            print(f"{r[0][1]} alta {r[0][5]}: {len(r)} pruebas, mejor p {min(x[0] for x in r):.3f}", flush=True)
    o = [f"# E128k · ¿{CUNA} = {dict(comienzo='«primero / comienzo / principio / oriente / uno»', senuelo='señuelos (control de sesgo: palabras de igual longitud y frecuencia que las candidatas, sin ese significado)', llave='«llave / comienzo / inicio / primero / arranque»', fin='«fin / final / último / cénit / occidente»')[GRUPO]}? (cuna en todas las familias de cifrado)", "",
         "Clave parcial fijada por okodar = palabra (todas las claves posibles de cada familia); se leen todas las palabras del manuscrito hechas solo con "
         "esos glifos y se cuentan los tokens que salen palabra de la lengua (≥ 2 letras). p frente a 200 palabras al azar de la misma lengua y longitud que también encajan en okodar, "
         "tratadas igual. Familias y controles: ver el script y `results/okodar_primero_control.md`.", ""]
    o += ["| familia | pruebas | encajan | p ≤ 0,05 | por azar | p ≤ 0,01 | por azar |", "|---|---|---|---|---|---|---|"]
    for fam in FAMS:
        ps = np.array([r[0] for r in res if r[3] == fam]); enc = sum(1 for r in res if r[3] == fam and r[10])
        o.append(f"| {fam} | {len(ps)} | {enc} | {(ps <= 0.05).sum()} | {0.05 * enc:.1f} | {(ps <= 0.01).sum()} | {0.01 * enc:.1f} |")
    o += ["", "(«por azar» sobre las que encajan: una palabra que no se puede leer en okodar con esa familia da p = 1.)", "",
          "| familia | sentido | lengua | palabra | letra alta | tokens leídos | tipos | nulo | p | clave | ejemplos (veces, glifos → lectura) |",
          "|---|---|---|---|---|---|---|---|---|---|---|"]
    for p, lang, w, fam, se, q, tok, tip, m, sd, K, ej, nn in sorted(res, key=lambda r: (r[0], -r[6]))[:80]:
        kk = " ".join(f"{''.join(u)}{'' if c is None else '_' + c}→{s or '∅'}" for (u, c), s in K) if K else "no encaja"
        o.append(f"| {fam} | {se} | {lang} | {w} | {q} | {tok} | {tip} | {m:.0f} ± {sd:.0f} (n={nn}) | {p:.3f} | {kk} | "
                 + ", ".join(f"{c}× {v}→{s}" for c, v, s in ej) + " |")
    (ROOT / f"results/okodar_primero{SUF}.md").write_text("\n".join(o) + "\n")
    json.dump([r[:10] for r in res], open(ROOT / f"results/okodar_primero{SUF}.json", "w"), indent=0)


if __name__ == "__main__":
    control() if sys.argv[1:] == ["control"] else main()
