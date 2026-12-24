"""Hipótesis "cada palabra del Voynich = 1-3 LETRAS" (E54, 2026-12-09).

Principio de la palabra = una letra, final (rima) = otra, con varias formas de escribir cada letra (homófonos);
las palabras que son solo rima = una letra. Es un homofónico con ~100-200 símbolos y UNA clave para todo el
manuscrito. Solver propio en C++ (cpu/pareja.cpp): el motor general se queda en 64 símbolos y 4096 glifos.

Lo que hizo falta para que el control positivo llegara al 100 % (E54):
  - cuadrigramas CONDICIONALES interpolados P(d|abc) y entropía −Σ c·log c con peso 1 (verosimilitud real);
    con bigramas la clave verdadera NO es el óptimo, y los cuadrigramas con suelo duro son demasiado abruptos;
  - reparto de letras POR TABLA (principio / final / sola): sin eso, todo cae en "principio = consonante, final = vocal".
"""
from __future__ import annotations

import ctypes
import hashlib
import os
import re
import subprocess
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

from . import langmodel

ROOT = Path(__file__).resolve().parent.parent
NL = langmodel.NL
_LIB = None
_LM: dict = {}


def compila(nombre: str):
    """Compila voynich/cpu/<nombre>.cpp (una vez por versión) y lo carga."""
    src = ROOT / "voynich" / "cpu" / f"{nombre}.cpp"
    so = ROOT / "state" / "build" / f"{nombre}_{hashlib.sha256(src.read_bytes()).hexdigest()[:12]}.so"
    if not so.exists():
        so.parent.mkdir(parents=True, exist_ok=True)
        tmp = so.with_suffix(".tmp.so")
        subprocess.run(["g++", "-O3", "-march=native", "-fPIC", "-shared", "-o", str(tmp), str(src)], check=True)
        tmp.replace(so)
    return ctypes.CDLL(str(so))


def lib():
    global _LIB
    if _LIB is None:
        _LIB = compila("pareja")
        f, v, i = ctypes.c_float, ctypes.c_void_p, ctypes.c_int
        _LIB.pareja_sa.restype = ctypes.c_double
        _LIB.pareja_sa.argtypes = [i, v, i, v, i, v, v, v, ctypes.c_long, f, f, f, f, ctypes.c_uint]
    return _LIB


def lang_model(lang: str) -> dict:
    """Modelo de la lengua + `cond`: log10 P(d|abc) interpolada (0,75·4 + 0,2·3 + resto), y `u` (letras)."""
    if lang not in _LM:
        lm = langmodel.load(ROOT / "data" / "lang" / lang)
        q = (10.0 ** lm["quad"].astype(float)).reshape((NL,) * 4)
        q = np.where(q <= q.min() * 1.5, 0, q)          # quita el suelo de los no vistos
        t = q.sum(0); b = t.sum(0); u = b.sum(0) / b.sum()
        c = lambda a: a / np.maximum(a.sum(-1, keepdims=True), 1e-12)  # noqa: E731
        P2 = 0.95 * c(b) + 0.05 * np.maximum(u, 1e-5)
        P4 = 0.75 * c(q) + 0.25 * (0.8 * c(t) + 0.2 * P2)
        lm["cond"] = np.ascontiguousarray(np.log10(P4).reshape(-1), np.float32)
        lm["u"] = np.maximum(u, 1e-5).astype(np.float32)
        _LM[lang] = lm
    return _LM[lang]


