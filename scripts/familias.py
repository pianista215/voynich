"""E95 · Palabras MEDIANAS (6-8 glifos) como cribs, con tolerancia y prueba de ESCALADO (idea del usuario, 2026-12-24: "en lugar de las ultra
largas, las que son largas pero tienen pinta de normales, 7 caracteres o así").

Hipótesis: cada unidad (glifo, o grupo según la tokenización) = una letra, homofónico (varias unidades pueden dar la misma letra), con los espacios
del manuscrito como fronteras de palabra. Para cada palabra frecuente del Voynich de 6-8 glifos (V, >= 5 apariciones) y cada palabra de la lengua
del mismo largo en unidades (W) compatible (mismas unidades -> mismas letras; W al menos 1/5 de frecuente que V), la pareja V=W da una CLAVE PARCIAL.
ESCALADO: esa clave se aplica SIN reajustar a las demás palabras del Voynich (>= 3 apariciones, >= 5 unidades; >= 4 en verbose): cuenta las palabras
DISTINTAS del diccionario que salen con a lo sumo UNA letra libre (unidad aún sin clave) o UNA letra equivocada (glifo mal leído, decisión 17).
Las familias (`qokeedy`/`qoteedy`/`okeedy`) comparten casi todas las unidades: si V=W es verdad, sus parientes salen como palabras de verdad.

CONTROL de cada lengua: el mismo recuento con 2 PSEUDODICCIONARIOS (palabras inventadas con los trigramas de letras de la lengua, mismo largo y
misma frecuencia que las reales): da el máximo que se alcanza por puro azar. Señal = el máximo real supera claramente al de los pseudo.
CONTROL POSITIVO (--cp): texto real no visto (10 % final del corpus), cifrado homofónico con 30 símbolos y 2 % de símbolos estropeados; el método
debe dar un máximo real muy por encima del pseudo y una clave parcial correcta. También el cruce (texto de una lengua contra el diccionario de otra).
Con y sin la letra alta inicial (decisión 16). -> results/familias.jsonl (reanudable) y results/familias.md (--informe).
Uso: VOYNICH_BACKEND no hace falta (numpy). nice -n 5 .venv/bin/python -W ignore scripts/familias.py [--cp] [--procs 8] [--informe]"""
import argparse
import json
import os
import sys
import time
from collections import Counter, defaultdict
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ROOT))
from voynich import langmodel  # noqa: E402

WILD, LMAX = 24, 14
POW = 25 ** np.arange(LMAX, dtype=np.int64)
LANGS = ["la", "la_rit", "it", "fr", "osp_med", "osp_xv", "ca", "gp", "gl_pt_xv", "enm", "gmh", "oc", "dum"]
SCHEMES = {"glyph": 5, "glyph_i": 5, "verbose": 4}          # esquema -> largo mínimo (unidades) de las palabras de escalado
OUT = ROOT / "results/familias.jsonl"
OUT_NEG = ROOT / "results/familias_neg.jsonl"
NPSEUDO, TOPW = 2, 3000


# ---------------------------------------------------------------- diccionarios
def corpus_train(lang):
    ws = (ROOT / "data/lang" / lang / "corpus.txt").read_text().split()
    return ws[: int(len(ws) * 0.9)], ws[int(len(ws) * 0.9):]


def pseudo_palabras(C: Counter, seed: int) -> Counter:
    """Mismas longitudes y frecuencias que C, palabras inventadas con trigramas de letras DENTRO de palabra (^^abc$)."""
    rng = np.random.default_rng(seed); nxt = defaultdict(Counter)
    for w, c in C.items():
        s = "^^" + w + "$"
        for i in range(2, len(s)):
            nxt[s[i - 2:i]][s[i]] += c
    tab = {k: (list(v), np.array(list(v.values()), float) / sum(v.values())) for k, v in nxt.items()}
    out, usadas = Counter(), set(C)
    for w, c in C.most_common():
        L = len(w)
        for _ in range(200):
            s = "^^"
            while len(s) < L + 2:
                ch, pr = tab.get(s[-2:], (None, None))
                if ch is None:
                    break
                x = ch[rng.choice(len(ch), p=pr)]
                if x == "$":
                    break
                s += x
            g = s[2:]
            if len(g) == L and g not in usadas:
                break
        else:
            continue
        usadas.add(g); out[g] = c
    return out


