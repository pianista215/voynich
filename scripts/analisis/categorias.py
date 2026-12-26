"""E111: ¿hay CATEGORÍAS GRAMATICALES en el Voynich? (inducción no supervisada de clases de palabra por sus vecinos)

Idea del usuario (2026-12-26): "establecer el uso sintáctico o morfológico de cada palabra (verbo, nombre u otra cosa)".
Método (clásico en lingüística computacional):
  1. Para cada palabra frecuente (≥ MINF apariciones), vector de contexto: qué palabra va justo antes y justo después dentro de la línea
     (las 300 más frecuentes + inicio/fin de línea). PPMI → SVD (40 dim.) → k-medias (k clases).
  2. ¿Las clases tienen ORDEN (sintaxis)? Información mutua entre la clase de una palabra y la de la siguiente, con validación cruzada: las
     clases se aprenden en las líneas pares y la IM se mide en las impares, frente a las mismas líneas impares con las palabras INTERIORES
     barajadas (primera y última fijas, para no confundir sintaxis con efectos de principio/fin de línea).
  3. Controles: latín y italiano reales cortados en "líneas" de 9 palabras (deben dar IM clara y clases con sentido: en latín se mide
     contra etiquetas aproximadas —preposición, conjunción, pronombre, adverbio, verbo, nombre/adjetivo— con la medida V);
     control negativo: el Voynich con las palabras barajadas dentro de la línea ANTES de aprender (debe dar ≈ 0).
  4. Con y sin la letra alta inicial de párrafo (decisión 16): `--sin-mayus` quita el primer glifo de la primera palabra de cada párrafo
     si es p/t/k/f.
  5. Etiquetado de f58r párrafo 3 (y una línea que empieza por s) con las clases del Voynich completo, con su morfología (split_tri).

Uso: .venv/bin/python scripts/analisis/categorias.py [--k 8] [--sin-mayus]  → results/categorias.json
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy.cluster.vq import kmeans2

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(RAIZ / "scripts/analisis"))
from hoja58 import lee  # noqa: E402
from voynich import pareja  # noqa: E402

MINF = 8
NCTX = 300
DIM = 40


# ---------------------------------------------------------------- textos
def lineas_voynich(sin_mayus=False, barajar=False, rng=None, solo=None):
    lz, vars_ = lee(RAIZ / "data/raw/voynich/ZL3b-n.txt")
    out = []
    for folio, n, p, ini, pal in lz:
        if solo and vars_.get(folio, {}).get("L") != solo:
            continue
        pal = [w for w in pal if "?" not in w]
        if sin_mayus and ini and pal and pal[0][0] in "ptkf" and len(pal[0]) > 1:
            pal = [pal[0][1:]] + pal[1:]
        if len(pal) >= 2:
            if barajar:
                pal = list(rng.permutation(pal))
            out.append(pal)
    return out


def lineas_corpus(lang, ntok, largo=9):
    w = (RAIZ / f"data/lang/{lang}/corpus.txt").read_text().split()
    # tomar el tramo central para evitar cabeceras
    a = max(0, len(w) // 2 - ntok // 2)
    w = w[a:a + ntok]
    return [w[i:i + largo] for i in range(0, len(w) - largo + 1, largo)]


# ---------------------------------------------------------------- clases
def aprende(lineas, k, rng, minf=MINF):
    frec = Counter(x for l in lineas for x in l)
    vocab = [w for w, c in frec.most_common() if c >= minf]
    ctx = [w for w, _ in frec.most_common(NCTX)]
    ci = {w: i for i, w in enumerate(ctx)}
    B = len(ctx)                      # índice B = inicio/fin de línea, B+1 = otra palabra
    vi = {w: i for i, w in enumerate(vocab)}
    M = np.zeros((len(vocab), 2 * (B + 2)))
    for l in lineas:
        for j, w in enumerate(l):
            if w not in vi:
                continue
            izq = B if j == 0 else ci.get(l[j - 1], B + 1)
            der = B if j == len(l) - 1 else ci.get(l[j + 1], B + 1)
            M[vi[w], izq] += 1
            M[vi[w], B + 2 + der] += 1
    tot = M.sum()
    pr = M.sum(1, keepdims=True) / tot
    pc = M.sum(0, keepdims=True) / tot
    with np.errstate(divide="ignore", invalid="ignore"):
        pmi = np.log((M / tot) / (pr * pc))
    ppmi = np.nan_to_num(np.maximum(pmi, 0))
    U, S, _ = np.linalg.svd(ppmi, full_matrices=False)
    X = U[:, :DIM] * S[:DIM]
    X /= np.linalg.norm(X, axis=1, keepdims=True) + 1e-12
    mejor = None
    for intento in range(5):
        C, lab = kmeans2(X, k, minit="++", seed=int(rng.integers(1 << 31)))
        iner = ((X - C[lab]) ** 2).sum()
        if mejor is None or iner < mejor[0]:
            mejor = (iner, lab)
    return {w: int(c) for w, c in zip(vocab, mejor[1])}, frec


def im_clases(lineas, cls, k, rng=None, barajar_interior=False):
    """IM (bits) entre la clase de una palabra y la de la siguiente (solo parejas con ambas en el vocabulario)."""
    J = np.zeros((k, k))
    for l in lineas:
        if barajar_interior and len(l) > 3:
            mid = list(rng.permutation(l[1:-1]))
            l = [l[0]] + mid + [l[-1]]
        for a, b in zip(l, l[1:]):
            if a in cls and b in cls:
                J[cls[a], cls[b]] += 1
    n = J.sum()
    if n == 0:
        return 0.0, 0
    P = J / n
    pa, pb = P.sum(1, keepdims=True), P.sum(0, keepdims=True)
    with np.errstate(divide="ignore", invalid="ignore"):
        t = P * np.log2(P / (pa * pb))
    return float(np.nansum(t)), int(n)


def prueba_orden(lineas, k, rng, nperm=200):
    par, impar = lineas[0::2], lineas[1::2]
    cls, _ = aprende(par, k, rng)
    real, n = im_clases(impar, cls, k)
    null = np.array([im_clases(impar, cls, k, rng, True)[0] for _ in range(nperm)])
    return dict(im=real, im_barajado=float(null.mean()), exceso=float(real - null.mean()),
                z=float((real - null.mean()) / (null.std() + 1e-12)), parejas=n, rel=float((real - null.mean()) / max(null.mean(), 1e-9)))


# ---------------------------------------------------------------- etiquetas aproximadas del latín
PREP = set("in de ad cum ex e a ab abs per pro sine sub super inter ante post propter contra apud circa secundum coram usque ob trans".split())
CONJ = set("et ac atque sed nec neque aut uel vel quia quod ut si nisi enim autem ergo igitur tamen nam quoniam dum sicut quam quasi sed".split())
PRON = set(("ego tu nos uos vos me te se mihi tibi sibi nobis uobis is ea id eius eum eam ei eos eis eas hic haec hoc huius huic hunc hanc "
            "ille illa illud illi illum illam qui quae quis quid cuius cui quem quo qua quibus ipse ipsa ipsum ipsi iste ista istud nihil").split())
ADV = set("non sic tam iam nunc tunc semper ibi ubi bene magis ualde etiam quoque saepe ita minus plus tantum solum sed modo".split())
VERBOS = set("est sunt esse erat fuit sit esset erit potest possunt fieri".split())


def etiqueta_la(w):
    if w in PREP:
        return "PREP"
    if w in CONJ:
        return "CONJ"
    if w in PRON:
        return "PRON"
    if w in ADV:
        return "ADV"
    if w in VERBOS or (len(w) >= 4 and w.endswith(("nt", "tur", "ntur", "mus", "tis", "re", "ri", "bat", "bant", "uit", "isse"))):
        return "VERBO"
    if len(w) >= 3 and w.endswith(("us", "um", "am", "ae", "orum", "arum", "is", "em", "os", "as", "ibus", "es", "a", "o", "i")):
        return "NOMBRE"
    return "OTRO"


def medida_v(cls, frec, gold):
    """Medida V (homogeneidad/completitud) ponderada por frecuencia entre clases inducidas y etiquetas."""
    J = defaultdict(float)
    for w, c in cls.items():
        g = gold(w)
        if g == "OTRO":
            continue
        J[(c, g)] += frec[w]
    n = sum(J.values())
    cs = defaultdict(float); gs = defaultdict(float)
    for (c, g), v in J.items():
        cs[c] += v; gs[g] += v
    H = lambda d: -sum(v / n * math.log(v / n) for v in d.values() if v)
    Hc, Hg = H(cs), H(gs)
    Hg_c = -sum(v / n * math.log(v / cs[c]) for (c, g), v in J.items() if v)
    Hc_g = -sum(v / n * math.log(v / gs[g]) for (c, g), v in J.items() if v)
    h = 1 - Hg_c / Hg if Hg else 1
    cpl = 1 - Hc_g / Hc if Hc else 1
    return 2 * h * cpl / (h + cpl) if h + cpl else 0.0


# ---------------------------------------------------------------- descripción de clases y etiquetado
def describe(lineas, cls, frec, k):
    pos = defaultdict(Counter)
    for l in lineas:
        for j, w in enumerate(l):
            if w in cls:
                pos[cls[w]]["ini" if j == 0 else ("fin" if j == len(l) - 1 else "medio")] += 1
    out = {}
    for c in range(k):
        miembros = sorted((w for w in cls if cls[w] == c), key=lambda w: -frec[w])
        t = sum(pos[c].values()) or 1
        fin = Counter(w[-1] for w in miembros for _ in range(frec[w]))
        ini = Counter(w[0] for w in miembros for _ in range(frec[w]))
        tf = sum(fin.values()) or 1
        out[c] = dict(n_tipos=len(miembros), n_tokens=int(sum(frec[w] for w in miembros)), ejemplos=miembros[:14],
                      pos={p: round(v / t, 2) for p, v in pos[c].items()},
                      final=[(g, round(v / tf, 2)) for g, v in fin.most_common(3)],
                      inicial=[(g, round(v / tf, 2)) for g, v in ini.most_common(3)])
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--k", type=int, default=8)
    ap.add_argument("--sin-mayus", action="store_true")
    a = ap.parse_args()
    rng = np.random.default_rng(111)
    k = a.k
    res = dict(k=k, sin_mayus=a.sin_mayus)
    V = lineas_voynich(a.sin_mayus)
    ntok = sum(len(l) for l in V)
    print(f"Voynich: {len(V)} líneas, {ntok} palabras")

    # 2-3: orden de las clases
    textos = {"voynich": V, "voynich_A": lineas_voynich(a.sin_mayus, solo="A"), "voynich_B": lineas_voynich(a.sin_mayus, solo="B"),
              "latin": lineas_corpus("la", ntok), "italiano": lineas_corpus("it", ntok),
              "voynich_barajado": lineas_voynich(a.sin_mayus, barajar=True, rng=rng)}
    res["orden"] = {}
    for nom, L in textos.items():
        r = prueba_orden(L, k, rng)
        res["orden"][nom] = r
        print(f"  {nom:18s} IM clase→clase {r['im']:.4f} bits; barajado {r['im_barajado']:.4f}; exceso {r['exceso']:+.4f} "
              f"({r['rel']:+.0%}, z={r['z']:+.1f}, {r['parejas']} parejas)")

    # latín: ¿las clases se parecen a categorías reales?
    cls_la, frec_la = aprende(textos["latin"], k, rng)
    v_real = medida_v(cls_la, frec_la, etiqueta_la)
    azar = []
    for _ in range(50):
        perm = dict(zip(cls_la, rng.permutation(list(cls_la.values()))))
        azar.append(medida_v(perm, frec_la, etiqueta_la))
    res["latin_V"] = dict(real=v_real, azar=float(np.mean(azar)))
    print(f"  latín: medida V contra categorías aproximadas {v_real:.3f} (clases al azar {np.mean(azar):.3f})")
    res["latin_clases"] = describe(textos["latin"], cls_la, frec_la, k)
    for c, d in res["latin_clases"].items():
        tags = Counter()
        for w in d["ejemplos"]:
            tags[etiqueta_la(w)] += 1
        print(f"    latín clase {c}: {d['n_tokens']} tok, pos {d['pos']} · {' '.join(d['ejemplos'][:12])}")

    # Voynich: clases sobre TODO el texto y descripción
    cls, frec = aprende(V, k, rng)
    res["voynich_clases"] = describe(V, cls, frec, k)
    for c, d in res["voynich_clases"].items():
        print(f"    Voynich clase {c}: {d['n_tokens']} tok, pos {d['pos']}, final {d['final']} · {' '.join(d['ejemplos'][:12])}")
    # estabilidad: ¿las clases salen igual con otra semilla / otra mitad? (índice de Rand ajustado simplificado: acuerdo por parejas)
    cls2, _ = aprende(V, k, np.random.default_rng(7))
    comunes = [w for w in cls if w in cls2]
    idx = rng.choice(len(comunes), size=(4000, 2))
    acu = np.mean([(cls[comunes[i]] == cls[comunes[j]]) == (cls2[comunes[i]] == cls2[comunes[j]]) for i, j in idx if i != j])
    res["estabilidad_voynich"] = float(acu)
    print(f"  estabilidad de las clases del Voynich (acuerdo por parejas entre dos semillas): {acu:.3f}")

    # 5: etiquetado de f58r párrafo 3
    lz, _ = lee(RAIZ / "data/raw/voynich/ZL3b-n.txt")
    eti = []
    for folio, n, p, ini, pal in lz:
        if folio == "f58r" and n >= 26:
            fila = []
            for w in pal:
                c = cls.get(w)
                morf = "|".join(x for _, x in pareja.split_tri(w)) if w.replace("?", "") else w
                fila.append(dict(w=w, clase=c, morf=morf, frec=frec[w]))
            eti.append(dict(linea=n, palabras=fila))
            print(f"  f58r.{n}: " + "  ".join(f"{d['w']}[{d['clase'] if d['clase'] is not None else '-'}]" for d in fila))
    res["f58r_par3"] = eti
    suf = "_sm" if a.sin_mayus else ""
    (RAIZ / f"results/categorias{suf}.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
