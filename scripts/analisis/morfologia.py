"""E96 · ¿Las terminaciones del Voynich son GRAMÁTICA? (idea del usuario, 2026-12-24: "pensar si esas terminaciones podrían tener un sentido
morfológico-sintáctico. Funcionar como verbos. O plurales... compararlo con las terminaciones más comunes de los lenguajes que tenemos").

Mismo método automático para el Voynich y para las 13 lenguas: cada palabra = RAÍZ + TERMINACIÓN (las K terminaciones de 0-4 unidades que más
raíces comparten; una palabra se corta por la terminación más larga cuya raíz aparece con >= 2 terminaciones elegidas).
  1. PARADIGMAS: juegos de terminaciones que admite cada raíz ("firmas": rosa/rosae/rosam). Cuántas firmas repetidas, cuánto cubren las 10
     primeras, y si la raíz aparece también sola (caso del plural: rosa / rosas).
  2. CONCORDANCIA: información mutua entre la terminación de una palabra y la de la siguiente (misma línea), frente a reasignar al azar las
     terminaciones ENTRE las apariciones de la MISMA raíz en la misma posición de línea (conserva la secuencia de raíces, la relación
     raíz-terminación y el efecto de principio/final de línea; solo rompe la dependencia terminación-terminación). También sin parejas de
     la misma raíz (las repeticiones "qokeedy qokeedy" no son gramática).
  3. EMPAREJAR terminaciones con cada lengua: red de qué terminaciones comparten raíces (Jaccard); se busca la correspondencia de las 10
     terminaciones del texto con 14 de la lengua que mejor alinea las dos redes (correlación; recocido con reinicios).
CONTROLES: (a) ESTRUCTURA sin gramática (E95b): cada texto frente a su sustituto de Markov de orden 3 (mismas palabras por línea, palabras
inventadas glifo a glifo / letra a letra); lo que también da el sustituto no cuenta. Se mide así también en las lenguas: "efecto de la
gramática" = texto − sustituto. (b) Control POSITIVO: latín, italiano, alemán y francés cifrados (monoalfabético y homofónico de 30 símbolos):
deben dar los efectos de su lengua y, en la prueba 3, la correspondencia correcta. (c) Cruces entre lenguas (texto de una contra otra).
Voynich: secciones A y B, con y sin letra alta (decisión 16), y con los glifos que se confunden unidos (VMS_FUSION, decisión 17).
-> results/morfologia.md, results/morfologia.json.   Uso: nice -n 5 .venv/bin/python -W ignore scripts/analisis/morfologia.py [--rapido]"""
import argparse
import json
import os
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT))
from voynich import langmodel  # noqa: E402

LANGS = ["la", "la_rit", "it", "fr", "osp_med", "osp_xv", "ca", "gp", "gl_pt_xv", "enm", "gmh", "oc", "dum"]
FUSION = "k=t,ch=sh,l=r,a=o,e+"
K_SUF, MAXSUF, MINSTEM = 20, 4, 2
N_V, N_L = 10, 14
NPERM = 20


def guard():
    from voynich.gpu.safety import CpuGuard
    return CpuGuard(yaml.safe_load((ROOT / "config/search.yaml").read_text()).get("cpu_safety"), aux=True)


# ---------------------------------------------------------------- textos: lista de líneas, cada línea lista de palabras (tuplas) o None
def voynich(sec, sm, fus):
    for k, v in (("VMS_SIN_MAYUS", "1" if sm else None), ("VMS_FUSION", FUSION if fus else None)):
        if v:
            os.environ[k] = v
        else:
            os.environ.pop(k, None)
    from voynich import pareja as p
    from voynich.tokenize import tokenize
    out = [[tuple(tokenize(w, "glyph")) if w and "?" not in w else None for w in ln] for ln in p.voynich_lines(sec)]
    os.environ.pop("VMS_SIN_MAYUS", None); os.environ.pop("VMS_FUSION", None)
    return [ln for ln in out if ln]


def lengua(lang, largos, seed=0):
    """Trozo seguido del corpus (90 % de entrenamiento) con tantas palabras como el texto del Voynich, cortado en líneas de sus mismos largos."""
    ws = (ROOT / "data/lang" / lang / "corpus.txt").read_text().split()
    ws = [w for w in ws[: int(len(ws) * 0.9)] if w and all(c in langmodel.A2I for c in w)]
    n = sum(largos); i0 = 0 if len(ws) <= n else np.random.default_rng(seed).integers(0, len(ws) - n)
    ws = ws[i0:i0 + n]; out, i = [], 0
    for L in largos:
        if i >= len(ws):
            break
        out.append([tuple(w) for w in ws[i:i + L]]); i += L
    return out