def solve(seq, cls, lm: dict, iters: int = 1_500_000, restarts: int = 8, threads: int = 8, T0: float = 30.0,
          T1: float = 1.0, klw: float = 1.0, wu: float = 0.0, seed: int = 0, init=None, scale: bool = True):
    """seq: símbolos (-1 = corte); cls: tabla de cada símbolo. [(puntuación, clave)] de mejor a peor.
    Las temperaturas son para ~37.000 símbolos / 165 tipos; se escalan con las apariciones medias por tipo."""
    seq, cls = np.ascontiguousarray(seq, np.int32), np.ascontiguousarray(cls, np.int32)
    nsym, u, Q = len(cls), lm["u"], lm["cond"]
    if scale:
        m = (seq >= 0).sum() / nsym / 190
        T0, T1 = max(T0 * m, 6.0), max(T1 * m, 0.3)
    p = u.astype(float) / u.astype(float).sum()
    L = lib()

    def one(r):
        rng = np.random.default_rng([seed, r])
        key = np.array(init, np.uint8) if init is not None else rng.choice(NL, nsym, p=p).astype(np.uint8)
        s = L.pareja_sa(len(seq), seq.ctypes.data, nsym, cls.ctypes.data, int(cls.max()) + 1, Q.ctypes.data,
                        u.ctypes.data, key.ctypes.data, iters, T0, T1, klw, wu, int(rng.integers(1, 2**31)))
        return s, key
    with ThreadPoolExecutor(threads) as ex:
        return sorted(ex.map(one, range(restarts)), key=lambda x: -x[0])


def leg(seq, key, lm: dict) -> float:
    """Legibilidad (0 = letras al azar, 1 = texto real); ignora las ventanas con cortes."""
    w = np.lib.stride_tricks.sliding_window_view(np.asarray(seq), 4)
    w = w[(w >= 0).all(1)]
    if not len(w):
        return float("nan")
    k = np.asarray(key, np.int64)[w]
    q = lm["quad"][((k[:, 0] * NL + k[:, 1]) * NL + k[:, 2]) * NL + k[:, 3]].mean()
    return float(langmodel.legibility(q, lm))


def agreement(seq, res, top: int = 4) -> float:
    """% de letras iguales entre la mejor clave y las siguientes. En los controles positivos -> 1,00."""
    s = np.asarray(seq); s = s[s >= 0]
    return float(np.mean([(res[0][1][s] == k[s]).mean() for _, k in res[1:top]]))


def text(seq, key) -> str:
    return "".join("·" if s < 0 else langmodel.ALPHABET[key[s]] for s in seq)


# ------------------------------------------------------------------ segmentación del Voynich
RIMA = re.compile(r"^(.*?)(e*[oa]?i*d?[ylrnmsog]?)$")
CABEZA = re.compile(r"^(qo|q|ol|al|o|y|l|s|d)(?=.)")
BANCO = re.compile(r"cth|ckh|cph|cfh|ch|sh|.")


def split_par(w):
    a, b = RIMA.match(w).groups()
    if not a:
        return [(2, b)]
    return [(0, a), (1, b)] if b else [(0, a)]


def split_tri(w):
    out = []
    for c, x in split_par(w):
        m = CABEZA.match(x) if c == 0 else None
        out += [(3, m.group()), (0, x[m.end():])] if m else [(c, x)]
    return out


