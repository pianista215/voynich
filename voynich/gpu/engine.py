"""Ejecución de lotes de trabajos en la GPU con checkpoints reanudables.

Dos estrategias de búsqueda de la clave:
  - sa:       recocido simulado desde claves aleatorias / por frecuencia (1024 cadenas).
  - beam+sa:  backtracking con poda (beam search) sobre claves parciales y después las
              mejores ramas se pulen con recocido. Nada de fuerza bruta: se poda el árbol.
"""
from __future__ import annotations

import os
import time
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from ..langmodel import ANA_SIZE, MAXU, NL, ZOB

MAXTOK, MAXP, MAXCT, TPB = 64, 24, 4096, 128
NULLSYM = 24
WB = 255
UNASSIGNED = 255
MODES = {"homo": 0, "mono": 1, "homonull": 0, "multi": 0, "multinull": 0}
SCORERS = {"quad": 0, "anagram": 1}

_MOD = None


def cpu_backend() -> bool:
    """VOYNICH_BACKEND=cpu: mismo kernel compilado para CPU (voynich/cpu/backend.py)."""
    return os.environ.get("VOYNICH_BACKEND", "gpu") == "cpu"


def _cp():
    if cpu_backend():
        from ..cpu.backend import FakeCupy
        return FakeCupy
    import cupy as cp
    return cp


def _module():
    global _MOD
    if _MOD is None and cpu_backend():
        from ..cpu.backend import Module
        _MOD = Module()
    if _MOD is None:
        import cupy as cp
        src = (Path(__file__).parent / "kernels.cu").read_text()
        _MOD = cp.RawModule(code=src, options=("--use_fast_math",))
    return _MOD


@dataclass
class JobSpec:
    job_id: int
    ct: np.ndarray          # uint8 token ids (WB=255 = frontera de palabra, solo scorer anagram)
    ntok: int
    lang: str
    mode: str               # mono | homo | homonull | multi | multinull
    period: int
    iters: int
    t0: float
    max_null_types: int
    max_null_frac: float
    seed: int
    kl_weight: float = 0.0
    scorer: str = "quad"
    multi_prob: float = 0.0  # prob. de proponer una unidad multiletra en una reasignación
    kl2_weight: float = 0.0  # penalización KL de bigramas (anti sílabas en bucle)
    nunits: int = 25         # 25 = solo letras + nulo
    # Puntuación incremental: validada (misma puntuación que el recorrido completo) pero
    # MÁS LENTA en esta GPU (mono 77 s vs 34 s, Alberti p3 390 s vs 100 s, 2026-12-05):
    # 2-4 pasadas con accesos dispersos pierden contra un recorrido secuencial. Desactivada.
    allow_inc: bool = False
    # cifrados posicionales: clase de posición de cada token (None -> i % period),
    # desplazamientos libres (se buscan) o fijos (p.ej. César progresivo k·clase)
    pclass: np.ndarray | None = field(default=None, repr=False)
    shift_free: bool = True
    fixed_shifts: list | None = None
    # crib: token congelado a un valor (letra 0..23 o unidad multiletra 25..), -1 = ninguno
    frozen_tok: int = -1
    frozen_val: int = 0
    init_keys: np.ndarray | None = field(default=None, repr=False)


