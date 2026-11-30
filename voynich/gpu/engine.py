"""Ejecución de lotes de trabajos en la GPU con checkpoints reanudables."""
from __future__ import annotations

import os
import time
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from ..langmodel import NL

MAXTOK, MAXP, MAXCT, TPB = 64, 8, 4096, 128
NULLSYM = 24
MODES = {"homo": 0, "mono": 1, "homonull": 0}

_KERNEL = None


def _kernel():
    global _KERNEL
    if _KERNEL is None:
        import cupy as cp
        src = (Path(__file__).parent / "kernels.cu").read_text()
        _KERNEL = cp.RawModule(code=src, options=("--use_fast_math",)).get_function("anneal")
    return _KERNEL


@dataclass
class JobSpec:
    job_id: int
    ct: np.ndarray          # uint8 token ids
    ntok: int
    lang: str
    mode: str               # mono | homo | homonull
    period: int
    iters: int
    t0: float
    max_null_types: int
    max_null_frac: float
    seed: int
    kl_weight: float = 0.0


def init_keys(spec: JobSpec, nthreads: int, uni_lang: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Claves iniciales: 1/4 por coincidencia de frecuencias (con ruido), resto aleatorias."""
    rng = np.random.default_rng(spec.seed)
    keys = np.full((nthreads, MAXTOK), 0, dtype=np.uint8)
    shifts = np.zeros((nthreads, MAXP), dtype=np.uint8)
    by_freq = np.argsort(-uni_lang)  # letras de más a menos frecuentes
    for t in range(nthreads):
        freq_init = t % 4 == 0
        if spec.mode == "mono":
            perm = rng.permutation(NL)
            if freq_init:
                perm = by_freq.copy()
                for _ in range(t % 13):
                    a, b = rng.integers(0, NL, 2)
                    perm[a], perm[b] = perm[b], perm[a]
            keys[t, :NL] = perm
        else:
            if freq_init:
                k = by_freq[np.arange(spec.ntok) % NL].copy()
                for _ in range(t % 13):
                    k[rng.integers(spec.ntok)] = rng.integers(NL)
            else:
                k = rng.integers(0, NL, spec.ntok)
            keys[t, :spec.ntok] = k
        if spec.period > 1:
            shifts[t, 1:spec.period] = rng.integers(0, NL, spec.period - 1)
    return keys, shifts


class Batch:
    """Varios trabajos empaquetados en un solo lanzamiento (bloques por trabajo)."""

    def __init__(self, specs: list[JobSpec], lms: dict[str, dict], blocks_per_job: int):
        import cupy as cp
        self.cp = cp
        self.specs = specs
        self.bpj = blocks_per_job
        self.nthreads_job = blocks_per_job * TPB
        lang_list = sorted({s.lang for s in specs})
        self.lang_idx = {l: i for i, l in enumerate(lang_list)}
        lm_all = np.concatenate([lms[l]["quad"] for l in lang_list]).astype(np.float32)
        logq = np.concatenate([np.log10(np.maximum(lms[l]["uni"], 1e-6)) for l in lang_list]).astype(np.float32)
        offs, cts = [], []
        off = 0
        for s in specs:
            assert len(s.ct) <= MAXCT and s.ntok <= MAXTOK
            offs.append(off)
            cts.append(s.ct)
            off += len(s.ct)
        jobp = np.array([[offs[i], len(s.ct), s.ntok, self.lang_idx[s.lang], MODES[s.mode],
                          s.period, s.max_null_types, s.iters] for i, s in enumerate(specs)],
                        dtype=np.int32)
        jobf = np.array([[s.t0, s.max_null_frac, s.kl_weight] for s in specs], dtype=np.float32)
        block_job = np.repeat(np.arange(len(specs), dtype=np.int32), blocks_per_job)
        self.d_ct = cp.asarray(np.concatenate(cts).astype(np.uint8))
        self.d_lm = cp.asarray(lm_all)
        self.d_logq = cp.asarray(logq)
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
        self.state = {k: self.cp.asarray(d[k]) for k in d.files if k != "job_ids"}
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
        _kernel()((self.nblocks,), (TPB,), (
            self.d_ct, self.d_lm, self.d_logq, self.d_jobp, self.d_jobf, self.d_block_job,
            st["keys"], st["shifts"], st["cur_score"], st["best_keys"], st["best_shifts"],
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