def learn_split(words, max_units=4, rounds=25, alpha=200.0):
    """Corte principio+final aprendido (EM duro): maximiza P(principio)·P(final) con prior de longitud."""
    C = Counter(words)
    units = {w: BANCO.findall(w) for w in C}

    def opts(w):
        g = units[w]
        o = [(i, "".join(g[:i]), "".join(g[i:])) for i in range(len(g) + 1) if i <= max_units and len(g) - i <= max_units]
        return o or [(0, "", w)]
    cut = {w: opts(w)[len(opts(w)) // 2] for w in C}
    for _ in range(rounds):
        P, S = Counter(), Counter()
        for w, c in C.items():
            P[cut[w][1]] += c; S[cut[w][2]] += c
        n = sum(C.values())
        lp = lambda T, x: np.log10((T[x] + alpha * 20.0 ** -(len(x) + 1)) / (n + alpha))  # noqa: E731
        new = {w: max(opts(w), key=lambda o: lp(P, o[1]) + lp(S, o[2])) for w in C}
        if new == cut:
            break
        cut = new

    def f(w):
        _, a, b = cut[w]
        return [(0, a), (1, b)] if a and b else [(2, a or b)]
    return f


SPLITS = ("par", "tri", "apr", "palabra")       # + "esq:<esquema de tokenize.py>": grupo de glifos = letra (E56)


def _splitter(split, flat):
    return {"par": split_par, "tri": split_tri, "palabra": lambda w: [(0, w)]}.get(split) or \
        learn_split([w for w in flat if w])


def build(lines, split="par", direction="fwd", min_count=15):
    """lines: lista de líneas (listas de palabras EVA; None = ilegible). -> (seq, cls, vocab, pos de palabra)."""
    flat = [w for ln in lines for w in ln]
    if split.startswith("esq:"):
        from .tokenize import tokenize
        f = lambda w: [(0, x) for x in tokenize(w, split[4:])]  # noqa: E731
    else:
        f = _splitter(split, flat)
    toks = []                                   # palabra a palabra, en orden
    for w in flat:
        x = f(w) if w else [None]
        if direction in ("rev", "wordrev"):
            x = x[::-1]
        toks.append(x)
    if direction == "rev":
        toks = toks[::-1]
    cnt = Counter(t for x in toks for t in x if t)
    vocab = [t for t, c in cnt.most_common() if c >= min_count]
    idx = {t: i for i, t in enumerate(vocab)}
    cl = {c: i for i, c in enumerate(sorted({t[0] for t in vocab}))}
    seq = np.array([idx.get(t, -1) for x in toks for t in x], np.int32)
    ws = [np.array([idx.get(t, -1) for t in x], np.int32) for x in toks]
    return seq, np.array([cl[t[0]] for t in vocab], np.int32), vocab, ws


def control_seq(seq, ws, kind: str, seed: int):
    """wshuf: palabras barajadas en todo el texto (conserva las palabras). markov: cadena de orden 1 de símbolos."""
    rng = np.random.default_rng(seed)
    if kind == "wshuf":
        return np.concatenate([ws[i] for i in rng.permutation(len(ws))]).astype(np.int32)
    nxt: dict = {}
    for a, b in zip(seq[:-1], seq[1:]):
        nxt.setdefault(int(a), []).append(int(b))
    out = [int(seq[0])]
    for _ in range(len(seq) - 1):
        o = nxt.get(out[-1]) or [int(seq[0])]
        out.append(o[rng.integers(len(o))])
    return np.array(out, np.int32)


def fusiona(w: str, spec: str | None = None) -> str:
    """Alfabeto reducido (E69): VMS_FUSION="k=t,ch=sh,l=r,a=o,e+" escribe t como k, sh como ch... y colapsa series (e+ -> e).
    Glifos que se comportan como variantes de lo mismo (unirlos sube la información mutua entre palabras vecinas)."""
    spec = os.environ.get("VMS_FUSION", "") if spec is None else spec
    for op in filter(None, spec.split(",")):
        if op.endswith("+"):
            w = re.sub(re.escape(op[:-1]) + "+", op[:-1], w)
        else:
            a, b = op.split("=")
            w = w.replace(b, a)
    return w


def sufijo_fusion() -> str:
    """'' sin fusión; '_fus' si VMS_FUSION está puesto (los resultados van a otro .jsonl para no mezclarse ni saltarse).
    VMS_FUSION_SUF cambia ese sufijo (alfabeto ampliado de E92: '_fusx'); VMS_SIN_MAYUS=1 añade '_sm' (sin la letra alta inicial)."""
    return (("_lim" if os.environ.get("VMS_LIMPIO") else "")
            + (os.environ.get("VMS_FUSION_SUF", "_fus") if os.environ.get("VMS_FUSION") else "")
            + ("_sm" if os.environ.get("VMS_SIN_MAYUS") and not os.environ.get("VMS_LIMPIO") else ""))


def voynich_lines(section: str) -> list:
    if os.environ.get("VMS_LIMPIO"):              # E73: texto sin las manías del escriba (limpia.py)
        from .limpia import lineas
        return [[fusiona(w) if re.fullmatch("[a-z]+", w) else None for w in ws] for ws in lineas(section)]
    if os.environ.get("VMS_SIN_MAYUS"):           # decisión 16: solo sin la letra alta inicial de párrafo (VMS_LIMPIO ya la quita)
        from .limpia import lineas
        return [[fusiona(w) if re.fullmatch("[a-z]+", w) else None for w in ws] for ws in lineas(section, limpio=False, sin_mayus=True)]
    from .search import pages
    out = []
    for p in pages().values():
        if p.illustration == "combo" or (section in "AB" and p.currier != section):
            continue
        for ln in p.lines:
            out.append([fusiona(w) if re.fullmatch("[a-z]+", w) else None for w in ln.replace(",", ".").split(".") if w])
    return out


# ------------------------------------------------------------------ control positivo
def encrypt(letters, nword: int, rng, npre=100, nsuf=50, nuni=15, p1=0.15, noise=0.0, err=0.0):
    """Cifra como la hipótesis: cada palabra = 1 letra (prob. p1, tabla 'sola') o 2 (principio + final), con homófonos
    de uso desigual. noise = fracción de símbolos ilegibles (cortes); err = fracción sustituida por otro símbolo
    (palabras mal troceadas)."""
    freq = np.bincount(letters, minlength=NL) + 1.0
    off, tabs = 0, []
    for m in (npre, nsuf, nuni):
        n = np.zeros(NL, int)
        n[np.argsort(-freq)[:m]] = 1             # tabla corta: solo las letras frecuentes
        for _ in range(m - n.sum()):
            n[np.argmax(freq / np.maximum(n, 1) * (n > 0))] += 1
        t = []
        for k in n:
            t.append((np.arange(off, off + k), rng.dirichlet(np.ones(k)) if k else None)); off += k
        tabs.append(t)
    truth = np.full(off, 255, np.uint8)
    for t in tabs:
        for a in range(NL):
            truth[t[a][0]] = a
    out, i = [], 0
    pick = lambda t, a: rng.choice(t[a][0], p=t[a][1])  # noqa: E731
    for _ in range(nword):
        if i + 2 > len(letters):
            break
        a, b = letters[i], letters[i + 1]
        if (rng.random() < p1 and len(tabs[2][a][0])) or not len(tabs[0][a][0]) or not len(tabs[1][b][0]):
            t = tabs[2] if len(tabs[2][a][0]) else tabs[0]
            if len(t[a][0]):
                out.append(pick(t, a))
            i += 1
        else:
            out += [pick(tabs[0], a), pick(tabs[1], b)]; i += 2
    seq = np.array(out, np.int32)
    e = rng.random(len(seq)) < err
    seq[e] = rng.permutation(seq)[e]
    seq[rng.random(len(seq)) < noise] = -1
    return seq, truth, np.array([0] * npre + [1] * nsuf + [2] * nuni, np.int32)


def control(lang="la", solve_lang=None, nword=20000, seed=1, noise=0.15, err=0.0, npre=100, nsuf=50, nuni=15, p1=0.15,
            **kw) -> dict:
    """Control positivo con el 10 % final del corpus (fuera del entrenamiento)."""
    lm = lang_model(solve_lang or lang)
    words = (ROOT / "data" / "lang" / lang / "corpus.txt").read_text().split()
    ids = langmodel.to_ids("".join(words[int(len(words) * 0.9):])).astype(np.int64)
    seq, truth, cls = encrypt(ids, nword, np.random.default_rng(seed), npre, nsuf, nuni, p1, noise, err)
    res = solve(seq, cls, lm, seed=seed, **kw)
    s = seq[seq >= 0]
    return {"n": len(seq), "acc": [float((k[s] == truth[s]).mean()) for _, k in res], "agree": agreement(seq, res),
            "leg": leg(seq, res[0][1], lm), "text": text(seq, res[0][1])[:120], "truth": text(seq, truth)[:120]}
