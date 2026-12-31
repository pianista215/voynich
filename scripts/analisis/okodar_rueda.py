"""E128m · Con okodar = W (clave de E128k), ¿los OTROS 18 rótulos de la rueda de f67r2 salen palabras? (usuario 2026-12-30: "si en esas
sustituciones el resto de la ruleta infiere palabras reales o no").

La clave de W fija o/k/d/a/r. Los demás glifos de los rótulos quedan LIBRES: recocido sobre su letra (o nulo; homófonos permitidos, como en
la familia) que maximiza cuántos de los 18 rótulos (12 caras + 8 del centro, menos los dos okodar) se leen como palabra de la lengua
(exacta = 1, a una letra de distancia = 0,5; la abreviada admite suspensiones/contracciones como en E128k). Lo mismo para 200 señuelos
(palabras de la misma longitud que también encajan en okodar con esa familia; con varias claves posibles, la mejor). p = (1 + señuelos ≥) / 201.
Con y sin la letra alta inicial del rótulo (galgo p/t/k/f y sus pedestales al principio).
"""
import json
import re
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/analisis"))
import okodar_primero as O  # noqa: E402
import rueda as R  # noqa: E402
from okodar_crece import CANDS  # noqa: E402
from voynich import langmodel  # noqa: E402
from voynich.tokenize import tokenize  # noqa: E402

LET = list(langmodel.ALPHABET) + [""]
ALTA = {"p", "t", "k", "f", "cph", "cth", "ckh", "cfh"}
PASOS = 6000
REIN = 4          # reinicios del recocido por clave


# Lecturas alternativas de los rótulos (decisión 17; usuario 2026-12-31: "puede que haya otros glifos mal transcritos"): Takahashi (IT2a) y las
# alternativas [a:b] de ZL. okodar se queda como está (el usuario lo lee claro en la foto). Cada rótulo puntúa con su MEJOR variante.
VARIANTES = {"dchdar": ["dchodar"], "ytchodly": ["ytchodyy"], "soear": ["soeor"], "oepchod": ["oepchol"]}


def rotulos(quita, se):
    """-> lista de rótulos; cada uno, lista de variantes (tuplas de glifos)."""
    c, z = R.rueda()
    out = []
    for w in c + z:
        w = w.replace(".", "").replace(",", "")
        if w == "okodar":
            continue
        vs = []
        for x in [w] + VARIANTES.get(w, []):
            g = list(tokenize(x, "glyph"))
            if quita and g and g[0] in ALTA:
                g = g[1:]
            vs.append(tuple(g[::-1] if se == "rev" else g))
        out.append(vs)
    return out


class Tol:
    def __init__(self, lx, fam):
        self.lx, self.fam = lx, fam
        base = lx.abr if O.FAM[fam]["abr"] else lx.lex
        self.d1 = set()
        for w in base:
            if len(w) >= 3:
                self.d1.update(w[:i] + w[i + 1:] for i in range(len(w)))
        self.base = base

    def val(self, s):
        if len(s) < 2:
            return 0.0
        if s in self.base:
            return 1.0
        if len(s) >= 3 and (s in self.d1 or any((s[:i] + s[i + 1:]) in self.base or (s[:i] + s[i + 1:]) in self.d1
                                                for i in range(len(s)))):
            return 0.5
        return 0.0


def mejor(rot, fijo, tol, maxnul, rng):
    """Recocido sobre los glifos libres. -> (puntuación, clave completa, lecturas)."""
    libres = sorted({g for r in rot for v in r for g in v} - set(fijo))
    nfijos = sum(1 for v in fijo.values() if v == "")
    key = dict(fijo)
    for g in libres:
        key[g] = LET[rng.integers(24)]

    def sc(k):
        if sum(1 for g in libres if k[g] == "") + nfijos > maxnul:
            return -1.0
        return sum(max(tol.val("".join(k[g] for g in v)) for v in r) for r in rot)
    cur = best = sc(key); bk = dict(key)
    for it in range(PASOS):
        T = 1.0 * (1 - it / PASOS) + 0.02
        g = libres[rng.integers(len(libres))]
        old = key[g]; key[g] = LET[rng.integers(len(LET))]
        s = sc(key)
        if s >= cur or rng.random() < np.exp((s - cur) / T):
            cur = s
            if s > best:
                best, bk = s, dict(key)
        else:
            key[g] = old
    key = bk; cur = best                        # pulido: cada glifo libre a su mejor letra hasta que nada mejore
    mejora = True
    while mejora:
        mejora = False
        for g in libres:
            old = key[g]
            for L in LET:
                key[g] = L
                v = sc(key)
                if v > cur:
                    cur, old, mejora = v, L, True
            key[g] = old
    lee = lambda r: max(("".join(key[g] for g in v) for v in r), key=tol.val)  # noqa: E731
    return cur, dict(key), [lee(r) for r in rot]


