"""Hipótesis de los ANILLOS (usuario, 2026-12-06): César que gira por palabra, 1-4 anillos.

Modelo: anillo exterior = glifos del Voynich en orden desconocido; interior = alfabeto ORDENADO (24
letras, i=j, u=v); gira k pasos por palabra del manuscrito.
    letra(g, j) = (pos[g] + k·j + off[j mod n] + k2·(j div 24)) mod 24
  pos: alt  -> n anillos que se alternan por palabra, cada uno con su desfase (off[0]=0)
  pos: odo  -> cuentakilómetros: el 2º anillo avanza k2 pasos por cada vuelta del primero
  mode mono -> cada posición del anillo tiene UN glifo; homo -> varios glifos por posición
               ("derivaciones elegantes" de un mismo símbolo)
Ataque: backtracking por palabras con poda guiado por diccionario (voynich/cpu/rings.cpp). Las
incógnitas k, desfases y k2 se ramifican dentro del árbol. Evaluación con la misma legibilidad y
word_z que el resto del proyecto y SIEMPRE frente a controles markov1 (texto sintético con las
mismas transiciones y longitudes de palabra) resueltos con el mismo solver.
"""
from __future__ import annotations

import ctypes
import hashlib
import json
import subprocess
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

from . import langmodel, scoring
from .ciphers import substitution

ROOT = Path(__file__).resolve().parent.parent
HERE = Path(__file__).resolve().parent / "cpu"
NL, MAXG, MAXL = 24, 64, 16
WB = substitution.WB

_LIB = None


def lib():
    global _LIB
    if _LIB is None:
        src = HERE / "rings.cpp"
        h = hashlib.sha256(src.read_bytes()).hexdigest()[:12]
        so = ROOT / "state" / "build" / f"rings_{h}.so"
        if not so.exists():
            so.parent.mkdir(parents=True, exist_ok=True)
            tmp = so.with_suffix(".tmp.so")
            subprocess.run(["g++", "-O3", "-march=native", "-fPIC", "-shared", "-o", str(tmp),
                            str(src)], check=True)
            tmp.replace(so)
        _LIB = ctypes.CDLL(str(so))
        _LIB.ring_solve.restype = ctypes.c_float
    return _LIB


# ---------------------------------------------------------------- diccionario
_DICT: dict = {}


def dictionary(lang: str, size: int = 5000):
    """Las `size` formas más frecuentes del corpus, por longitud, ordenadas por frecuencia."""
    if (lang, size) in _DICT:
        return _DICT[(lang, size)]
    words = (ROOT / "data" / "lang" / lang / "corpus.txt").read_text().split()
    c = Counter(words)
    tot = sum(c.values())
    by_len: dict[int, list] = {}
    for w, n in c.most_common():
        ids = langmodel.to_ids(w)
        if len(ids) != len(w) or not 1 <= len(ids) < MAXL:
            continue
        if sum(len(v) for v in by_len.values()) >= size:
            break
        by_len.setdefault(len(ids), []).append((ids, np.log10(n / tot)))
    dcount = np.zeros(MAXL, np.int32); doff = np.zeros(MAXL, np.int32); lpoff = np.zeros(MAXL, np.int32)
    let, lp = [], []
    for L in range(1, MAXL):
        ws = by_len.get(L, [])
        dcount[L], doff[L], lpoff[L] = len(ws), sum(len(x) for x in let), len(lp)
        for ids, p in ws:
            let.append(np.asarray(ids, np.uint8)); lp.append(p)
    d = (dcount, doff, lpoff, np.concatenate(let).astype(np.uint8), np.asarray(lp, np.float32))
    _DICT[(lang, size)] = d
    return d


# ---------------------------------------------------------------- solver
def _p(a):
    return ctypes.c_void_p(np.ascontiguousarray(a).ctypes.data)