def markov(lines, k=3, seed=1):
    """Sustituto de ESTRUCTURA sin gramática: cada palabra se cambia por una inventada con una cadena de Markov de orden k sobre las unidades
    de las palabras del propio texto (con frontera). Mismas líneas y mismo número de palabras; las palabras salen independientes entre sí."""
    rng = np.random.default_rng(seed); T = defaultdict(Counter)
    for ln in lines:
        for w in ln:
            if w:
                s = ("#",) * k + w + ("#",)
                for i in range(k, len(s)):
                    T[s[i - k:i]][s[i]] += 1
    P = {c: (list(n), np.array(list(n.values()), float) / sum(n.values())) for c, n in T.items()}
    out = []
    for ln in lines:
        o = []
        for w in ln:
            if w is None:
                o.append(None); continue
            ctx, g = ("#",) * k, []
            while len(g) < 30:
                us, pr = P[ctx]; u = us[rng.choice(len(us), p=pr)]
                if u == "#":
                    break
                g.append(u); ctx = (ctx + (u,))[-k:]
            o.append(tuple(g) if g else None)
        out.append(o)
    return out


def cifra_verbosa(lines, seed, nsym=20):
    """Control positivo VERBOSO (la hipótesis que mejor encaja con el Voynich): cada letra tiene 1-2 códigos (las 8 más frecuentes, 2) de 1-2
    símbolos de un alfabeto de nsym; en cada aparición se elige uno al azar."""
    rng = np.random.default_rng(seed); usados = set(); cod = {}
    fr = Counter(c for ln in lines for w in ln if w for c in w); orden = [c for c, _ in fr.most_common()]
    for i, c in enumerate(orden):
        cod[c] = []
        for _ in range(2 if i < 8 else 1):
            while True:
                x = tuple(int(v) for v in rng.integers(0, nsym, rng.integers(1, 3)))
                if x not in usados:
                    usados.add(x); cod[c].append(x); break
    return [[tuple(u for c in w for u in cod[c][rng.integers(len(cod[c]))]) if w else None for w in ln] for ln in lines]


def cifra(lines, nsym, seed):
    """Control positivo: letra -> símbolo (nsym=24 monoalfabético; 30 homofónico, el símbolo de cada letra al azar entre sus homófonos)."""
    rng = np.random.default_rng(seed)
    key = np.concatenate([rng.permutation(24), rng.integers(0, 24, nsym - 24)]); inv = [np.flatnonzero(key == c) for c in range(24)]
    out = [[tuple(int(rng.choice(inv[langmodel.A2I[c]])) for c in w) if w else None for w in ln] for ln in lines]
    return out, {s: langmodel.I2A[int(key[s])] if hasattr(langmodel, "I2A") else int(key[s]) for s in range(nsym)}


# ---------------------------------------------------------------- segmentación raíz + terminación (igual para todos)
def segmenta(lines, K=K_SUF):
    C = Counter(w for ln in lines for w in ln if w)
    tipos = [w for w, c in C.items() if c >= 2]
    sufs_of, stems_of = defaultdict(set), defaultdict(set)
    for w in tipos:
        for k in range(0, min(MAXSUF, len(w) - MINSTEM) + 1):
            st, sf = w[:len(w) - k], w[len(w) - k:]
            sufs_of[st].add(sf); stems_of[sf].add(st)
    sup = {sf: sum(1 for st in sts if len(sufs_of[st]) >= 2) for sf, sts in stems_of.items() if sf}
    elegidas = set(sorted(sup, key=lambda s: -sup[s])[:K]) | {()}
    sig = {st: frozenset(s for s in sfs if s in elegidas) for st, sfs in sufs_of.items()}
    parse = {}
    for w in C:
        parse[w] = None
        for k in range(min(MAXSUF, len(w) - MINSTEM), -1, -1):
            st, sf = w[:len(w) - k], w[len(w) - k:]
            if sf in elegidas and len(sig.get(st, ())) >= 2:
                parse[w] = (st, sf); break
    return parse, elegidas, sig, C