def compat(rot, K, base_txt):
    """Prueba laxa, sin adivinar el resto de la clave (usuario 2026-12-30: con solo 5 glifos conocidos salen "medias palabras"): cada glifo
    que la clave no fija es un comodín (una letra cualquiera o nada; puede ser un nulo aún desconocido), independiente en cada rótulo.
    -> cuántos rótulos son compatibles con alguna palabra de la lengua (≥ 2 letras) y cuántas letras fijas pone la clave en ellos."""
    n = 0
    for r in rot:
        for v in r:
            pat = "".join(re.escape(K[g]) if g in K else "[a-z]?" for g in v)
            if any(g in K and K[g] for g in v) and re.search("^" + pat + "$", base_txt, re.M):
                n += 1
                break
    return n


def claves_de(w, fam, se):
    g0 = tuple(tokenize("okodar", "glyph"))
    g0 = g0[::-1] if se == "rev" else g0
    out = []
    for Kt in O.claves(g0, w, fam):
        out.append({u[0]: s for (u, _c), s in Kt})
    return out


def t(arg):
    (lang, w, fam, se), quita = arg
    O.guard()
    lx = O.lexico(lang); tol = Tol(lx, fam)
    rot = rotulos(quita, se)
    rng = np.random.default_rng(5)
    maxnul = O.FAM[fam]["nul"]

    def puntua(word):
        r = [mejor(rot, K, tol, maxnul, rng) for K in claves_de(word, fam, se) for _ in range(REIN)]
        return max(r, key=lambda x: x[0]) if r else None
    base_txt = "\n".join(x for x in tol.base if len(x) >= 2)
    laxa = lambda word: max((compat(rot, K, base_txt) for K in claves_de(word, fam, se)), default=0)  # noqa: E731
    t0 = time.time()
    c = puntua(w)
    g0 = tuple(tokenize("okodar", "glyph")); g0 = g0[::-1] if se == "rev" else g0
    nl = [x for x in O.nulos_de(lx.pool, len(w), 3 + len(w), g0, fam) if x != w]
    sn = [(puntua(x), x) for x in nl]
    vals = np.array([s[0] for s, _ in sn])
    pv = (1 + (vals >= c[0]).sum()) / (len(vals) + 1)
    top = sorted(sn, key=lambda r: -r[0][0])[:3]
    lc, lv = laxa(w), np.array([laxa(x) for x in nl])
    return dict(laxa=lc, laxa_nulo=round(float(lv.mean()), 2), laxa_p=round(float((1 + (lv >= lc).sum()) / (len(lv) + 1)), 3), lang=lang, w=w, fam=fam, se=se, quita=quita, sc=c[0], lecturas=c[2],
                clave={g: v for g, v in c[1].items()}, nulo=round(float(vals.mean()), 2), desv=round(float(vals.std()), 2),
                p=round(float(pv), 3), n=len(vals), mejores_senuelos=[(x, s[0], s[2]) for s, x in top], seg=round(time.time() - t0))


