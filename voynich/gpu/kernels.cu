// Kernels de búsqueda para el proyecto Voynich.
// Cada hilo = una cadena independiente de recocido simulado (simulated annealing)
// sobre una clave de sustitución generalizada:
//   key[token] -> letra 0..23  o  NULLSYM (=24, token nulo / separador de palabra)
//   + desplazamiento periódico opcional (Alberti / Vigenère sobre alfabeto mezclado):
//     letra_final = (key[token] + shift[i % period]) % 24
// Esto cubre: monoalfabético (mode=1, biyectivo), homofónico (mode=0),
// nulos/separadores (allow_nulls) y polialfabético periódico (period>1).
//
// La puntuación es la log-prob media de cuadrigramas (log10) del texto en claro
// sin espacios, escalada por la longitud del cifrado.

#define NL 24
#define NULLSYM 24
#define NQ (NL * NL * NL * NL)
#define MAXTOK 64
#define MAXP 8
#define MAXCT 4096
#define TPB 128

// jobp layout (int): [ct_off, ct_len, ntok, lm_idx, mode, period, max_null_types, iters_total]
#define JP 8
// jobf layout (float): [t0, max_null_frac, kl_weight]
#define JF 3

__device__ __forceinline__ unsigned int xorshift(unsigned int &s) {
    s ^= s << 13; s ^= s >> 17; s ^= s << 5; return s;
}

__device__ float score_text(const unsigned char *ct, int n, const unsigned char *key,
                            const unsigned char *sh, int period, const float *__restrict__ lm,
                            const float *__restrict__ logq, float max_null_frac, float kl_w) {
    int w0 = 0, w1 = 0, w2 = 0, filled = 0, cnt = 0, nnull = 0;
    int counts[NL];
    for (int c = 0; c < NL; c++) counts[c] = 0;
    float s = 0.f;
    for (int i = 0; i < n; i++) {
        int l = key[ct[i]];
        if (l == NULLSYM) { nnull++; continue; }
        if (period > 1) { l += sh[i % period]; if (l >= NL) l -= NL; }
        counts[l]++;
        if (filled >= 3) { s += __ldg(&lm[((w0 * NL + w1) * NL + w2) * NL + l]); cnt++; }
        else filled++;
        w0 = w1; w1 = w2; w2 = l;
    }
    if (cnt < 8) return -1e9f;
    float mean = s / cnt;
    float total = mean * n;
    // Penalización KL(p_texto || p_lengua) en log10: evita que el homofónico colapse
    // a unas pocas letras frecuentes ("etisitis...") para inflar los cuadrigramas.
    if (kl_w > 0.f) {
        int m = n - nnull;
        float kl = 0.f;
        for (int c = 0; c < NL; c++) if (counts[c]) {
            float p = (float)counts[c] / m;
            kl += p * (__log10f(p) - logq[c]);
        }
        total -= kl_w * kl * n;
    }
    float frac = (float)nnull / n;
    if (frac > max_null_frac) total -= 20.f * (frac - max_null_frac) * n;
    return total;
}

