"""E117 · CIFRA AGRUPADA (con pérdida): varias letras de la lengua comparten un mismo signo (como el teclado T9), y el lector las
distingue por el contexto (usuario 2026-12-28: "Prepáralo y mételo consecuentemente a la cola"; idea: un sistema fácil de leer de
corrido que la estadística no rompe porque la correspondencia no es exacta).

Modelo: letra -> grupo (partición de las 24 letras en K grupos) -> uno o varios glifos (homófonos) o glifo nulo.
  1. Lengua DERIVADA `<lengua>_g{f|d}{K}`: el corpus con cada letra sustituida por su grupo (grupo j -> j-ésima letra del alfabeto).
     Así el motor de clave única de E60 (`voynich/nulos.py`: glifo -> letra o nulo, homófonos libres) busca glifo -> GRUPO sin cambios.
  2. LECTURA: Viterbi con el modelo de cuadrigramas de la lengua original (estado = dos letras previas) dentro de los grupos
     -> el texto en letras más probable. Criterio decisivo: palabras largas por 1000 letras (E114), que el optimizador no ve.
Particiones (no se sabe cuál usaría un escriba):
  - `f` FONÉTICA: fusiones acumuladas de lo que un copista confunde o un oído junta (i/y, c/k/q, s/z, u/w, x, b/p, d/t, g, f, m/n,
    l/r, e/i, o/u, a/o, h), cortada al llegar a K grupos.
  - `d` DATOS: agrupamiento de Brown de las letras (fusión que menos información mutua de bigramas pierde): la partición que mejor
    conserva el texto legible para un lector.
Uso: .venv/bin/python -m voynich.agrupada   (construye data/lang/<lengua>_g*/)
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from . import langmodel

ROOT = Path(__file__).resolve().parent.parent
A = langmodel.ALPHABET
NL = len(A)
KS = (14, 12, 10)
FAMILIAS = ("f", "d")
CADENA_FON = ["iy", "ck", "cq", "sz", "uw", "xc", "bp", "dt", "gc", "fp", "mn", "lr", "ei", "ou", "ao", "hc"]


def _grupos_de(uf: dict) -> list[str]:
    g = {}
    for c in A:
        r = c
        while uf[r] != r:
            r = uf[r]
        g.setdefault(r, []).append(c)
    return sorted("".join(v) for v in g.values())


def fonetica(K: int) -> list[str]:
    uf = {c: c for c in A}

    def raiz(c):
        while uf[c] != c:
            c = uf[c]
        return c
    for a, b in CADENA_FON:
        if len(_grupos_de(uf)) <= K:
            break
        ra, rb = raiz(a), raiz(b)
        if ra != rb:
            uf[rb] = ra
    return _grupos_de(uf)


def _mi(B):
    p = B / B.sum(); pr, pc = p.sum(1, keepdims=True), p.sum(0, keepdims=True)
    m = p > 0
    return float((p[m] * np.log2(p[m] / (pr @ pc)[m])).sum())


def brown(lang: str, K: int) -> list[str]:
    """Agrupamiento de Brown sobre los bigramas de letras del corpus (sin espacios entre palabras: texto continuo)."""
    ids = langmodel.to_ids("".join((ROOT / "data/lang" / lang / "corpus.txt").read_text().split())).astype(int)
    B = np.zeros((NL, NL)); np.add.at(B, (ids[:-1], ids[1:]), 1)
    grupos = [[i] for i in range(NL) if B[i].sum() + B[:, i].sum() > 0]
    vacias = [i for i in range(NL) if B[i].sum() + B[:, i].sum() == 0]
    while len(grupos) > K:
        mejor = None
        for i in range(len(grupos)):
            for j in range(i + 1, len(grupos)):
                g = grupos[:i] + grupos[i + 1:j] + grupos[j + 1:] + [grupos[i] + grupos[j]]
                M = np.zeros((len(g), NL)); M2 = np.zeros((len(g), len(g)))
                for a, gg in enumerate(g):
                    M[a] = B[gg].sum(0)
                for b, gg in enumerate(g):
                    M2[:, b] = M[:, gg].sum(1)
                v = _mi(M2)
                if mejor is None or v > mejor[0]:
                    mejor = (v, i, j)
        _, i, j = mejor
        grupos = grupos[:i] + grupos[i + 1:j] + grupos[j + 1:] + [grupos[i] + grupos[j]]
    if vacias:                        # letras que no salen en el corpus (p.ej. w en latín): al grupo más pequeño
        min(grupos, key=len).extend(vacias)
    return sorted("".join(A[i] for i in sorted(g)) for g in grupos)


def particion(lang: str, fam: str, K: int) -> list[str]:
    return fonetica(K) if fam == "f" else brown(lang, K)


def nombre(lang: str, fam: str, K: int) -> str:
    return f"{lang}_g{fam}{K}"


def mapa(grupos: list[str]) -> np.ndarray:
    """letra -> índice de grupo."""
    m = np.zeros(NL, np.int64)
    for j, g in enumerate(grupos):
        for c in g:
            m[A.index(c)] = j
    return m


def construye(langs: list[str], ks=KS, familias=FAMILIAS) -> None:
    for lang in langs:
        ws = (ROOT / "data/lang" / lang / "corpus.txt").read_text().split()
        for fam in familias:
            for K in ks:
                lid = nombre(lang, fam, K)
                d = ROOT / "data/lang" / lid
                if (d / "model.npz").exists() and (d / "grupos.json").exists():
                    continue
                gr = particion(lang, fam, K)
                m = mapa(gr)
                tr = str.maketrans({c: A[m[A.index(c)]] for c in A})
                st = langmodel.build(d, [" ".join(w.translate(tr) for w in ws)])
                (d / "stats.json").write_text(json.dumps(st, indent=1))
                (d / "grupos.json").write_text(json.dumps({"lengua": lang, "familia": fam, "K": K, "grupos": gr}))
                print(f"[{lid}] {len(gr)} grupos {' '.join(gr)} · techo {st['ceiling']:.3f} suelo {st['floor']:.3f}", flush=True)


def grupos(lid: str) -> dict:
    return json.loads((ROOT / "data/lang" / lid / "grupos.json").read_text())


# ---------------------------------------------------------------- lectura (Viterbi dentro de los grupos)
_COND = {}


def _cond(lang: str) -> np.ndarray:
    """log10 P(c | a b) de la lengua ORIGINAL: trigramas del modelo (sin el suelo de los no vistos), interpolados con bigramas."""
    if lang not in _COND:
        lm = langmodel.load(ROOT / "data" / "lang" / lang)
        t = (10.0 ** lm["tri"].astype(float)).reshape((NL,) * 3)
        t = np.where(t <= t.min() * 1.5, 0, t)
        b = t.sum(0); u = b.sum(0) / b.sum()
        c = lambda x: x / np.maximum(x.sum(-1, keepdims=True), 1e-12)  # noqa: E731
        P2 = 0.95 * c(b) + 0.05 * np.maximum(u, 1e-6)
        _COND[lang] = np.log10(0.8 * c(t) + 0.2 * P2)
    return _COND[lang]


def lee(gseq, lang: str, grs: list[str]) -> str:
    """gseq: índices de grupo (los nulos ya quitados, -1 = corte de segmento) -> letras más probables.
    Viterbi de 2º orden sobre trigramas de la lengua original (estado = 2 letras previas)."""
    T = _cond(lang)
    cand = [np.array([A.index(c) for c in g]) for g in grs]
    out, seg = [], []

    def resuelve(seg):
        if not seg:
            return ""
        if len(seg) == 1:
            return A[cand[seg[0]][0]]
        L0 = cand[seg[0]]; L1 = cand[seg[1]]
        V = np.zeros((len(L0), len(L1)))                           # V[a, b]
        back = []
        for t in range(2, len(seg)):
            L2 = cand[seg[t]]
            sc = V[:, :, None] + T[np.ix_(L0, L1, L2)]             # [a, b, c]
            arg = sc.argmax(0)                                      # mejor a para cada (b, c)
            V = sc.max(0)
            back.append(arg); L0, L1 = L1, L2
        a, b = np.unravel_index(V.argmax(), V.shape)
        path = [b, a]
        for arg in reversed(back):
            a_prev = arg[path[-1], path[-2]]
            path.append(a_prev)
        path = path[::-1]
        # reconstruye letras: path son índices locales en cada cand
        return "".join(A[cand[s][i]] for s, i in zip(seg, path))
    for g in gseq:
        if g < 0:
            out.append(resuelve(seg)); seg = []
        else:
            seg.append(int(g))
    out.append(resuelve(seg))
    return "·".join(x for x in out if x)


if __name__ == "__main__":
    import yaml
    construye(list(yaml.safe_load((ROOT / "config/languages.yaml").read_text())))


# ---------------------------------------------------------------- control positivo
MAL = 254          # verdad indefinida (símbolo fusionado por un troceo equivocado): no cuenta en el acierto


def mal_trocea(seq, pos, truth, tokerr, rng):
    """E119: TOKENIZACIÓN IMPERFECTA sistemática (nuestra agrupación de glifos no coincide con las unidades del escriba). La mitad de
    `tokerr` (fracción de símbolos afectados): las parejas de símbolos seguidos más frecuentes se leen SIEMPRE como un solo símbolo nuevo
    (verdad indefinida, su letra se pierde); la otra mitad: símbolos al azar se leen SIEMPRE como dos (el trozo de más vale nulo)."""
    from collections import Counter
    from . import nulos
    n, nsym = len(seq), len(truth)
    merges, cub = {}, 0
    for (a, b), c in Counter(zip(seq[:-1].tolist(), seq[1:].tolist())).most_common():
        if cub >= tokerr / 2 * n:
            break
        if a != b:
            merges[(a, b)] = nsym + len(merges); cub += c
    f = np.bincount(seq, minlength=nsym); splits, cub = {}, 0
    for s in rng.permutation(nsym):
        if cub >= tokerr / 2 * n:
            break
        if f[s]:
            splits[int(s)] = nsym + len(merges) + len(splits); cub += f[s]
    out, op, i = [], [], 0
    while i < n:
        if i + 1 < n and (int(seq[i]), int(seq[i + 1])) in merges:
            out.append(merges[(int(seq[i]), int(seq[i + 1]))]); op.append(-1); i += 2; continue
        out.append(int(seq[i])); op.append(int(pos[i]))
        if int(seq[i]) in splits:
            out.append(splits[int(seq[i])]); op.append(-1)
        i += 1
    truth = np.r_[truth, [MAL] * len(merges), [nulos.NUL] * len(splits)].astype(np.uint8)
    return np.array(out, np.int32), np.array(op), truth


def control(lang="la", fam="f", K=12, n=60000, nhom=34, nnul=6, frac=0.2, noise=0.02, seed=1, tokerr=0.0, cv=False, **kw) -> dict:
    """Texto no visto de `lang` -> grupos -> homofónico de `nhom` glifos + `nnul` nulos (como nulos.control). Se resuelve con la
    lengua derivada y se LEE con Viterbi en la lengua original. acierto_grupo: glifo -> grupo; acierto_letra: lectura frente al
    texto original; largas: palabras reales de >= 6 letras por 1000 letras (E114) en la lectura."""
    from . import nulos, pareja, silaba
    construye([lang], ks=(K,), familias=(fam,))
    lid = nombre(lang, fam, K); grs = grupos(lid)["grupos"]; m = mapa(grs)
    rng = np.random.default_rng(seed); lm = pareja.lang_model(lid)
    words = (ROOT / "data/lang" / lang / "corpus.txt").read_text().split()
    letras = langmodel.to_ids("".join(words[int(len(words) * 0.9):])).astype(int)[:int(n * (1 - frac))]
    ids = m[letras]
    f = np.bincount(ids, minlength=NL).astype(float); h = (f > 0).astype(int)
    while h.sum() < nhom:
        h[np.argmax(f / np.maximum(h, 1) * (h > 0))] += 1
    truth = np.repeat(np.arange(NL), h); off = np.cumsum(h) - h
    out, pos = [], []
    for i, a in enumerate(ids):
        while rng.random() < frac:
            out.append(len(truth) + rng.choice(nnul, p=np.arange(1, nnul + 1) / (nnul * (nnul + 1) / 2))); pos.append(-1)
        out.append(off[a] + rng.integers(h[a])); pos.append(i)
    seq = np.array(out, np.int32); pos = np.array(pos)
    truth = np.r_[truth, [nulos.NUL] * nnul].astype(np.uint8)
    if tokerr > 0:
        seq, pos, truth = mal_trocea(seq, pos, truth, tokerr, rng)
    seq[rng.random(len(seq)) < noise] = -1
    # E120: validación cruzada: la clave se aprende con el 80 % inicial y se LEE el 20 % final sin tocarla (cv=True)
    cut = int(len(seq) * 0.8) if cv else len(seq)
    res = nulos.solve(seq[:cut], len(truth), lm, seed=seed, **kw)
    s = seq[:cut][seq[:cut] >= 0]
    sc, key = res[0]
    acc_g = float((key[s] == truth[s])[truth[s] != MAL].mean())

    def lectura(sq, ps):
        """grupos del texto descifrado (sin nulos; los cortes -1 se quitan, como en un texto continuo) -> lectura y acierto por
        posición (la lectura de cada glifo conservado frente a la letra original que lo produjo; los nulos verdaderos no cuentan)"""
        keep = sq >= 0
        g = key[sq[keep]]
        ok = g < nulos.NUL
        leido = lee(g[ok].astype(int), lang, grs).replace("·", "")
        pk = ps[keep][ok]
        sel = pk >= 0
        acc = float(np.mean(np.array(list(leido))[sel] == np.array([A[x] for x in letras[pk[sel]]]))) if sel.any() else 0.0
        return leido, acc
    leido, acc_l = lectura(seq[cut:], pos[cut:]) if cv else lectura(seq, pos)
    verdad = lee(m[letras], lang, grs)          # techo de la lectura: Viterbi sobre los grupos verdaderos
    acc_techo = float(np.mean([a == b for a, b in zip(verdad, "".join(A[x] for x in letras))]))
    out = {"lengua": lang, "fam": fam, "K": K, "tokerr": tokerr, "cv": cv, "grupos": grs, "sc": [round(a, 4) for a, _ in res],
           "acierto_grupo": round(acc_g, 3), "acierto_letra": round(acc_l, 3), "techo_lectura": round(acc_techo, 3),
           "largas": round(silaba.largas_por_1000(leido, lang), 1), "largas_techo": round(silaba.largas_por_1000(verdad, lang), 1),
           "largas_original": round(silaba.largas_por_1000("".join(A[x] for x in letras), lang), 1),
           "leido": leido[:160], "original": "".join(A[x] for x in letras)[:160]}
    if cv:
        tr, acc_tr = lectura(seq[:cut], pos[:cut])
        out["acierto_letra_train"], out["largas_train"] = round(acc_tr, 3), round(silaba.largas_por_1000(tr, lang), 1)
    return out