class Dic:
    def __init__(self, C: Counter, total: int):
        self.words, self.freq = [], []
        for L in range(3, LMAX + 1):
            for w, c in sorted(((w, c) for w, c in C.items() if len(w) == L and c >= 2), key=lambda x: -x[1])[:TOPW]:
                self.words.append(w); self.freq.append(c / total)
        self.freq = np.array(self.freq); self.byL, self.ex, self.wi = {}, {}, {}
        for L in range(3, LMAX + 1):
            I = np.array([i for i, w in enumerate(self.words) if len(w) == L])
            if not len(I):
                continue
            M = np.array([[langmodel.A2I[c] for c in self.words[i]] for i in I], np.int64)
            self.byL[L] = (I, M)
            k = M @ POW[:L]; o = np.argsort(k, kind="stable"); self.ex[L] = (k[o], I[o])
            kw = np.concatenate([k + (WILD - M[:, j]) * POW[j] for j in range(L)]); Iw = np.tile(I, L)
            o = np.argsort(kw, kind="stable"); self.wi[L] = (kw[o], Iw[o])

    @staticmethod
    def primero(keys, tabla):
        """-> (máscara de claves encontradas, índice de la primera palabra con esa clave)."""
        K, I = tabla; p = np.searchsorted(K, keys); p[p >= len(K)] = 0; m = K[p] == keys
        return m, I[p]


def dic_de(lang, variante, C=None, total=None):
    if C is None:
        tr, _ = corpus_train(lang)
        C = Counter(w for w in tr if all(c in langmodel.A2I for c in w)); total = len(tr)
    if variante:
        C = pseudo_palabras(C, 1000 + variante)
    return Dic(C, total)


# ---------------------------------------------------------------- Voynich (o texto cifrado del control)
class Texto:
    """words: lista de tuplas de unidades (None = ilegible). glifos: nº de glifos EVA de cada palabra (para elegir 6-8)."""
    def __init__(self, words, glifos, minL):
        C = Counter(w for w in words if w); G = {}
        for w, g in zip(words, glifos):
            if w:
                G[w] = g
        voc = sorted({u for w in C for u in w}); self.ix = {u: i for i, u in enumerate(voc)}; self.nu = len(voc); N = sum(C.values())
        self.V = [(w, c / N, np.array([self.ix[u] for u in w])) for w, c in C.most_common() if 6 <= G[w] <= 8 and c >= 5 and 3 <= len(w) <= LMAX]
        self.U = {}
        for L in range(minL, LMAX + 1):
            T = [w for w, c in C.items() if c >= 3 and len(w) == L]
            if T:
                self.U[L] = (T, np.array([[self.ix[u] for u in w] for w in T], np.int64))
        self.nU = sum(len(t) for t, _ in self.U.values())


def escala(K, tx: Texto, D: Dic):
    """Clave parcial K (unidad -> letra o -1) aplicada a las palabras de escalado: palabras distintas del diccionario con <= 1 letra libre o equivocada."""
    ids = []; cubiertas = 0
    for L, (T, M) in tx.U.items():
        if L not in D.ex:
            continue
        X = K[M]; unk = (X < 0).sum(1)
        A = X[unk == 0]
        if len(A):
            cubiertas += len(A); k = A @ POW[:L]; m, i = D.primero(k, D.ex[L]); ids += i[m].tolist(); rest = k[~m]; Ar = A[~m]
            for j in range(L):
                if not len(rest):
                    break
                m2, i2 = D.primero(rest + (WILD - Ar[:, j]) * POW[j], D.wi[L]); ids += i2[m2].tolist(); rest, Ar = rest[~m2], Ar[~m2]
        B = X[unk == 1]
        if len(B):
            cubiertas += len(B); B = np.where(B < 0, WILD, B); m, i = D.primero(B @ POW[:L], D.wi[L]); ids += i[m].tolist()
    return set(ids), cubiertas