def solve(words: list[list[int]], ntok: int, lang: str, nrings: int = 1, odo: bool = False,
          injective: bool = True, beam: int = 4096, per_parent: int = 16, skip_pen: float = 5.0,
          max_words: int = 250, fixed_k: int = 0):
    ws = [w for w in words if w][:max_words]
    wlen = np.array([len(w) for w in ws], np.int32)
    woff = np.concatenate([[0], np.cumsum(wlen)[:-1]]).astype(np.int32)
    gl = np.array([g for w in ws for g in w], np.uint8)
    dcount, doff, lpoff, dlet, dlogp = dictionary(lang)
    key = np.full(MAXG, 255, np.uint8)
    params = np.zeros(6, np.int32)
    # anillos alternos: primero todas las palabras del anillo 0 (fijan k y casi todos los glifos),
    # después las de cada anillo siguiente (su desfase sale enseguida)
    order = np.array(sorted(range(len(ws)), key=lambda j: (j % nrings, j)) if (nrings > 1 and not odo)
                     else range(len(ws)), np.int32)
    keep = [order, wlen, woff, gl, dcount, doff, lpoff, dlet, dlogp, key, params]  # vivos durante la llamada
    score = lib().ring_solve(
        ctypes.c_int(len(ws)), _p(order), _p(woff), _p(wlen), _p(gl), ctypes.c_int(min(ntok, MAXG)),
        ctypes.c_int(nrings), ctypes.c_int(int(odo)), ctypes.c_int(int(injective)), ctypes.c_int(fixed_k),
        _p(dcount), _p(doff), _p(lpoff), _p(dlet), _p(dlogp),
        ctypes.c_int(beam), ctypes.c_int(per_parent), ctypes.c_float(skip_pen), _p(key), _p(params))
    del keep
    return float(score), key, {"k": int(params[0]), "k2": int(params[1]),
                               "off": [int(x) for x in params[2:2 + 4]]}


