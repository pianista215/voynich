// Envoltorio CPU del kernel CUDA (ver cuda_shim.h). Compilar: voynich/cpu/backend.py lo hace solo.
#include "cuda_shim.h"
#include "../gpu/kernels.cu"
#include <omp.h>

extern "C" void anneal_cpu(int nblocks,
    const unsigned char *ct_all, const float *lm_all, const float *logq_all, const float *logq2_all,
    const unsigned char *units_all, const unsigned long long *akeys_all, const float *avals_all,
    const float *afloor_all, const unsigned long long *zob, const int *jobp, const float *jobf,
    const int *block_job, const unsigned short *pos_all, const int *posoff_all,
    const unsigned char *pc_all, unsigned char *keys, unsigned char *shifts, float *cur_score,
    unsigned char *best_keys, unsigned char *best_shifts, float *best_score,
    unsigned int *rng, int *iter_done, int chunk_iters)
{
    #pragma omp parallel for schedule(dynamic, 4)
    for (int b = 0; b < nblocks; b++) {
        blockIdx.x = b; threadIdx.x = 0; blockDim.x = 1;
        anneal(ct_all, lm_all, logq_all, logq2_all, units_all, akeys_all, avals_all, afloor_all,
               zob, jobp, jobf, block_job, pos_all, posoff_all, pc_all, keys, shifts, cur_score,
               best_keys, best_shifts, best_score, rng, iter_done, chunk_iters);
    }
}

extern "C" void beam_score_cpu(int total,
    const unsigned char *ct, int n, const unsigned char *beam, int B, int tok,
    const unsigned char *cands, int nc, const float *lm, const float *logq, const float *logq2,
    const unsigned char *units, float kl_w, float kl2_w, float empty_score, float *out)
{
    #pragma omp parallel for schedule(static)
    for (int g = 0; g < total; g++) {
        blockIdx.x = g; threadIdx.x = 0; blockDim.x = 1;
        beam_score(ct, n, beam, B, tok, cands, nc, lm, logq, logq2, units, kl_w, kl2_w,
                   empty_score, out);
    }
}
