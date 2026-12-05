// Capa mínima para compilar voynich/gpu/kernels.cu en CPU (gcc + OpenMP) SIN tocar el kernel:
// misma función objetivo y mismos movimientos que en la GPU. Cada "bloque" CUDA se ejecuta
// con blockDim = 1 (un hilo = una cadena), así la memoria compartida es privada del hilo.
#pragma once
#include <math.h>
#include <algorithm>
struct dim3_ { unsigned x; };
static thread_local dim3_ threadIdx = {0}, blockIdx = {0}, blockDim = {1};
#define __global__
#define __device__ static
#define __forceinline__ inline
#define __restrict__ __restrict
#define __shared__ static thread_local
#define __syncthreads() ((void)0)
#define __ldg(p) (*(p))
#define __expf expf
#define __log10f log10f
using std::min;
using std::max;
