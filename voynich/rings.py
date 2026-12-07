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
        for fn in ("ring_solve", "ring_stream_solve", "ring_invariant_sa"):
            getattr(_LIB, fn).restype = ctypes.c_float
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
          max_words: int = 250, fixed_k: int = 0, every: int = 1):
    ws = [w for w in words if w][:max_words]
    wlen = np.array([len(w) for w in ws], np.int32)
    woff = np.concatenate([[0], np.cumsum(wlen)[:-1]]).astype(np.int32)
    gl = np.array([g for w in ws for g in w], np.uint8)
    dcount, doff, lpoff, dlet, dlogp = dictionary(lang)
    key = np.full(MAXG, 255, np.uint8)
    params = np.zeros(6, np.int32)
    # anillos alternos: primero todas las palabras del anillo 0 (fijan k y casi todos los glifos),
    # después las de cada anillo siguiente (su desfase sale enseguida)
    order = np.array(sorted(range(len(ws)), key=lambda j: ((j // every) % nrings, j)) if (nrings > 1 and not odo)
                     else range(len(ws)), np.int32)
    keep = [order, wlen, woff, gl, dcount, doff, lpoff, dlet, dlogp, key, params]  # vivos durante la llamada
    score = lib().ring_solve(
        ctypes.c_int(len(ws)), _p(order), _p(woff), _p(wlen), _p(gl), ctypes.c_int(min(ntok, MAXG)),
        ctypes.c_int(nrings), ctypes.c_int(int(odo)), ctypes.c_int(int(injective)), ctypes.c_int(fixed_k), ctypes.c_int(every),
        _p(dcount), _p(doff), _p(lpoff), _p(dlet), _p(dlogp),
        ctypes.c_int(beam), ctypes.c_int(per_parent), ctypes.c_float(skip_pen), _p(key), _p(params))
    del keep
    return float(score), key, {"k": int(params[0]), "k2": int(params[1]),
                               "off": [int(x) for x in params[2:2 + 4]]}


def shift(j: int, prm: dict, nrings: int, odo: bool, every: int = 1, M: int = NL) -> int | None:
    q = j // every
    r = q % nrings if (not odo and nrings > 1) else 0
    s = 0
    if (q - r) % M:  # desfase del anillo r medido en su primera palabra (ver rings.cpp)
        if prm["k"] == 255:
            return None
        s += prm["k"] * (q - r)
    if r:
        o = prm["off"][r]
        if o == 255:
            return None
        s += o
    if odo and q >= M:
        if prm["k2"] == 255:
            return None
        s += prm["k2"] * (q // M)
    return s % M


def decrypt(words, key, prm, nrings, odo, every=1) -> list[list[int]]:
    """Palabras descifradas (letras 0..23); glifos sin asignar o palabras sin parámetro -> se omiten."""
    out = []
    for j, w in enumerate(words):
        s = shift(j, prm, nrings, odo, every)
        out.append([] if s is None else [(int(key[g]) + s) % NL for g in w if g < MAXG and key[g] != 255])
    return out


def encrypt(plain_words: list[list[int]], rng, nrings=1, odo=False, k=None, ntok=24, every=1):
    """Cifra con anillos (para el control positivo). Devuelve palabras de glifos y la clave."""
    pos = rng.permutation(NL)            # pos[g]
    glyph_at = np.argsort(pos)           # glifo en cada posición
    k = k or int(rng.integers(1, NL))
    prm = {"k": k, "k2": int(rng.integers(0, NL)) if odo else 0,
           "off": [0] + [int(x) for x in rng.integers(0, NL, 3)] if (nrings > 1 and not odo) else [0, 0, 0, 0]}
    out = []
    for j, w in enumerate(plain_words):
        s = shift(j, prm, nrings, odo, every)
        out.append([int(glyph_at[(l - s) % NL]) for l in w])
    return out, pos, prm


def selftest(lang="la_rit", nrings=1, odo=False, nwords=300, beam=4096, seed=0, every=1):
    rng = np.random.default_rng(seed)
    corpus = (ROOT / "data" / "lang" / lang / "corpus.txt").read_text().split()
    a = int(len(corpus) * 0.9)  # tramo final del corpus
    plain = [langmodel.to_ids(w) for w in corpus[a:a + nwords]]
    plain = [list(map(int, p)) for p in plain if len(p)]
    ct, pos, prm = encrypt(plain, rng, nrings, odo, every=every)
    t = time.time()
    score, key, got = solve(ct, NL, lang, nrings, odo, True, beam, every=every)
    dec = decrypt(ct, key, got, nrings, odo, every)
    ok = sum(a == b for p, d in zip(plain, dec) if len(p) == len(d) for a, b in zip(p, d))
    tot = sum(len(p) for p in plain)
    print(f"[anillos {lang} n={nrings} {'odo' if odo else 'alt'} cada {every} beam={beam}] acierto={100*ok/tot:.1f}%  "
          f"k real={prm['k']} hallado={got['k']}  {time.time()-t:.1f}s")
    print("   original  :", substitution.ids_to_str([l for p in plain[:25] for l in p]))
    print("   recuperado:", substitution.ids_to_str([l for d in dec[:25] for l in d]))
    return ok / tot


# ---------------------------------------------------------------- espacio CIFRADO (huecos falsos)
SPACE, MS = 24, 25  # anillo de 25 casillas: abc…z (24) + ESPACIO


def stream_encrypt(plain_words, rng, nrings=1, odo=False, every=1):
    """Texto continuo de glifos: cada palabra cifrada + el glifo que en ese momento cae en ESPACIO;
    el anillo gira tras cada espacio. Glifos 0..24."""
    pos = rng.permutation(MS)
    glyph_at = np.argsort(pos)
    prm = {"k": int(rng.integers(1, MS)), "k2": int(rng.integers(0, MS)) if odo else 0,
           "off": [0] + [int(x) for x in rng.integers(0, MS, 3)] if (nrings > 1 and not odo) else [0, 0, 0, 0]}
    ct = []
    for j, w in enumerate(plain_words):
        s = shift(j, prm, nrings, odo, every, MS)
        ct += [int(glyph_at[(l - s) % MS]) for l in w] + [int(glyph_at[(SPACE - s) % MS])]
    return ct, pos, prm


def stream_decrypt(ct, key, prm, nrings, odo, every=1) -> list[list[int]]:
    words, cur, w = [], [], 0
    for g in ct:
        s = shift(w, prm, nrings, odo, every, MS)
        if s is None:
            break
        if g >= MAXG or key[g] == 255:
            continue
        sym = (int(key[g]) + s) % MS
        if sym == SPACE:
            words.append(cur); cur = []; w += 1
        else:
            cur.append(sym)
    if cur:
        words.append(cur)
    return words


def stream_solve(ct, ntok, lang, nrings=1, odo=False, injective=True, beam=2048, per_parent=12,
                 skip_pen=1.5, max_skip=8, max_glyphs=1200, fixed_k=0, every=1, init_key=None):
    ct = np.asarray(ct[:max_glyphs], np.uint8)
    ik = None if init_key is None else np.ascontiguousarray(init_key, np.uint8)
    dcount, doff, lpoff, dlet, dlogp = dictionary(lang)
    key = np.full(MAXG, 255, np.uint8)
    params = np.zeros(6, np.int32)
    keep = [ct, dcount, doff, lpoff, dlet, dlogp, key, params]
    score = lib().ring_stream_solve(
        ctypes.c_int(len(ct)), _p(ct), ctypes.c_int(min(ntok, MAXG)), ctypes.c_int(nrings),
        ctypes.c_int(int(odo)), ctypes.c_int(int(injective)), ctypes.c_int(fixed_k), ctypes.c_int(every),
        _p(dcount), _p(doff), _p(lpoff), _p(dlet), _p(dlogp), ctypes.c_int(beam),
        ctypes.c_int(per_parent), ctypes.c_float(skip_pen), ctypes.c_int(max_skip),
        ctypes.c_void_p(None) if ik is None else _p(ik), _p(key), _p(params))
    del keep, ik
    return float(score), key, {"k": int(params[0]), "k2": int(params[1]),
                               "off": [int(x) for x in params[2:6]]}


_Q25: dict = {}


import threading  # noqa: E402
_Q25_LOCK = threading.Lock()


def quad25(lang: str) -> np.ndarray:
    """log10 P conjunta de cuadrigramas CON espacio (25 símbolos), suelo bajo para no vistos.
    Con cerrojo y escritura atómica: 22 hilos pedían a la vez el mismo fichero y uno lo leía a medio
    escribir (E45)."""
    with _Q25_LOCK:
        return _quad25_unlocked(lang)


def _quad25_unlocked(lang: str) -> np.ndarray:
    if lang in _Q25:
        return _Q25[lang]
    f = ROOT / "data" / "lang" / lang / "quad25.npy"
    if f.exists():
        q = np.load(f)
        if q.size == MS ** 4:
            _Q25[lang] = q
            return q
    toks = []
    for w in (ROOT / "data" / "lang" / lang / "corpus.txt").read_text().split():
        ids = langmodel.to_ids(w)
        if len(ids):
            toks += list(map(int, ids)) + [SPACE]
    t = np.asarray(toks, np.int64)
    idx = ((t[:-3] * MS + t[1:-2]) * MS + t[2:-1]) * MS + t[3:]
    c = np.bincount(idx, minlength=MS ** 4).astype(np.float64)
    q = np.log10(np.maximum(c, 0.01) / c.sum()).astype(np.float32)
    tmp = f.with_name(f.stem + ".tmp.npy")
    np.save(tmp, q)
    tmp.replace(f)  # escritura atómica
    _Q25[lang] = q
    return q


_D25: dict = {}


def diff25(lang: str) -> np.ndarray:
    """Tabla de patrones de diferencias: D[d1,d2,d3] = log10 Σ_s P4(s, s+d1, s+d1+d2, s+d1+d2+d3)."""
    with _Q25_LOCK:
        if lang in _D25:
            return _D25[lang]
    q = quad25(lang)
    with _Q25_LOCK:
      if lang not in _D25:
        P = 10.0 ** q.astype(np.float64).reshape(MS, MS, MS, MS)
        D = np.zeros((MS, MS, MS))
        a = np.arange(MS)
        for d1 in range(MS):
            b = (a + d1) % MS
            for d2 in range(MS):
                c = (b + d2) % MS
                for d3 in range(MS):
                    D[d1, d2, d3] = P[a, b, c, (c + d3) % MS].sum()
        _D25[lang] = np.log10(D).astype(np.float32).ravel()
    return _D25[lang]


def invariant_sa(ct, ntok, lang, injective=True, iters=100000, restarts=12, seed=0, max_glyphs=1500,
                 T0=40.0, beam=2000, nbeam=8):
    """FASE 1: orden del anillo exterior con la puntuación invariante al giro (ver rings.cpp):
    árbol con poda (glifos por frecuencia) -> las `nbeam` mejores ramas se refinan con recocido, más
    `restarts - nbeam` recocidos desde cero. Se queda la mejor."""
    ct = np.asarray(ct[:max_glyphs], np.uint8)
    q = diff25(lang)
    G = min(ntok, MAXG)
    freq = np.bincount(ct, minlength=G)[:G]
    order = np.array([g for g in np.argsort(-freq, kind="stable") if freq[g] > 0][:MS], np.int32)
    init = np.full((nbeam, MAXG), 0x80, np.uint8)
    lib().ring_invariant_beam.restype = ctypes.c_int
    k = lib().ring_invariant_beam(ctypes.c_int(len(ct)), _p(ct), ctypes.c_int(G), _p(q), ctypes.c_int(MS),
                                  _p(order), ctypes.c_int(len(order)), ctypes.c_int(beam),
                                  ctypes.c_int(nbeam), _p(init))
    if not injective:  # homofónico: los glifos que no caben en el anillo se colocan al azar
        rng = np.random.default_rng(seed)
        for r in range(k):
            for g in range(G):
                if init[r, g] == 0x80 and freq[g] > 0:
                    init[r, g] = rng.integers(0, MS)
    pos = np.zeros(MAXG, np.uint8)
    keep = [ct, q, pos, init, order]
    sc = lib().ring_invariant_sa(ctypes.c_int(len(ct)), _p(ct), ctypes.c_int(G), _p(q),
                                 ctypes.c_int(MS), ctypes.c_int(int(injective)), ctypes.c_int(iters),
                                 ctypes.c_int(max(restarts, k)), ctypes.c_uint(seed), ctypes.c_float(T0),
                                 _p(init), ctypes.c_int(k), _p(pos))
    del keep
    return float(sc), pos


def stream_attack(ct, ntok, lang, nrings=1, odo=False, injective=True, every=1, seed=0,
                  iters=100000, restarts=12, beam=256):
    """Ataque en dos fases al espacio cifrado: 1) anillo por recocido invariante; 2) giro global c
    (25) + paso, desfases y segmentación con el solver de flujo partiendo de ese anillo."""
    inv, pos = invariant_sa(ct, ntok, lang, injective, iters, restarts, seed)
    best = None
    for c in range(MS):
        ik = np.where(pos < MS, (pos.astype(np.int32) + c) % MS, 255).astype(np.uint8)
        sc, key, prm = stream_solve(ct, ntok, lang, nrings, odo, injective, beam=beam, per_parent=4,
                                    every=every, init_key=ik)
        if best is None or sc > best[0]:
            best = (sc, key, prm)
    return best[0], best[1], best[2], inv


def stream_selftest(lang="la_rit", nrings=1, odo=False, nwords=200, beam=2048, seed=0, every=1):
    rng = np.random.default_rng(seed)
    corpus = (ROOT / "data" / "lang" / lang / "corpus.txt").read_text().split()
    a = int(len(corpus) * 0.9)
    plain = [list(map(int, langmodel.to_ids(w))) for w in corpus[a:a + nwords]]
    plain = [p for p in plain if p]
    ct, pos, prm = stream_encrypt(plain, rng, nrings, odo, every)
    t = time.time()
    score, key, got, inv = stream_attack(ct, MS, lang, nrings, odo, True, every, seed)
    dec = stream_decrypt(ct, key, got, nrings, odo, every)
    flat_p = [l for p in plain for l in p]
    flat_d = [l for d in dec for l in d]
    ok = sum(a == b for a, b in zip(flat_p, flat_d))
    print(f"[anillos ESPACIO CIFRADO {lang} n={nrings} {'odo' if odo else 'alt'} cada {every} beam={beam}] "
          f"acierto={100*ok/len(flat_p):.1f}%  k real={prm['k']} hallado={got['k']}  {time.time()-t:.1f}s")
    print("   original  :", " ".join(substitution.ids_to_str(p) for p in plain[:14]))
    print("   recuperado:", " ".join(substitution.ids_to_str(d) for d in dec[:14]))
    return ok / len(flat_p)


def parse_pos(pos: str):
    """'alt' | 'odo' | 'alt:e3' | 'esp:alt' | 'esp:odo:e2' -> (espacio_cifrado, odo, every)"""
    parts = pos.split(":")
    stream = parts[0] == "esp"
    if stream:
        parts = parts[1:]
    odo = parts[0] == "odo"
    every = int(parts[1][1:]) if len(parts) > 1 else 1
    return stream, odo, every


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
    """Resuelve un trabajo de anillos. Devuelve (r, palabras descifradas, ntok, vocab, score, key, prm)."""
    stream, odo, every = parse_pos(r["pos"])
    nrings = int(r["period"])
    if stream:  # espacio cifrado, huecos falsos: texto continuo
        from .search import ciphertext
        ct, vocab, _ = ciphertext(r["page"], r["scheme"], r["direction"], "none", r["mode"],
                                  r["control"], r["seed"])
        ct = ct[:cfg.get("max_glyphs", 1500)]
        score, key, prm, _inv = stream_attack(ct, len(vocab), r["lang"], nrings, odo,
                                              r["mode"] == "mono", every, seed=r["seed"] & 0xFFFF)
        dec = stream_decrypt(ct, key, prm, nrings, odo, every)
        return r, dec, len(vocab), vocab, score, key, prm
    words, ntok, vocab = page_words(r)
    score, key, prm = solve(words, ntok, r["lang"], nrings, odo, r["mode"] == "mono",
                            beam=cfg.get("beam", 4096), per_parent=cfg.get("per_parent", 16),
                            skip_pen=cfg.get("skip_pen", 5.0), max_words=cfg.get("max_words", 250),
                            every=every)
    return r, decrypt(words, key, prm, nrings, odo, every), ntok, vocab, score, key, prm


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
    from .gpu.safety import cpu_temp
    cs = cfg_all.get("cpu_safety") or {}
    tmax, tres = int(cs.get("max_temp", 82)), int(cs.get("resume_temp", 72))
    while not (stop and stop()):
        t = cpu_temp()  # guardián térmico (las campañas de anillos no pasan por CpuGuard: E36)
        if t is not None and t >= tmax:
            print(f"[cpu-guard] {t}°C >= {tmax}°C: pausa hasta {tres}°C", flush=True)
            while not (stop and stop()):
                time.sleep(2)
                t = cpu_temp()
                if t is None or t <= tres:
                    print(f"[cpu-guard] {t}°C: reanudando", flush=True)
                    break
            continue
        con.execute("BEGIN IMMEDIATE")
        rows = con.execute("SELECT * FROM jobs WHERE status='pending' AND campaign=? ORDER BY (control LIKE 'wshuf%') DESC, id LIMIT ?",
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
            for r, dec, ntok, vocab, score, key, prm in res:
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


# ---------------------------------------------------------------- verificación (misma clave, otras páginas)
def verify(job_id: int, folios: list[str] | None = None, n_ctl: int = 3) -> list[dict]:
    """La MISMA clave de anillos (posiciones de los glifos, k, desfases, k2) en otras páginas. Se
    desconoce en qué posición estaba el disco al empezar cada página: se prueban todos los arranques
    (giro global c × fase de anillo × fase de grupo) y se queda el mejor. Para que sea justo, lo mismo
    sobre `n_ctl` versiones con las palabras barajadas de esa página. Un disco real aguanta fuera de su
    página (real ≫ barajado); un artefacto no."""
    import json as _json
    from .search import db, load_cfg, load_lms, ciphertext
    con = db()
    r = con.execute("SELECT j.*, r.key_json, r.shifts_json, r.vocab_json FROM jobs j JOIN results r "
                    "ON r.job_id=j.id WHERE j.id=?", (job_id,)).fetchone()
    stream, odo, every = parse_pos(r["pos"])
    if stream:
        raise ValueError("verificación de anillos con espacio cifrado no implementada")
    nrings = int(r["period"])
    vocab = _json.loads(r["vocab_json"])
    key_l = _json.loads(r["key_json"])
    prm = _json.loads(r["shifts_json"])
    gpos = {g: p for g, p in zip(vocab, key_l) if p != 255}  # glifo (texto) -> posición
    lm = load_lms([r["lang"]])[r["lang"]]
    kl = load_cfg("search")["engine"]["kl_weight"]
    folios = folios or [p["folio"] if isinstance(p, dict) else p for p in load_cfg("pages")["verify"]]

    def best_over_starts(words_ids, vocab_t):
        tr = [gpos.get(g) for g in vocab_t]
        best = (-9.0, 0.0, "")
        for c in range(NL):
            for r0 in range(max(1, nrings)):
                for e0 in range(every):
                    q0 = r0 * every + e0  # la página empieza a mitad de grupo / en otro anillo
                    letters = []
                    for j, w in enumerate(words_ids):
                        s = shift(j + q0, prm, nrings, odo, every)
                        if s is None:
                            continue
                        letters += [(tr[g] + s + c) % NL for g in w if tr[g] is not None]
                    if len(letters) < 100:
                        continue
                    ev = scoring.evaluate(np.array(letters, np.uint8), lm, kl, 0.0)
                    if ev["legibility"] > best[0]:
                        best = (ev["legibility"], ev["word_z"],
                                substitution.ids_to_str(np.array(letters[:80], np.uint8)))
        return best

    out = []
    for f in folios:
        res = {}
        for ctl in ["real"] + [f"wshuf#{i}" if i > 1 else "wshuf" for i in range(1, n_ctl + 1)]:
            row = {"page": f, "scheme": r["scheme"], "direction": r["direction"], "mode": r["mode"],
                   "control": ctl, "seed": (job_id * 7919 + hash(ctl)) & 0x7FFFFFFF}
            words, ntok, vt = page_words(row)
            res[ctl] = best_over_starts(words, vt)
        ctl_best = max(v[0] for k, v in res.items() if k != "real")
        out.append({"folio": f, "legibility": res["real"][0], "word_z": res["real"][1],
                    "control_legibility": ctl_best, "delta": res["real"][0] - ctl_best,
                    "sample": res["real"][2]})
    return out