def main():
    tareas = [(c, q) for c in CANDS for q in (True, False)]
    # reanudable (2026-12-31: la cadena murió por falta de memoria con 38/42 hechos): cada resultado a results/okodar_rueda.jsonl;
    # los ya hechos se saltan (también los recuperados del log, con mejores_senuelos vacío)
    JL = ROOT / "results/okodar_rueda.jsonl"
    res = [json.loads(x) for x in open(JL)] if JL.exists() else []
    hechos = {(r["lang"], r["w"], r["fam"], r["se"], r["quita"]) for r in res}
    tareas = [(c, q) for c, q in tareas if (c[0], c[1], c[2], c[3], q) not in hechos]
    print(f"{len(hechos)} hechos, {len(tareas)} por hacer", flush=True)
    with Pool(3) as pool:
        for r in pool.imap_unordered(t, tareas):
            res.append(r)
            with open(JL, "a") as f:
                f.write(json.dumps(r, ensure_ascii=False, default=str) + "\n")
            print(f"{r['lang']:7s} {r['w']:8s} {r['fam']:11s} {r['se']} {'sin' if r['quita'] else 'con'} alta: {r['sc']:.1f} laxa {r['laxa']} (señ. {r['laxa_nulo']}, p {r['laxa_p']}) "
                  f"(señuelos {r['nulo']} ± {r['desv']}) p {r['p']:.3f} {r['seg']}s | {' '.join(r['lecturas'])}", flush=True)
    res.sort(key=lambda r: (r["p"], -r["sc"]))
    json.dump(res, open(ROOT / "results/okodar_rueda.json", "w"), ensure_ascii=False, indent=0)
    o = ["# E128m · Con okodar = W, ¿el resto de la rueda de f67r2 sale palabras?", "",
         "Clave de W fija (E128k); los demás glifos de los 18 rótulos restantes, libres (recocido): puntuación = rótulos que salen palabra "
         "(exacta 1, a una letra 0,5). Frente a 200 señuelos que también encajan en okodar, tratados igual. "
         f"{len(res)} pruebas: p ≤ 0,05 en {sum(r['p'] <= 0.05 for r in res)} (por azar ≈ {0.05 * len(res):.1f}).", "",
         "| lengua | palabra | familia | sentido | letra alta | laxa (comodines) | señuelos | p laxa | puntuación | señuelos | p | lectura de los 18 rótulos (caras, luego centro) | mejores señuelos |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in res:
        o.append(f"| {r['lang']} | {r['w']} | {r['fam']} | {r['se']} | {'quitada' if r['quita'] else 'puesta'} | {r['laxa']} | {r['laxa_nulo']} | {r['laxa_p']:.3f} | {r['sc']:.1f} | "
                 f"{r['nulo']} ± {r['desv']} | {r['p']:.3f} | {' '.join(x or '∅' for x in r['lecturas'])} | "
                 + "; ".join(f"{x} {s:.1f}" for x, s, _ in r["mejores_senuelos"]) + " |")
    (ROOT / "results/okodar_rueda.md").write_text("\n".join(o) + "\n")


def t_cp(arg):
    """Control positivo, igual que la prueba real: 18 palabras al azar de la lengua (largos de los rótulos) cifradas con homófonos (1-2
    símbolos por letra) en las que los glifos o/k/d/a/r son homófonos de las letras que les da la clave VERDADERA de la cuna (los que van a
    nulo se meten al azar en un 10 % de las palabras); okodar = la cuna. Se busca igual que en la rueda, frente a los mismos señuelos
    (nulos_de: 200 palabras que encajan en okodar con la familia). Recuperada si p ≤ 0,05."""
    lang, cuna, fam, seed = arg
    O.guard()
    rng = np.random.default_rng(seed)
    lx = O.lexico(lang); tol = Tol(lx, fam)
    largos = [len(r[0]) for r in rotulos(False, "fwd")]
    pal = [str(rng.choice([w for w in lx.pool if len(w) == n] or lx.pool)) for n in largos]
    Kv = claves_de(cuna, fam, "fwd")[0]
    letras = sorted(set("".join(pal)))
    sim = {l: [f"{l}{j}" for j in range(1 + (rng.random() < 0.4))] for l in letras}
    for g, l in Kv.items():
        if l:
            sim.setdefault(l, []).append(g)
    nulos = [g for g, l in Kv.items() if not l]

    def cif(w):
        x = [sim[l][rng.integers(len(sim[l]))] for l in w]
        for g in nulos:
            if rng.random() < 0.1:
                x.insert(int(rng.integers(len(x) + 1)), g)
        return tuple(x)
    rot = [[cif(w)] for w in pal]

    def puntua(word):
        r = [mejor(rot, K, tol, O.FAM[fam]["nul"], rng) for K in claves_de(word, fam, "fwd") for _ in range(REIN)]
        return max(r, key=lambda x: x[0]) if r else None
    c = puntua(cuna)
    nl = [x for x in O.nulos_de(lx.pool, len(cuna), 3 + len(cuna) + seed, tuple(tokenize("okodar", "glyph")), fam) if x != cuna]
    vals = np.array([puntua(w)[0] for w in nl])
    pv = (1 + (vals >= c[0]).sum()) / (len(vals) + 1)
    return f"CP {lang} {cuna} {fam} semilla {seed}: {c[0]:.1f} de 18 (señuelos n={len(vals)} {vals.mean():.1f} ± {vals.std():.1f}, máx {vals.max():.1f}) " \
           f"p {pv:.3f} {'RECUPERADA' if pv <= 0.05 else 'no'} | {' '.join(pal[:8])} -> {' '.join(c[2][:8])}"


if __name__ == "__main__":
    if sys.argv[1:] == ["cp"]:
        with Pool(3) as pool:
            for r in pool.imap_unordered(t_cp, [(l, c, f, s) for l, c, f in (("it", "inicio", "sustitucion"), ("osp_xv", "llaue", "sustitucion"),
                                                   ("nl_xv", "een", "sustitucion"), ("la", "initio", "abreviada"))
                                                for s in (1, 2, 3)]):
                print(r, flush=True)
    else:
        main()