def shift(j: int, prm: dict, nrings: int, odo: bool) -> int | None:
    s = 0
    if j % NL:
        if prm["k"] == 255:
            return None
        s += prm["k"] * j
    if not odo and nrings > 1 and j % nrings:
        o = prm["off"][j % nrings]
        if o == 255:
            return None
        s += o
    if odo and j >= NL:
        if prm["k2"] == 255:
            return None
        s += prm["k2"] * (j // NL)
    return s % NL


def decrypt(words, key, prm, nrings, odo) -> list[list[int]]:
    """Palabras descifradas (letras 0..23); glifos sin asignar o palabras sin parámetro -> se omiten."""
    out = []
    for j, w in enumerate(words):
        s = shift(j, prm, nrings, odo)
        out.append([] if s is None else [(int(key[g]) + s) % NL for g in w if g < MAXG and key[g] != 255])
    return out


def encrypt(plain_words: list[list[int]], rng, nrings=1, odo=False, k=None, ntok=24):
    """Cifra con anillos (para el control positivo). Devuelve palabras de glifos y la clave."""
    pos = rng.permutation(NL)            # pos[g]
    glyph_at = np.argsort(pos)           # glifo en cada posición
    k = k or int(rng.integers(1, NL))
    prm = {"k": k, "k2": int(rng.integers(0, NL)) if odo else 0,
           "off": [0] + [int(x) for x in rng.integers(0, NL, 3)] if (nrings > 1 and not odo) else [0, 0, 0, 0]}
    out = []
    for j, w in enumerate(plain_words):
        s = shift(j, prm, nrings, odo)
        out.append([int(glyph_at[(l - s) % NL]) for l in w])
    return out, pos, prm


def selftest(lang="la_rit", nrings=1, odo=False, nwords=300, beam=4096, seed=0):
    rng = np.random.default_rng(seed)
    corpus = (ROOT / "data" / "lang" / lang / "corpus.txt").read_text().split()
    a = int(len(corpus) * 0.9)  # tramo final del corpus
    plain = [langmodel.to_ids(w) for w in corpus[a:a + nwords]]
    plain = [list(map(int, p)) for p in plain if len(p)]
    ct, pos, prm = encrypt(plain, rng, nrings, odo)
    t = time.time()
    score, key, got = solve(ct, NL, lang, nrings, odo, True, beam)
    dec = decrypt(ct, key, got, nrings, odo)
    ok = sum(a == b for p, d in zip(plain, dec) if len(p) == len(d) for a, b in zip(p, d))
    tot = sum(len(p) for p in plain)
    print(f"[anillos {lang} n={nrings} {'odo' if odo else 'alt'} beam={beam}] acierto={100*ok/tot:.1f}%  "
          f"k real={prm['k']} hallado={got['k']}  {time.time()-t:.1f}s")
    print("   original  :", substitution.ids_to_str([l for p in plain[:25] for l in p]))
    print("   recuperado:", substitution.ids_to_str([l for d in dec[:25] for l in d]))
    return ok / tot


# ---------------------------------------------------------------- campaña (cola SQLite)
def page_words(r) -> tuple[list[list[int]], int, list[str]]:
    from .search import ciphertext
    ct, vocab, _ = ciphertext(r["page"], r["scheme"], r["direction"], "none", r["mode"],
                              r["control"], r["seed"], "anagram", "none", "none")
    words, cur = [], []
    for t in ct:
        if t == WB:
            if cur:
                words.append(cur); cur = []
        else:
            cur.append(int(t))
    if cur:
        words.append(cur)
    return words, len(vocab), vocab


def _solve_job(r, cfg):
    words, ntok, vocab = page_words(r)
    nrings, odo = int(r["period"]), r["pos"] == "odo"
    score, key, prm = solve(words, ntok, r["lang"], nrings, odo, r["mode"] == "mono",
                            beam=cfg.get("beam", 4096), per_parent=cfg.get("per_parent", 16),
                            skip_pen=cfg.get("skip_pen", 5.0), max_words=cfg.get("max_words", 250))
    return r, words, ntok, vocab, score, key, prm


def run(campaign: str, threads: int = 22, stop=None):
    """Ejecuta los trabajos pendientes de la campaña de anillos (trabajador CPU)."""
    from .search import db, evaluate_findings, load_cfg, load_lms
    cfg_all = load_cfg("search")
    cfg = cfg_all["campaigns"][campaign]
    con = db()
    with con:
        con.execute("UPDATE jobs SET status='pending' WHERE status='running' AND campaign=? "
                    "AND worker='cpu'", (campaign,))
    lms: dict = {}
    while not (stop and stop()):
        con.execute("BEGIN IMMEDIATE")
        rows = con.execute("SELECT * FROM jobs WHERE status='pending' AND campaign=? ORDER BY id LIMIT ?",
                           (campaign, threads * 4)).fetchall()
        con.executemany("UPDATE jobs SET status='running', worker='cpu', started=? WHERE id=?",
                        [(time.time(), r["id"]) for r in rows])
        con.commit()
        if not rows:
            print("No quedan trabajos pendientes.")
            break
        for l in {r["lang"] for r in rows} - lms.keys():
            lms.update(load_lms([l]))
        t = time.time()
        with ThreadPoolExecutor(threads) as ex:  # ctypes suelta el GIL: un trabajo por hilo
            res = list(ex.map(lambda r: _solve_job(r, cfg), rows))
        with con:
            for r, words, ntok, vocab, score, key, prm in res:
                nrings, odo = int(r["period"]), r["pos"] == "odo"
                dec = decrypt(words, key, prm, nrings, odo)
                plain = np.array([l for d in dec for l in d], np.uint8)
                lm = lms[r["lang"]]
                ev = scoring.evaluate(plain, lm, cfg_all["engine"]["kl_weight"], 0.0)
                matched = sum(1 for d in dec if d)
                con.execute(
                    "INSERT OR REPLACE INTO results VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                    (r["id"], score, ev["mean_quad"], ev["legibility"], 0.0, 0.0, matched, ntok,
                     len(plain), ev["kl"], json.dumps([int(x) for x in key[:ntok]]), json.dumps(prm),
                     json.dumps(vocab), substitution.ids_to_str(plain), json.dumps(ev["words"]),
                     ev["word_z"], ev["long_hits"]))
                con.execute("UPDATE jobs SET status='done', finished=? WHERE id=?", (time.time(), r["id"]))
        evaluate_findings(con, cfg_all)
        print(f"  {len(rows)} trabajos en {time.time()-t:.1f}s", flush=True)
