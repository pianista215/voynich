"""Backend CPU: el MISMO kernel (voynich/gpu/kernels.cu) compilado con g++ -fopenmp.

Sustituye a CuPy con un objeto mínimo (numpy) y a `RawModule.get_function` con llamadas
ctypes, de modo que `engine.Batch` y `engine.beam_search` funcionan igual en los dos lados.
Se activa con la variable de entorno VOYNICH_BACKEND=cpu (ver `scripts/vms search --cpu`).

Cada cadena de recocido es un "bloque" de 1 hilo (cuda_shim.h): la memoria compartida pasa a
ser privada del hilo de OpenMP. Hilos: OMP_NUM_THREADS (por defecto todos los lógicos).
Rendimiento medido (E26): ~8,7e9 ventanas/s con 24 hilos, del orden de la GPU al 60 %.
"""
from __future__ import annotations

import ctypes
import hashlib
import subprocess
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
BUILD = HERE.parent.parent / "state" / "build"


def _lib_path() -> Path:
    src = [HERE / "kernels_cpu.cpp", HERE / "cuda_shim.h", HERE.parent / "gpu" / "kernels.cu"]
    h = hashlib.sha256(b"".join(p.read_bytes() for p in src)).hexdigest()[:12]
    return BUILD / f"kernels_cpu_{h}.so"


_LIB = None


def lib():
    """Compila (si cambió el kernel) y carga la biblioteca compartida."""
    global _LIB
    if _LIB is None:
        so = _lib_path()
        if not so.exists():
            BUILD.mkdir(parents=True, exist_ok=True)
            tmp = so.with_suffix(".tmp.so")
            subprocess.run(["g++", "-O3", "-march=native", "-fopenmp", "-fPIC", "-shared",
                            "-o", str(tmp), str(HERE / "kernels_cpu.cpp")], check=True)
            tmp.replace(so)
        _LIB = ctypes.CDLL(str(so))
    return _LIB


def _arg(a):
    if isinstance(a, np.ndarray):
        assert a.flags.c_contiguous
        return ctypes.c_void_p(a.ctypes.data)
    if isinstance(a, (np.float32, float)):
        return ctypes.c_float(float(a))
    return ctypes.c_int(int(a))


class _Fn:
    def __init__(self, name: str):
        self.name = name

    def __call__(self, grid, block, args):
        args = list(args)
        if self.name == "anneal":
            # en la GPU cada bloque tiene TPB cadenas; aquí cada cadena es un bloque de 1 hilo
            tpb = block[0]
            args[11] = np.ascontiguousarray(np.repeat(args[11], tpb))  # block_job por cadena
            total = grid[0] * tpb
            lib().anneal_cpu(ctypes.c_int(total), *[_arg(a) for a in args])
        elif self.name == "beam_score":
            total = int(args[3]) * int(args[6])  # B * nc
            lib().beam_score_cpu(ctypes.c_int(total), *[_arg(a) for a in args])
        else:
            raise KeyError(self.name)


class Module:
    def get_function(self, name: str) -> _Fn:
        return _Fn(name)


class _Stream:
    @staticmethod
    def synchronize():
        pass


class _Cuda:
    class Stream:
        null = _Stream()


class FakeCupy:
    """Lo justo de la API de CuPy que usa engine.py, sobre numpy."""
    float32, uint8, uint16, uint32, uint64, int32 = (np.float32, np.uint8, np.uint16, np.uint32,
                                                     np.uint64, np.int32)
    cuda = _Cuda()

    @staticmethod
    def asarray(a, dtype=None):
        return np.ascontiguousarray(np.array(a, dtype=dtype, copy=True))

    @staticmethod
    def asnumpy(a):
        return np.asarray(a)

    zeros = staticmethod(np.zeros)
    full = staticmethod(np.full)
    empty = staticmethod(np.empty)