def ataca(tx: Texto, D: Dic, top=15, verdad=None):
    """Todas las parejas V=W compatibles. -> puntuaciones (array), las mejores, y (si hay verdad) acierto de la clave en las mejores."""
    S, mejores = [], []
    for w, fr, v in tx.V:
        L = len(v)
        if L not in D.byL:
            continue
        I, M = D.byL[L]; ok = D.freq[I] >= 0.2 * fr
        for a in range(L):
            for b in range(a + 1, L):
                if v[a] == v[b]:
                    ok &= M[:, a] == M[:, b]
        for wi, row in zip(I[ok], M[ok]):
            K = np.full(tx.nu, -1, np.int64); K[v] = row
            if len(set(zip(v.tolist(), row.tolist()))) != len(set(v.tolist())):
                continue                                   # una unidad con dos letras distintas
            ids, cub = escala(K, tx, D); ids.discard(int(wi)); s = len(ids); S.append(s)
            if len(mejores) < top or s > mejores[-1][0]:
                r = [s, "".join(w) if isinstance(w[0], str) else "·".join(map(str, w)), D.words[wi], cub]
                if verdad is not None:
                    r.append(round(float(np.mean(verdad[v] == row)), 2))
                mejores.append(r); mejores.sort(key=lambda x: -x[0]); mejores = mejores[:top]
    S = np.array(S) if S else np.zeros(1)
    return S, mejores


def resumen(S, mejores):
    return {"parejas": int(len(S)), "max": int(S.max()), "p999": float(np.percentile(S, 99.9)), "media": round(float(S.mean()), 3),
            "top10": round(float(np.mean(sorted(S)[-10:])), 2), "mejores": mejores}


# ---------------------------------------------------------------- tareas
def guard():
    from voynich.gpu.safety import CpuGuard
    return CpuGuard(yaml.safe_load((ROOT / "config/search.yaml").read_text()).get("cpu_safety"), aux=True)


def tarea_voynich(args):
    cid, sch, sec, sm, lang = args
    if sm:
        os.environ["VMS_SIN_MAYUS"] = "1"
    else:
        os.environ.pop("VMS_SIN_MAYUS", None)
    from voynich import pareja as p
    from voynich.tokenize import tokenize
    t = time.time(); g = guard()
    W, G = [], []
    for ln in p.voynich_lines(sec):
        for w in ln:
            if w and "?" not in w:
                W.append(tuple(tokenize(w, sch))); G.append(len(tokenize(w, "glyph")))
            else:
                W.append(None); G.append(0)
    tx = Texto(W, G, SCHEMES[sch]); r = {"id": cid, "nV": len(tx.V), "nU": tx.nU}
    for var in range(NPSEUDO + 1):
        D = dic_de(lang, var); S, mej = ataca(tx, D); r["real" if var == 0 else f"pseudo{var}"] = resumen(S, mej)
        g.after_launch(time.time() - t, lambda: False)
    r["seg"] = round(time.time() - t); return r


def cifra_control(lang, nsym=30, ruido=0.02, seed=0, nw=35000):
    """Texto no visto -> palabras de símbolos (homofónico, 30 símbolos, 2 % estropeados). Devuelve palabras, glifos, clave verdadera, C/total de train."""
    tr, hold = corpus_train(lang); rng = np.random.default_rng(seed)
    hold = [w for w in hold if all(c in langmodel.A2I for c in w)][:nw]
    key = np.concatenate([rng.permutation(24), rng.integers(0, 24, nsym - 24)]); inv = [np.flatnonzero(key == c) for c in range(24)]
    W = []
    for w in hold:
        s = [int(rng.choice(inv[langmodel.A2I[c]])) for c in w]
        s = [int(rng.integers(nsym)) if rng.random() < ruido else x for x in s]
        W.append(tuple(s))
    return W, [len(w) for w in W], key