extern "C" __global__ void anneal(
    const unsigned char *__restrict__ ct_all, const float *__restrict__ lm_all,
    const float *__restrict__ logq_all,
    const int *__restrict__ jobp, const float *__restrict__ jobf,
    const int *__restrict__ block_job,
    unsigned char *keys, unsigned char *shifts, float *cur_score,
    unsigned char *best_keys, unsigned char *best_shifts, float *best_score,
    unsigned int *rng, int *iter_done, int chunk_iters)
{
    __shared__ unsigned char s_ct[MAXCT];
    __shared__ unsigned char s_key[TPB * MAXTOK];
    const int tid = threadIdx.x;
    const int g = blockIdx.x * blockDim.x + tid;
    const int job = block_job[blockIdx.x];
    const int *jp = jobp + job * JP;
    const int ct_off = jp[0], n = jp[1], ntok = jp[2], lm_idx = jp[3];
    const int mode = jp[4], period = jp[5], max_null_types = jp[6], iters_total = jp[7];
    const float t0 = jobf[job * JF + 0], max_null_frac = jobf[job * JF + 1];
    const float kl_w = jobf[job * JF + 2];
    const float *lm = lm_all + (size_t)lm_idx * NQ;
    const float *logq = logq_all + lm_idx * NL;

    for (int i = tid; i < n; i += blockDim.x) s_ct[i] = ct_all[ct_off + i];
    unsigned char *key = s_key + tid * MAXTOK;
    for (int i = 0; i < MAXTOK; i++) key[i] = keys[(size_t)g * MAXTOK + i];
    unsigned char sh[MAXP];
    for (int i = 0; i < MAXP; i++) sh[i] = shifts[g * MAXP + i];
    __syncthreads();

    unsigned int st = rng[g];
    int it = iter_done[g];
    float cur;
    int nnull_types = 0;
    for (int i = 0; i < ntok; i++) nnull_types += (key[i] == NULLSYM);
    if (it == 0) {
        cur = score_text(s_ct, n, key, sh, period, lm, logq, max_null_frac, kl_w);
        best_score[g] = cur;
        for (int i = 0; i < MAXTOK; i++) best_keys[(size_t)g * MAXTOK + i] = key[i];
        for (int i = 0; i < MAXP; i++) best_shifts[g * MAXP + i] = sh[i];
    } else {
        cur = cur_score[g];
    }
    float best = best_score[g];
    // En modo biyectivo la clave tiene NL posiciones: [0,ntok) en uso, resto = letras libres.
    const int keylen = (mode == 1) ? NL : ntok;
    const int end = min(it + chunk_iters, iters_total);

    for (; it < end; it++) {
        float T = t0 * (1.0f - (float)it / iters_total) + 1e-3f;
        unsigned int r = xorshift(st);
        int kind = r % 100;
        int a = -1, b = -1, old_a = 0, old_b = 0, sk = -1, old_s = 0;
        if (period > 1 && kind < 20) {
            sk = 1 + (xorshift(st) % (period - 1));
            old_s = sh[sk];
            sh[sk] = xorshift(st) % NL;
        } else if (mode == 1 || kind < 60) {
            // swap
            a = xorshift(st) % ntok;
            b = xorshift(st) % keylen;
            if (a == b) continue;
            old_a = key[a]; old_b = key[b];
            key[a] = old_b; key[b] = old_a;
        } else {
            // reasignación (homofónico)
            a = xorshift(st) % ntok;
            old_a = key[a];
            int nl;
            if (max_null_types > 0 && (xorshift(st) % 16) == 0) nl = NULLSYM;
            else nl = xorshift(st) % NL;
            if (nl == old_a) continue;
            int delta_null = (nl == NULLSYM) - (old_a == NULLSYM);
            if (nnull_types + delta_null > max_null_types) continue;
            key[a] = nl;
            nnull_types += delta_null;
        }
        float ns = score_text(s_ct, n, key, sh, period, lm, logq, max_null_frac, kl_w);
        float d = ns - cur;
        bool accept = d >= 0.f;
        if (!accept) {
            float u = (xorshift(st) & 0xFFFFFF) / 16777216.0f;
            accept = u < __expf(d / T);
        }
        if (accept) {
            cur = ns;
            if (cur > best) {
                best = cur;
                for (int i = 0; i < MAXTOK; i++) best_keys[(size_t)g * MAXTOK + i] = key[i];
                for (int i = 0; i < MAXP; i++) best_shifts[g * MAXP + i] = sh[i];
            }
        } else {
            if (sk >= 0) sh[sk] = old_s;
            else if (b >= 0) { key[a] = old_a; key[b] = old_b; }
            else {
                nnull_types -= (key[a] == NULLSYM) - (old_a == NULLSYM);
                key[a] = old_a;
            }
        }
    }

    for (int i = 0; i < MAXTOK; i++) keys[(size_t)g * MAXTOK + i] = key[i];
    for (int i = 0; i < MAXP; i++) shifts[g * MAXP + i] = sh[i];
    cur_score[g] = cur;
    best_score[g] = best;
    rng[g] = st;
    iter_done[g] = it;
}