# ---------------------------------------------------------------- 1. paradigmas
def paradigmas(lines):
    parse, eleg, sig, C = segmenta(lines)
    tot = sum(C.values()); par = sum(c for w, c in C.items() if parse[w])
    raices = {st for w, x in parse.items() if x for st in [x[0]]}
    firmas = Counter(sig[st] for st in raices if len(sig[st]) >= 2)
    ns = sum(firmas.values())
    top10 = sum(c for _, c in firmas.most_common(10)) / ns if ns else 0
    grandes = sum(1 for f, c in firmas.items() if len(f) >= 3 and c >= 3)
    desnuda = []
    for sf in eleg:
        if sf:
            sts = [st for st in raices if sf in sig[st]]
            if len(sts) >= 5:
                desnuda.append(sum(1 for st in sts if () in sig[st]) / len(sts))
    # LÉXICO: ¿la terminación depende de la raíz ENTERA y no solo de sus 2 últimas unidades? (domin-us / femin-a; en un texto de Markov la
    # terminación solo ve el final de la raíz). = H(term | cola de 2) − H(term | raíz), bits, raíces de >= 3 unidades con >= 2 apariciones
    T = Counter(); Hc, Hr = defaultdict(Counter), defaultdict(Counter)
    for w, c in C.items():
        if parse[w] and len(parse[w][0]) >= 3:
            st, sf = parse[w]; Hc[st[-2:]][sf] += c; Hr[st][sf] += c

    def hcond(D):
        n = sum(sum(v.values()) for v in D.values()); h = 0.0
        for v in D.values():
            m = sum(v.values()); p = np.array(list(v.values())) / m; h += m / n * float(-(p * np.log2(p)).sum())
        return h
    Hr = {k: v for k, v in Hr.items() if sum(v.values()) >= 2}; Hc2 = defaultdict(Counter)
    for st, v in Hr.items():
        Hc2[st[-2:]].update(v)
    lexico = hcond(Hc2) - hcond(Hr) if Hr else 0.0
    return {"analizadas": round(par / tot, 3), "raices": len(raices), "firmas_5": sum(1 for c in firmas.values() if c >= 5), "lexico": round(lexico, 3),
            "top10": round(top10, 3), "grandes": grandes, "tam_medio": round(float(np.mean([len(f) for f in firmas.elements()])) if ns else 0, 2),
            "desnuda": round(float(np.mean(desnuda)), 3) if desnuda else 0,
            "term": ["".join(map(str, s)) if s and isinstance(s[0], str) else "·".join(map(str, s)) for s in sorted(eleg, key=len) if s][:K_SUF]}


# ---------------------------------------------------------------- 2. concordancia
def _mi(a, b):
    a = np.asarray(a); b = np.asarray(b)
    if len(a) == 0:
        return 0.0
    ia = np.unique(a, return_inverse=True)[1]; ib = np.unique(b, return_inverse=True)[1]
    J = np.zeros((ia.max() + 1, ib.max() + 1)); np.add.at(J, (ia, ib), 1); J /= J.sum()
    pa, pb = J.sum(1, keepdims=True), J.sum(0, keepdims=True); m = J > 0
    return float((J[m] * np.log2(J[m] / (pa @ pb)[m])).sum())


def _cerca(a, b):
    """¿Distancia de edición <= 1 entre dos palabras (variante de copia: qokeedy / qokedy)?"""
    if abs(len(a) - len(b)) > 1:
        return False
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b)) <= 1
    if len(a) > len(b):
        a, b = b, a
    i = 0
    while i < len(a) and a[i] == b[i]:
        i += 1
    return a[i:] == b[i + 1:]