def init_keys(spec: JobSpec, nthreads: int, uni_lang: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Claves iniciales. Con árbol con poda: la MITAD de las cadenas parte de sus ramas
    (las mejores primero) y la otra mitad de cero, para no perder diversidad. Sin árbol:
    1/4 por frecuencias y el resto al azar."""
    rng = np.random.default_rng(spec.seed)
    keys = np.full((nthreads, MAXTOK), 0, dtype=np.uint8)
    shifts = np.zeros((nthreads, MAXP), dtype=np.uint8)
    by_freq = np.argsort(-uni_lang)
    pre = spec.init_keys
    for t in range(nthreads):
        if pre is not None and len(pre) and t % 2 == 0:
            k = pre[(t // 2) % len(pre)].copy()
            if spec.mode == "mono":  # completar posiciones libres con las letras no usadas
                used = set(k[:spec.ntok].tolist())
                free = [l for l in range(NL) if l not in used]
                k[spec.ntok:NL] = free[:NL - spec.ntok]
            keys[t] = k
        elif spec.mode == "mono":
            perm = rng.permutation(NL)
            if t % 4 == 0:
                perm = by_freq.copy()
                for _ in range(t % 13):
                    a, b = rng.integers(0, NL, 2)
                    perm[a], perm[b] = perm[b], perm[a]
            keys[t, :NL] = perm
        else:
            if t % 4 == 0:
                k = by_freq[np.arange(spec.ntok) % NL].copy()
                for _ in range(t % 13):
                    k[rng.integers(spec.ntok)] = rng.integers(NL)
            else:
                k = rng.integers(0, NL, spec.ntok)
            keys[t, :spec.ntok] = k
        if spec.frozen_tok >= 0:
            ft, fv = spec.frozen_tok, spec.frozen_val
            if spec.mode == "mono" and fv < NL:  # mantener la permutación: intercambiar
                j = int(np.flatnonzero(keys[t, :NL] == fv)[0])
                keys[t, j], keys[t, ft] = keys[t, ft], fv
            else:
                keys[t, ft] = fv
        if spec.fixed_shifts is not None:
            shifts[t, :len(spec.fixed_shifts)] = np.asarray(spec.fixed_shifts) % NL
        elif spec.period > 1:
            shifts[t, 1:spec.period] = rng.integers(0, NL, spec.period - 1)
    return keys, shifts


def bigram_logq(lm: dict) -> np.ndarray:
    """log10 P(ab) conjunta (24x24) derivada de la tabla de cuadrigramas (marginal)."""
    if "big" in lm:
        return lm["big"]
    q = 10.0 ** lm["quad"].astype(np.float64).reshape(NL, NL, NL, NL)
    b = q.sum(axis=(2, 3))
    b /= b.sum()
    lm["big"] = np.log10(np.maximum(b, 1e-7)).reshape(-1).astype(np.float32)
    return lm["big"]


# ------------------------------------------------------------------ backtracking con poda
def extension_order(ct: np.ndarray, ntok: int) -> list[int]:
    """Orden de asignación de tokens: el que más ventanas de 4 completa (desempate por
    frecuencia). Así las ramas se pueden podar con n-gramas reales desde muy pronto."""
    seq = ct[ct != WB].astype(np.int64)
    freq = np.bincount(seq, minlength=ntok)
    wins = np.stack([seq[i:len(seq) - 3 + i] for i in range(4)], axis=1)  # ventanas de 4 tokens
    assigned = np.zeros(ntok, dtype=bool)
    order: list[int] = []
    for _ in range(ntok):
        best, best_key = -1, None
        a_w = assigned[wins]
        for t in range(ntok):
            if assigned[t] or freq[t] == 0:
                continue
            done = (a_w | (wins == t)).all(axis=1).sum()
            key = (done, freq[t])
            if best_key is None or key > best_key:
                best, best_key = t, key
        if best < 0:
            break
        assigned[best] = True
        order.append(best)
    order += [t for t in range(ntok) if t not in order]
    return order


def beam_search(spec: JobSpec, lm: dict, width: int = 1024, per_parent: int = 12,
                stop=None, guard=None) -> np.ndarray:
    """Backtracking con poda sobre claves parciales. Devuelve hasta `width` claves completas.

    Cada nivel asigna un token (orden de extension_order); cada rama se extiende con todas
    las unidades permitidas, se puntúa en GPU con los cuadrigramas ya determinados y se
    conservan las `width` mejores (máx. `per_parent` hijos por rama, para no perder diversidad).
    """
    cp = _cp()
    kern = _module().get_function("beam_score")
    ct = spec.ct[spec.ct != WB] if spec.scorer == "quad" else spec.ct
    d_ct = cp.asarray(ct.astype(np.uint8))
    d_lm = cp.asarray(lm["quad"].astype(np.float32))
    d_logq = cp.asarray(np.log10(np.maximum(lm["uni"], 1e-6)).astype(np.float32))
    d_logq2 = cp.asarray(bigram_logq(lm).astype(np.float32))
    d_units = cp.asarray(lm["units"].astype(np.uint8))
    empty = np.float32(float(lm["floor"]))
    allowed = list(range(NL))
    if spec.max_null_types > 0:
        allowed.append(NULLSYM)
    if spec.mode.startswith("multi"):
        allowed += list(range(25, spec.nunits))
    beam = np.full((1, MAXTOK), UNASSIGNED, dtype=np.uint8)
    nnull = np.zeros(1, dtype=np.int32)
    order = extension_order(spec.ct, spec.ntok)
    if spec.frozen_tok >= 0:  # el crib va primero (en biyectivo, nadie más puede gastar su letra)
        order = [spec.frozen_tok] + [t for t in order if t != spec.frozen_tok]
    for tok in order:
        if stop is not None and stop():
            break
        t0 = time.time()
        cands = np.array([spec.frozen_val] if tok == spec.frozen_tok else allowed, dtype=np.uint8)
        B, nc = len(beam), len(cands)
        out = cp.empty(B * nc, dtype=cp.float32)
        kern(((B * nc + 255) // 256,), (256,), (
            d_ct, np.int32(len(ct)), cp.asarray(beam), np.int32(B), np.int32(tok),
            cp.asarray(cands), np.int32(nc), d_lm, d_logq, d_logq2, d_units,
            np.float32(spec.kl_weight), np.float32(spec.kl2_weight), empty, out))
        sc = cp.asnumpy(out).reshape(B, nc)
        if spec.mode == "mono":  # biyectivo: una letra no puede repetirse
            for b in range(B):
                used = beam[b][beam[b] < NL]
                sc[b, used] = -np.inf
        if NULLSYM in allowed and tok != spec.frozen_tok:
            ci = allowed.index(NULLSYM)
            sc[nnull >= spec.max_null_types, ci] = -np.inf
        k = min(per_parent, nc)
        top_c = np.argpartition(-sc, k - 1, axis=1)[:, :k]
        par = np.repeat(np.arange(B), k)
        chi = top_c.reshape(-1)
        vals = sc[par, chi]
        keep = np.argsort(-vals)[:width]
        keep = keep[np.isfinite(vals[keep])]
        nb = beam[par[keep]].copy()
        nb[:, tok] = cands[chi[keep]]
        nnull = nnull[par[keep]] + (cands[chi[keep]] == NULLSYM)
        beam = nb
        if guard is not None:
            guard.after_launch(time.time() - t0, stop or (lambda: False))
    beam[beam == UNASSIGNED] = 0
    return beam


class Batch:
    """Varios trabajos empaquetados en un solo lanzamiento (bloques por trabajo)."""

    def __init__(self, specs: list[JobSpec], lms: dict[str, dict], blocks_per_job: int):
        cp = _cp()
        self.cp = cp
        self.specs = specs
        self.bpj = blocks_per_job
        self.nthreads_job = blocks_per_job * TPB
        lang_list = sorted({s.lang for s in specs})
        self.lang_idx = {l: i for i, l in enumerate(lang_list)}
        L = [lms[l] for l in lang_list]
        need_ana = any(s.scorer == "anagram" for s in specs)
        offs, cts = [], []
        off = 0
        for s in specs:
            assert len(s.ct) <= MAXCT and s.ntok <= MAXTOK
            offs.append(off)
            cts.append(s.ct)
            off += len(s.ct)
        jobp = np.array([[offs[i], len(s.ct), s.ntok, self.lang_idx[s.lang], MODES[s.mode],
                          s.period, s.max_null_types, s.iters, s.nunits, SCORERS[s.scorer],
                          int(s.allow_inc), int(s.shift_free and s.fixed_shifts is None),
                          s.frozen_tok]
                         for i, s in enumerate(specs)], dtype=np.int32)
        jobf = np.array([[s.t0, s.max_null_frac, s.kl_weight, s.multi_prob, s.kl2_weight]
                         for s in specs], dtype=np.float32)
        block_job = np.repeat(np.arange(len(specs), dtype=np.int32), blocks_per_job)
        # listas de posiciones de cada token (para la puntuación incremental)
        pos_parts, posoff, base = [], np.zeros((len(specs), MAXTOK + 1), dtype=np.int32), 0
        for i, s in enumerate(specs):
            ct = s.ct
            for t in range(MAXTOK):
                posoff[i, t] = base
                p = np.flatnonzero(ct == t).astype(np.uint16) if t < s.ntok else np.zeros(0, np.uint16)
                pos_parts.append(p)
                base += len(p)
            posoff[i, MAXTOK] = base
        self.d_pos = cp.asarray(np.concatenate(pos_parts) if base else np.zeros(1, np.uint16))
        pcs = []
        for s in specs:
            if s.pclass is not None:
                assert len(s.pclass) == len(s.ct) and int(np.max(s.pclass, initial=0)) < max(s.period, 1)
                pcs.append(np.asarray(s.pclass, dtype=np.uint8))
            else:
                pcs.append((np.arange(len(s.ct)) % max(s.period, 1)).astype(np.uint8))
        self.d_pc = cp.asarray(np.concatenate(pcs))
        self.d_posoff = cp.asarray(posoff)
        self.d_ct = cp.asarray(np.concatenate(cts).astype(np.uint8))
        self.d_lm = cp.asarray(np.concatenate([m["quad"] for m in L]).astype(np.float32))
        self.d_logq = cp.asarray(np.concatenate(
            [np.log10(np.maximum(m["uni"], 1e-6)) for m in L]).astype(np.float32))
        self.d_logq2 = cp.asarray(np.concatenate([bigram_logq(m) for m in L]).astype(np.float32))
        self.d_units = cp.asarray(np.concatenate([m["units"] for m in L]).astype(np.uint8))
        if need_ana:
            self.d_akeys = cp.asarray(np.concatenate([m["ana_keys"] for m in L]))
            self.d_avals = cp.asarray(np.concatenate([m["ana_vals"] for m in L]))
            self.d_afloor = cp.asarray(np.array([float(m["ana_floor"]) for m in L], dtype=np.float32))
        else:  # no se leen, pero el kernel necesita punteros válidos
            self.d_akeys = cp.zeros(len(L) * ANA_SIZE, dtype=cp.uint64)
            self.d_avals = cp.zeros(len(L) * ANA_SIZE, dtype=cp.float32)
            self.d_afloor = cp.zeros(len(L), dtype=cp.float32)
        self.d_zob = cp.asarray(ZOB)
        self.d_jobp = cp.asarray(jobp)
        self.d_jobf = cp.asarray(jobf)
        self.d_block_job = cp.asarray(block_job)
        self.nblocks = len(block_job)
        self.state: dict[str, "cp.ndarray"] = {}
        self.lms = lms

    # ---- estado ----
    def init_state(self):
        cp = self.cp
        keys, shifts, rngs = [], [], []
        for s in self.specs:
            k, sh = init_keys(s, self.nthreads_job, self.lms[s.lang]["uni"])
            keys.append(k)
            shifts.append(sh)
            r = np.random.default_rng(s.seed + 1).integers(1, 2**31 - 1, self.nthreads_job)
            rngs.append(r.astype(np.uint32))
        n = self.nblocks * TPB
        self.state = {
            "keys": cp.asarray(np.concatenate(keys)),
            "shifts": cp.asarray(np.concatenate(shifts)),
            "cur_score": cp.zeros(n, dtype=cp.float32),
            "best_keys": cp.zeros((n, MAXTOK), dtype=cp.uint8),
            "best_shifts": cp.zeros((n, MAXP), dtype=cp.uint8),
            "best_score": cp.full(n, -1e9, dtype=cp.float32),
            "rng": cp.asarray(np.concatenate(rngs)),
            "iter_done": cp.zeros(n, dtype=cp.int32),
        }

    def save(self, path: Path, job_ids: list[int]):
        tmp = path.with_suffix(".tmp.npz")
        host = {k: self.cp.asnumpy(v) for k, v in self.state.items()}
        np.savez(tmp, job_ids=np.array(job_ids), **host)
        os.replace(tmp, path)  # escritura atómica

    def load(self, path: Path) -> bool:
        d = np.load(path)
        if list(d["job_ids"]) != [s.job_id for s in self.specs]:
            return False
        st = {k: d[k] for k in d.files if k != "job_ids"}
        for k in ("shifts", "best_shifts"):  # checkpoints antiguos con MAXP=8
            if st[k].shape[1] < MAXP:
                st[k] = np.pad(st[k], ((0, 0), (0, MAXP - st[k].shape[1])))
        self.state = {k: self.cp.asarray(v) for k, v in st.items()}
        return True

    # ---- ejecución ----
    def done(self) -> bool:
        it = self.cp.asnumpy(self.state["iter_done"]).reshape(len(self.specs), -1)[:, 0]
        return all(it[i] >= s.iters for i, s in enumerate(self.specs))

    def progress(self) -> float:
        it = self.cp.asnumpy(self.state["iter_done"]).reshape(len(self.specs), -1)[:, 0]
        tot = sum(s.iters for s in self.specs)
        return float(np.minimum(it, [s.iters for s in self.specs]).sum()) / tot

    def step(self, chunk: int):
        st = self.state
        _module().get_function("anneal")((self.nblocks,), (TPB,), (
            self.d_ct, self.d_lm, self.d_logq, self.d_logq2, self.d_units, self.d_akeys, self.d_avals,
            self.d_afloor, self.d_zob, self.d_jobp, self.d_jobf, self.d_block_job,
            self.d_pos, self.d_posoff, self.d_pc, st["keys"], st["shifts"], st["cur_score"], st["best_keys"], st["best_shifts"],
            st["best_score"], st["rng"], st["iter_done"], np.int32(chunk)))
        self.cp.cuda.Stream.null.synchronize()

    def run(self, ckpt: Path, stop, ckpt_every: float = 60.0, target_launch_s: float = 0.5,
            on_progress=None, guard=None) -> bool:
        """Ejecuta hasta terminar o hasta que stop() sea True. Devuelve True si terminó."""
        chunk = 200
        last = time.time()
        job_ids = [s.job_id for s in self.specs]
        while not self.done():
            t = time.time()
            self.step(chunk)
            dt = time.time() - t
            chunk = int(max(50, min(20000, chunk * target_launch_s / max(dt, 1e-3))))
            if guard is not None and guard.after_launch(dt, stop):
                self.save(ckpt, job_ids)  # pausa térmica: dejar el estado a salvo
            if on_progress:
                on_progress(self.progress())
            if stop():
                self.save(ckpt, job_ids)
                return False
            if time.time() - last > ckpt_every:
                self.save(ckpt, job_ids)
                last = time.time()
        return True

    def results(self) -> list[dict]:
        bs = self.cp.asnumpy(self.state["best_score"]).reshape(len(self.specs), -1)
        bk = self.cp.asnumpy(self.state["best_keys"]).reshape(len(self.specs), self.nthreads_job, MAXTOK)
        bsh = self.cp.asnumpy(self.state["best_shifts"]).reshape(len(self.specs), self.nthreads_job, MAXP)
        out = []
        for i, s in enumerate(self.specs):
            j = int(np.argmax(bs[i]))
            out.append({
                "job_id": s.job_id,
                "best_total": float(bs[i, j]),
                "key": bk[i, j, :max(s.ntok, NL if s.mode == "mono" else s.ntok)].tolist(),
                "shifts": bsh[i, j, :s.period].tolist(),
                "restart_mean": float(bs[i].mean()), "restart_sd": float(bs[i].std()),
                # cuántas cadenas llegaron (casi) al mismo óptimo: indicador de convergencia
                "hits_best": int((bs[i] >= bs[i, j] - 1e-3 * abs(bs[i, j])).sum()),
            })
        return out