def tarea_cp(args):
    cid, lang, dlang, *extra = args
    seed, nw, ruido = extra if extra else (0, 35000, 0.02)
    t = time.time(); W, G, key = cifra_control(lang, seed=seed, nw=nw, ruido=ruido); tx = Texto(W, G, 5)
    verdad = np.array([key[int(u)] for u in sorted(tx.ix, key=lambda u: tx.ix[u])])   # unidad (índice) -> letra verdadera
    r = {"id": cid, "nV": len(tx.V), "nU": tx.nU}
    for var in range(NPSEUDO + 1):
        D = dic_de(dlang, var); S, mej = ataca(tx, D, verdad=verdad if dlang == lang else None); r["real" if var == 0 else f"pseudo{var}"] = resumen(S, mej)
    r["seg"] = round(time.time() - t); return r


def sustituto_b(k, seed, sch="glyph"):
    """CONTROL NEGATIVO (E95b): texto sintético que imita la sección B SIN significado: cadena de Markov de orden k sobre las unidades de las
    palabras de B (con frontera de palabra), mismo nº de palabras. Conserva las familias y terminaciones (-edy, -eedy) si k >= 2."""
    from voynich import pareja as p
    from voynich.tokenize import tokenize
    rng = np.random.default_rng(seed); W = []
    for ln in p.voynich_lines("B"):
        for w in ln:
            W.append(tuple(tokenize(w, sch)) if w and "?" not in w else None)
    T = defaultdict(Counter)
    for w in W:
        if w:
            s = ("#",) * k + w + ("#",)
            for i in range(k, len(s)):
                T[s[i - k:i]][s[i]] += 1
    P = {c: (list(n), np.array(list(n.values()), float) / sum(n.values())) for c, n in T.items()}
    out = []
    for w in W:
        if w is None:
            out.append(None); continue
        ctx, g = ("#",) * k, []
        while len(g) < 30:
            us, pr = P[ctx]; u = us[rng.choice(len(us), p=pr)]
            if u == "#":
                break
            g.append(u); ctx = (ctx + (u,))[-k:]
        out.append(tuple(g) if g else None)
    G = [len(w) if w else 0 for w in out]                     # en glyph, unidades = glifos
    return out, G


def tarea_neg(args):
    cid, k, seed, lang = args
    t = time.time(); g = guard(); W, G = sustituto_b(k, seed); tx = Texto(W, G, SCHEMES["glyph"]); r = {"id": cid, "nV": len(tx.V), "nU": tx.nU}
    for var in range(NPSEUDO + 1):
        D = dic_de(lang, var); S, mej = ataca(tx, D); r["real" if var == 0 else f"pseudo{var}"] = resumen(S, mej)
        g.after_launch(time.time() - t, lambda: False)
    r["seg"] = round(time.time() - t); return r