def concordancia(lines, seed=0, bloque=20):
    """Exceso de información mutua terminación-terminación a distancia d = 1, 2, 3 palabras en la misma línea. Referencia: barajar las
    terminaciones entre apariciones de la MISMA raíz en la misma clase de posición (principio/medio/final de línea), en todo el texto («global»)
    o solo dentro de bloques de `bloque` líneas («local»: quita el efecto de que cada página/tema use sus terminaciones). «sin variantes» quita
    las parejas de palabras a distancia de edición <= 1 (copias con un glifo cambiado). La concordancia gramatical cae con la distancia; un
    efecto de página o de tema, no."""
    parse, eleg, sig, C = segmenta(lines)
    sid = {s: i for i, s in enumerate(sorted(eleg, key=lambda x: (len(x), str(x))))}; inv = {i: s for s, i in sid.items()}
    toks = []                      # (línea, posición, raíz, terminación, clase de posición, palabra)
    for li, ln in enumerate(lines):
        n = len(ln)
        for j, w in enumerate(ln):
            if w and parse[w]:
                st, sf = parse[w]; toks.append((li, j, st, sid[sf], 0 if j == 0 else (2 if j == n - 1 else 1), w))
    if not toks:
        return {"pares": 0}
    idx = {(t[0], t[1]): i for i, t in enumerate(toks)}; suf = np.array([t[3] for t in toks])
    rng = np.random.default_rng(seed); r = {}
    refs = {}
    for ref, clave in (("global", lambda t: (t[2], t[4])), ("local", lambda t: (t[2], t[4], t[0] // bloque))):
        gk = {}; gid = np.array([gk.setdefault(clave(t), len(gk)) for t in toks])
        refs[ref] = (gid, np.argsort(gid, kind="stable"))
    for d in (1, 2, 3):
        pares = [(i, idx[(t[0], t[1] + d)]) for i, t in enumerate(toks) if (t[0], t[1] + d) in idx]
        if not pares:
            continue
        P = np.array(pares); var = np.array([_cerca(toks[i][5], toks[j][5]) for i, j in pares])
        if d == 1:
            r["pares"] = len(pares); r["variantes"] = round(float(var.mean()), 4)
        for sel_nom, sel in (("todas", np.ones(len(P), bool)), ("sinvar", ~var)):
            for ref in ("global", "local"):
                if d > 1 and (sel_nom == "todas" or ref == "local"):
                    continue
                gid, base = refs[ref]; real = _mi(suf[P[sel, 0]], suf[P[sel, 1]]); perm = []
                for _ in range(NPERM):
                    s2 = np.empty_like(suf); s2[base] = suf[np.lexsort((rng.random(len(suf)), gid))]
                    if sel_nom == "sinvar":   # el MISMO filtro en el texto barajado (si no, el filtro solo en el real fabrica exceso: revisión 2026-12-25)
                        sel2 = ~np.array([_cerca(toks[i][2] + inv[s2[i]], toks[j][2] + inv[s2[j]]) for i, j in pares])
                        perm.append(_mi(s2[P[sel2, 0]], s2[P[sel2, 1]]))
                    else:
                        perm.append(_mi(s2[P[sel, 0]], s2[P[sel, 1]]))
                sd = float(np.std(perm)) or 1e-9
                r[f"d{d}/{sel_nom}/{ref}"] = {"exceso": round(real - float(np.mean(perm)), 4), "z": round((real - float(np.mean(perm))) / sd, 1)}
    return r


# ---------------------------------------------------------------- 3. emparejar redes de terminaciones
def red(lines, n):
    parse, eleg, sig, C = segmenta(lines)
    cnt = Counter()
    for w, c in C.items():
        if parse[w] and parse[w][1]:
            cnt[parse[w][1]] += c
    top = [s for s, _ in cnt.most_common(n)]
    S = {s: {st for st, f in sig.items() if s in f and len(f) >= 2} for s in top}
    J = np.array([[len(S[a] & S[b]) / max(1, len(S[a] | S[b])) for b in top] for a in top])
    return top, J


def empareja(JV, JL, rng, reinicios=40, pasos=1500):
    n, m = len(JV), len(JL); iu = np.triu_indices(n, 1); v = JV[iu]; v = (v - v.mean()) / (v.std() or 1)

    def puntua(pi):
        x = JL[np.ix_(pi, pi)][iu]; sd = x.std()
        return float(np.mean(v * (x - x.mean()) / sd)) if sd > 0 else -1.0
    mejor, mpi = -2.0, None
    for _ in range(reinicios):
        pi = rng.permutation(m)[:n]; s = puntua(pi); T = 0.05
        for it in range(pasos):
            q = pi.copy()
            if rng.random() < 0.5:
                a, b = rng.choice(n, 2, replace=False); q[a], q[b] = q[b], q[a]
            else:
                libres = np.setdiff1d(np.arange(m), q)
                if not len(libres):
                    continue
                q[rng.integers(n)] = rng.choice(libres)
            s2 = puntua(q)
            if s2 >= s or rng.random() < np.exp((s2 - s) / T):
                pi, s = q, s2
            T *= 0.997
        if s > mejor:
            mejor, mpi = s, pi.copy()
    return mejor, mpi


def nombre(s):
    return "".join(s) if s and isinstance(s[0], str) else "·".join(map(str, s))


# ---------------------------------------------------------------- principal
# ---------------------------------------------------------------- E96b: concordancia CONDICIONADA a la raíz
def markov_x(lines, k=3, seed=1):
    """Control NEGATIVO de E96b: cadena de Markov de orden k que CRUZA las fronteras de palabra (el final de una palabra condiciona el principio de
    la siguiente, efecto conocido del Voynich) pero sin concordancia: la terminación de la segunda palabra solo depende de la primera A TRAVÉS de
    sus primeras unidades (su raíz). Mismas líneas y largos de línea; las palabras salen de la cadena (cortadas en el símbolo de frontera)."""
    rng = np.random.default_rng(seed); T = defaultdict(Counter)
    for ln in lines:
        s = ("#",) * k
        for w in ln:
            if w:
                s += w + ("#",)
        for i in range(k, len(s)):
            T[s[i - k:i]][s[i]] += 1
    P = {c: (list(n), np.array(list(n.values()), float) / sum(n.values())) for c, n in T.items()}
    out = []
    for ln in lines:
        ctx, o, g = ("#",) * k, [], []
        while len(o) < len(ln):
            us, pr = P.get(ctx, P[("#",) * k]); u = us[rng.choice(len(us), p=pr)]
            if u == "#":
                if g:
                    o.append(tuple(g)); g = []
            else:
                g.append(u)
                if len(g) > 30:
                    o.append(tuple(g)); g = []
            ctx = (ctx + (u,))[-k:]
        out.append(o)
    return out


def _mi_cond(x, y, z):
    """Información mutua condicionada I(X;Y|Z) (plug-in), bits."""
    x, y, z = np.asarray(x), np.asarray(y), np.asarray(z)
    iz = np.unique(z, return_inverse=True)[1]; tot = 0.0; n = len(x)
    orden = np.argsort(iz, kind="stable"); cortes = np.flatnonzero(np.diff(iz[orden])) + 1
    for g in np.split(orden, cortes):
        if len(g) > 1:
            tot += len(g) / n * _mi(x[g], y[g])
    return tot


def concordancia_cond(lines, seed=0, bloque=20):
    """I(term_i ; term_i+1 | raíz_i+1) y I(term_i ; term_i+1 | raíz_i), sin parejas de copia (distancia <= 1), frente a barajar la terminación de la
    palabra NO condicionada... exactamente: «cond2» baraja term_i+1 entre parejas con la MISMA raíz_i+1 (y clase de posición, y bloque de líneas):
    conserva term_i ↔ raíz_i+1 (el efecto final→principio) y term_i+1 ↔ raíz_i+1; solo rompe lo que term_i dice de term_i+1 más allá de su raíz.
    «cond1», igual con la raíz de la primera palabra. La concordancia (rosa alba) sobrevive; un efecto final→principio da ≈ 0 en «cond2»."""
    parse, eleg, sig, C = segmenta(lines)
    sid = {s: i for i, s in enumerate(sorted(eleg, key=lambda x: (len(x), str(x))))}
    toks = {}
    for li, ln in enumerate(lines):
        n = len(ln)
        for j, w in enumerate(ln):
            if w and parse[w]:
                toks[(li, j)] = (parse[w][0], sid[parse[w][1]], 0 if j == 0 else (2 if j == n - 1 else 1), w, li // bloque)
    pares = [(a, toks[(a[0], a[1] + 1)]) for a in toks if (a[0], a[1] + 1) in toks]
    pares = [(toks[a], b) for a, b in pares if not _cerca(toks[a][3], b[3])]
    if len(pares) < 100:
        return {"pares": len(pares)}
    rng = np.random.default_rng(seed); X = np.array([a[1] for a, b in pares]); Y = np.array([b[1] for a, b in pares]); r = {"pares": len(pares)}
    for nom, Z, cual in (("cond2", [(b[0], b[2], b[4]) for a, b in pares], "y"), ("cond1", [(a[0], a[2], a[4]) for a, b in pares], "x")):
        zk = {}; zid = np.array([zk.setdefault(z, len(zk)) for z in Z]); base = np.argsort(zid, kind="stable")
        real = _mi_cond(X, Y, zid); perm = []
        for _ in range(NPERM):
            o = np.lexsort((rng.random(len(zid)), zid))
            if cual == "y":
                Y2 = np.empty_like(Y); Y2[base] = Y[o]; perm.append(_mi_cond(X, Y2, zid))
            else:
                X2 = np.empty_like(X); X2[base] = X[o]; perm.append(_mi_cond(X2, Y, zid))
        sd = float(np.std(perm)) or 1e-9
        r[nom] = {"exceso": round(real - float(np.mean(perm)), 4), "z": round((real - float(np.mean(perm))) / sd, 1)}
    r["sin_cond"] = concordancia(lines, seed).get("d1/sinvar/local", {})
    return r


def main_cond():
    g = guard(); t0 = time.time(); R = {}; textos = {}
    for sec in "AB":
        for sm in (0, 1):
            for fus in (0, 1):
                textos[f"V/{sec}/{'sin' if sm else 'con'}{'/fus' if fus else ''}"] = voynich(sec, sm, fus)
    largos = [len(ln) for ln in textos["V/B/con"]]
    for l in LANGS:
        textos[f"L/{l}"] = lengua(l, largos)
    for l in ("la", "it", "gmh", "fr"):
        textos[f"CP/{l}/homo30"], _ = cifra(textos[f"L/{l}"], 30, seed=7)
        textos[f"CP/{l}/homo40"], _ = cifra(textos[f"L/{l}"], 40, seed=7)
        textos[f"CP/{l}/verboso"] = cifra_verbosa(textos[f"L/{l}"], seed=7)
    for nom in [n for n in textos if n.startswith("V/")] + ["L/la", "L/it", "L/gmh", "L/fr"]:
        for sd in (1, 2):
            textos[f"MX/{nom}/s{sd}"] = markov_x(textos[nom], 3, sd)
    print(f"{len(textos)} textos ({time.time() - t0:.0f}s)", flush=True)
    for nom, tx in textos.items():
        R[nom] = concordancia_cond(tx); g.after_launch(1.0, lambda: False)
        c = R[nom]; print(f"  {nom:24s} pares {c['pares']} " + " ".join(f"{k} {c[k]['exceso']:+.4f} ({c[k]['z']})" for k in ("sin_cond", "cond2", "cond1") if c.get(k)), flush=True)
    R["seg"] = round(time.time() - t0)
    (ROOT / "results/morfologia_cond.json").write_text(json.dumps(R, ensure_ascii=False, indent=1)); informe_cond(R)


def informe_cond(R):
    o = ["# E96b · Concordancia de terminaciones CONDICIONADA a la raíz", "",
         "¿La dependencia entre terminaciones vecinas de E96 es concordancia (rosa alba) o un efecto «el final de una palabra condiciona el PRINCIPIO de la",
         "siguiente»? **cond2** = I(term₁ ; term₂ | raíz₂) frente a barajar term₂ entre parejas con la misma raíz₂ (y posición de línea y bloque de 20 líneas):",
         "conserva el efecto final→principio, solo mide lo que term₁ dice de term₂ MÁS ALLÁ de su raíz. **cond1**, igual con la raíz₁. «sin cond» = la medida",
         "de E96 (d1, sin copias, local). Sin parejas de copia (un glifo de diferencia). Exceso en bits (z frente a 20 barajadas).", "",
         "Control negativo **MX** = cadena de Markov de orden 3 que cruza las palabras (efecto final→principio SIN concordancia): debe dar «sin cond» > 0 y",
         "cond2 ≈ 0. Control positivo: lenguas y lenguas cifradas (CP): cond2 > 0.", "",
         "| texto | pares | sin cond | cond2 (raíz₂) | cond1 (raíz₁) |", "|---|---|---|---|---|"]

    def ez(c, k):
        return f"{c[k]['exceso']:+.4f} ({c[k]['z']})" if c.get(k) else ""
    for nom, c in R.items():
        if isinstance(c, dict) and "pares" in c:
            o.append(f"| {nom} | {c['pares']} | {ez(c, 'sin_cond')} | {ez(c, 'cond2')} | {ez(c, 'cond1')} |")
    o += ["", f"Tiempo: {R.get('seg', 0)} s."]
    (ROOT / "results/morfologia_cond.md").write_text("\n".join(o) + "\n"); print("\n".join(o))



def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--rapido", action="store_true"); ap.add_argument("--cond", action="store_true"); a = ap.parse_args()
    g = guard(); t0 = time.time(); R = {"paradigmas": {}, "concordancia": {}, "empareja": {}}; textos = {}

    def paso():
        g.after_launch(1.0, lambda: False)
    for sec in "AB":
        for sm in (0, 1):
            for fus in (0, 1):
                textos[f"V/{sec}/{'sin' if sm else 'con'}{'/fus' if fus else ''}"] = voynich(sec, sm, fus)
    largos = [len(ln) for ln in textos["V/B/con"]]
    langs = LANGS[:3] if a.rapido else LANGS
    for l in langs:
        textos[f"L/{l}"] = lengua(l, largos)
    for l in ("la", "it", "gmh", "fr"):
        if f"L/{l}" in textos:
            for nsym in (24, 30, 40):
                textos[f"CP/{l}/{'mono' if nsym == 24 else f'homo{nsym}'}"], _ = cifra(textos[f"L/{l}"], nsym, seed=7)
            textos[f"CP/{l}/homo40/s8"], _ = cifra(textos[f"L/{l}"], 40, seed=8)
            textos[f"CP/{l}/verboso"] = cifra_verbosa(textos[f"L/{l}"], seed=7)
            textos[f"CP/{l}/verboso/s8"] = cifra_verbosa(textos[f"L/{l}"], seed=8)
    print(f"{len(textos)} textos ({time.time() - t0:.0f}s)", flush=True)
    for nom, tx in list(textos.items()):
        for sd in (1, 2):
            textos[f"M3/{nom}/s{sd}"] = markov(tx, 3, sd)
    for nom, tx in textos.items():
        R["paradigmas"][nom] = paradigmas(tx)
        R["concordancia"][nom] = concordancia(tx) if not nom.startswith("M3/") or nom.endswith("/s1") else None
        paso()
    print(f"paradigmas y concordancia ({time.time() - t0:.0f}s)", flush=True)
    redes = {nom: red(tx, N_V) for nom, tx in textos.items() if not nom.endswith("/s2")}
    redL = {l: red(textos[f"L/{l}"], N_L) for l in langs}
    rng = np.random.default_rng(0)
    # la prueba 3 no supera su control (revisión 2026-12-25): solo se deja constancia con pocas fuentes y reinicios (era ~2 h)
    fuentes = [n for n in redes if n.startswith("V/") or (n.startswith("M3/V/") and n.endswith("/s1")) or n in ("CP/la/mono", "CP/la/homo30", "CP/it/homo30")]
    for src in fuentes:
        topV, JV = redes[src]
        if len(topV) < N_V:
            continue
        R["empareja"][src] = {}
        for l in langs:
            topL, JL = redL[l]
            if len(topL) < N_L:
                continue
            s, pi = empareja(JV, JL, rng, reinicios=10)
            R["empareja"][src][l] = {"corr": round(s, 3), "mapa": {nombre(topV[i]): nombre(topL[j]) for i, j in enumerate(pi)}}
        paso()
        print(f"  {src}: " + " ".join(f"{l} {v['corr']:.2f}" for l, v in R["empareja"][src].items()), flush=True)
    # acierto de la correspondencia en el control positivo (las terminaciones cifradas se descifran con la clave verdadera)
    for l in ("la", "it", "gmh", "fr"):
        for v in ("mono", "homo30", "homo40"):
            src = f"CP/{l}/{v}"
            if src in textos and src in R["empareja"] and l in R["empareja"][src]:
                plano = textos[f"L/{l}"]; cif = textos[src]; dec = {}
                for ln_p, ln_c in zip(plano, cif):
                    for wp, wc in zip(ln_p, ln_c):
                        if wp and wc:
                            for k in range(1, MAXSUF + 1):
                                dec[wc[-k:]] = "".join(wp[-k:])
                mp = R["empareja"][src][l]["mapa"]; ok = 0
                for sv, sl in mp.items():
                    ok += dec.get(tuple(int(x) for x in sv.split("·")), None) == sl
                R["empareja"][src][l]["acierto"] = round(ok / len(mp), 2)
    R["seg"] = round(time.time() - t0)
    out = ROOT / ("results/morfologia_rapido.json" if a.rapido else "results/morfologia.json")
    out.write_text(json.dumps(R, ensure_ascii=False, indent=1)); informe(R, a.rapido)


def informe(R, rapido=False):
    P, Cc, E = R["paradigmas"], R["concordancia"], R["empareja"]
    o = ["# E96 · ¿Las terminaciones del Voynich son gramática?", "",
         "Método y controles: cabecera de `scripts/analisis/morfologia.py`. **Efecto = texto − su sustituto de Markov de orden 3** (media de 2",
         "semillas): mide lo que añade la gramática por encima de la mera forma de las palabras. En las lenguas reales debe salir claro; si en el",
         "Voynich sale como en ellas, sus terminaciones se comportan como gramática.", "",
         "## 1. Paradigmas (raíz + juego de terminaciones)", "",
         "analizadas = fracción de palabras cortadas en raíz + terminación; firmas≥5 = juegos de terminaciones que comparten ≥ 5 raíces; top10 = raíces",
         "cubiertas por los 10 juegos más comunes; grandes = juegos de ≥ 3 terminaciones con ≥ 3 raíces; desnuda = fracción de raíces con terminación",
         "que también aparecen solas (plural tipo rosa/rosas). **léxico** = H(terminación | 2 últimas unidades de la raíz) − H(terminación | raíz entera):",
         "cuánto decide la raíz ENTERA la terminación (domin-us / femin-a). Un texto de Markov solo mira el final de la raíz → su Δ es la clave.", "",
         "| texto | léxico | Δ | analizadas | Δ | firmas≥5 | Δ | top10 | Δ | grandes | Δ | desnuda | Δ | terminaciones |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for nom, p in P.items():
        if nom.startswith("M3/"):
            continue
        m = [P.get(f"M3/{nom}/s{s}") for s in (1, 2)]; m = [x for x in m if x]

        def d(k):
            return f"{p[k] - np.mean([x[k] for x in m]):+.3g}" if m else ""
        o.append(f"| {nom} | {p['lexico']} | {d('lexico')} | {p['analizadas']} | {d('analizadas')} | {p['firmas_5']} | {d('firmas_5')} | {p['top10']} | {d('top10')} | {p['grandes']} | "
                 f"{d('grandes')} | {p['desnuda']} | {d('desnuda')} | {' '.join(p['term'][:10])} |")
    o += ["", "## 2. Concordancia (terminación de una palabra ↔ las siguientes de la misma línea)", "",
          "Exceso de información mutua (bits) sobre barajar las terminaciones entre apariciones de la misma raíz y clase de posición de línea, en todo el",
          "texto (global) o dentro de bloques de 20 líneas (local, quita el efecto página/tema); entre paréntesis z frente a 20 barajadas. «sin var.» quita",
          "las parejas que difieren en un solo glifo/letra (copias con variante). d2, d3 = palabras a 2 y 3 de distancia (sin var., global).",
          "Gramática: alto en d1 y cae con la distancia. Página/tema: no cae y desaparece en «local». El sustituto de Markov debe dar ≈ 0.", "",
          "| texto | pares d1 | variantes | d1 todas | d1 sin var. | d1 sin var. local | d2 | d3 |", "|---|---|---|---|---|---|---|---|"]

    def ez(c, k):
        return f"{c[k]['exceso']:+.4f} ({c[k]['z']})" if k in c else ""
    for nom, c in Cc.items():
        if c and c.get("pares"):
            o.append(f"| {nom} | {c['pares']} | {c['variantes']} | {ez(c, 'd1/todas/global')} | {ez(c, 'd1/sinvar/global')} | {ez(c, 'd1/sinvar/local')} | "
                     f"{ez(c, 'd2/sinvar/global')} | {ez(c, 'd3/sinvar/global')} |")
    o += ["", "## 3. Emparejar la red de terminaciones con cada lengua", "",
          f"Correlación de la mejor correspondencia de las {N_V} terminaciones del texto con {N_L} de la lengua (Jaccard de raíces compartidas).",
          "Solo cuenta si el Voynich supera a su sustituto de Markov (M3) y se parece al control positivo. «acierto» = fracción correcta (control positivo).",
          "**Revisión (2026-12-25): esta prueba NO supera su control** (con homófonos el control positivo acierta 0-10 % y el sustituto de Markov da",
          "las mismas correlaciones que el Voynich): no se cuenta para nada; se deja por transparencia.", ""]
    langs = sorted({l for v in E.values() for l in v})
    o += ["| texto | " + " | ".join(langs) + " |", "|---|" + "---|" * len(langs)]
    for src, v in E.items():
        o.append(f"| {src} | " + " | ".join((f"{v[l]['corr']:.2f}" + (f" ({v[l]['acierto']})" if "acierto" in v[l] else "")) if l in v else "" for l in langs) + " |")
    vs = [s for s in E if s.startswith("V/")]
    if vs:
        o += ["", "Mejores correspondencias del Voynich (las 3 lenguas con más correlación de cada texto):", ""]
        for s in vs:
            for l, x in sorted(E[s].items(), key=lambda kv: -kv[1]["corr"])[:3]:
                o.append(f"- {s} → {l} {x['corr']:.2f}: " + ", ".join(f"-{a}=-{b}" for a, b in list(x["mapa"].items())[:10]))
    o += ["", f"Tiempo: {R.get('seg', 0)} s."]
    (ROOT / ("results/morfologia_rapido.md" if rapido else "results/morfologia.md")).write_text("\n".join(o) + "\n"); print("\n".join(o))


if __name__ == "__main__":
    if "--cond" in sys.argv:
        main_cond()
    else:
        main()