def informe():
    R = [json.loads(x) for x in OUT.read_text().splitlines()] if OUT.exists() else []
    o = ["# E95 · Palabras medianas (6-8 glifos) como cribs + escalado tolerante", "",
         "Por configuración: máximo de palabras distintas del diccionario que salen al aplicar SIN reajustar la clave parcial de una pareja V=W a las demás",
         "palabras (<= 1 letra libre o equivocada), con el diccionario REAL y con 2 pseudodiccionarios (mismo largo y frecuencia, palabras inventadas).",
         "Señal = el real supera claramente al mejor pseudo. «acierto» (solo control positivo) = fracción de la clave de la mejor pareja que es correcta.", "",
         "| id | V | U | parejas | máx real | máx pseudo | Δmáx | top10 real | top10 pseudo | mejor pareja (puntos, V = W, acierto) |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for r in sorted(R, key=lambda r: (not r["id"].startswith("cp/"), r["id"])):
        ps = [r[k] for k in r if k.startswith("pseudo")]; mp = max(x["max"] for x in ps); tp = max(x["top10"] for x in ps); b = r["real"]["mejores"][:1]
        o.append(f"| {r['id']} | {r['nV']} | {r['nU']} | {r['real']['parejas']} | {r['real']['max']} | {mp} | {r['real']['max'] - mp:+d} | {r['real']['top10']} | {tp} | "
                 + (f"{b[0][0]}, `{b[0][1]}` = {b[0][2]}" + (f", {b[0][4]}" if len(b[0]) > 4 else "") if b else "") + " |")
    vo = [r for r in R if not r["id"].startswith("cp/")]
    if vo:
        d = sorted(vo, key=lambda r: -(r["real"]["max"] - max(r[k]["max"] for k in r if k.startswith("pseudo"))))[:10]
        o += ["", "## Las 10 configuraciones del Voynich con más margen sobre los pseudodiccionarios", ""]
        for r in d:
            o.append(f"- {r['id']}: real {r['real']['max']} / pseudo {max(r[k]['max'] for k in r if k.startswith('pseudo'))}; mejores parejas: "
                     + "; ".join(f"{m[0]} `{m[1]}`={m[2]}" for m in r["real"]["mejores"][:5]))
    if OUT_NEG.exists():
        N = [json.loads(x) for x in OUT_NEG.read_text().splitlines()]
        o += ["", "## E95b · Control negativo: texto sintético que imita la sección B (Markov de orden k sobre glifos, sin significado)", "",
              "Si el margen real − pseudo de la sección B (+10/+14) sale también aquí, es un artefacto de la estructura de las palabras del Voynich.", "",
              "| id | V | U | máx real | máx pseudo | Δmáx | mejor pareja |", "|---|---|---|---|---|---|---|"]
        for r in sorted(N, key=lambda r: r["id"]):
            mp = max(r[k]["max"] for k in r if k.startswith("pseudo")); b = r["real"]["mejores"][0]
            o.append(f"| {r['id']} | {r['nV']} | {r['nU']} | {r['real']['max']} | {mp} | {r['real']['max'] - mp:+d} | {b[0]}, `{b[1]}` = {b[2]} |")
    (ROOT / "results/familias.md").write_text("\n".join(o) + "\n"); print("\n".join(o))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--cp", action="store_true"); ap.add_argument("--neg", action="store_true"); ap.add_argument("--procs", type=int, default=8)
    ap.add_argument("--informe", action="store_true"); ap.add_argument("--solo", default=""); a = ap.parse_args()
    if a.informe:
        informe(); sys.exit()
    if a.neg:
        OUT = OUT_NEG
    done = {json.loads(x)["id"] for x in OUT.read_text().splitlines()} if OUT.exists() else set()
    if a.neg:
        T = [(f"neg/m{k}/s{sd}/{l}", k, sd, l) for k in (1, 2, 3) for sd in (1, 2) for l in ("it", "gmh", "la", "osp_med")]; fn = tarea_neg
    elif a.cp:
        T = [(f"cp/{l}/{d}", l, d) for l, d in (("la", "la"), ("it", "it"), ("fr", "fr"), ("osp_xv", "osp_xv"), ("la", "it"), ("it", "la"))]
        T += [(f"cp/{l}/{l}/s{sd}/n{nw}/r{int(100*rz)}", l, l, sd, nw, rz) for l in ("la", "it", "fr", "dum") for sd in (1, 2) for nw, rz in ((11600, .02), (11600, .05))]
        T += [(f"cp/{l}/{d}/s1/n11600/r2", l, d, 1, 11600, .02) for l, d in (("fr", "dum"), ("dum", "fr"))]; fn = tarea_cp
    else:
        T = [(f"{s}/{sec}/{'sin' if sm else 'con'}/{l}", s, sec, sm, l) for s in SCHEMES for sec in "BA" for sm in (0, 1) for l in LANGS]; fn = tarea_voynich
    T = [t for t in T if t[0] not in done and a.solo in t[0]]
    print(f"{len(T)} tareas, {a.procs} procesos", flush=True)
    with Pool(a.procs) as pool:
        for r in pool.imap_unordered(fn, T):
            with OUT.open("a") as fh:
                fh.write(json.dumps(r, ensure_ascii=False) + "\n")
            print(f"{r['id']:28s} V={r['nV']} U={r['nU']} parejas={r['real']['parejas']} real máx {r['real']['max']} top10 {r['real']['top10']} | pseudo máx "
                  f"{max(r[k]['max'] for k in r if k.startswith('pseudo'))} | {r['seg']}s | {r['real']['mejores'][:2]}", flush=True)
            if (ROOT / "state/EMERGENCIA").exists():
                sys.exit("EMERGENCIA")
