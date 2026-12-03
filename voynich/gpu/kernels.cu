// Kernels de búsqueda para el proyecto Voynich.
//
// 1) anneal: cada hilo = una cadena independiente de recocido simulado sobre una clave
//    de sustitución generalizada:
//      key[token] -> UNIDAD (0..nunits-1). Tabla de unidades por lengua [len, l0, l1, l2]:
//        0..23 letra simple · 24 NULO (separador/nulo) · 25.. unidad multiletra
//        (dígrafos de la lengua: qu, ll, ny, lh, sch, th... o abreviaturas: -us, -rum, con-)
//      + desplazamiento periódico opcional (Alberti / Vigenère con alfabeto mezclado):
//        letra_final = (letra + shift[i % period]) % 24
//    Puntuadores:
//      scorer 0: log-prob media de cuadrigramas del texto continuo (sin espacios).
//      scorer 1: ANAGRAMAS por palabra: cada palabra del manuscrito (separadas por la marca
//                WB=255) se descifra y su bolsa de letras, en cualquier orden, se busca en
//                el diccionario de la lengua por firma aditiva (Zobrist).
//
// 2) beam_score: puntuación de claves PARCIALES para el árbol con poda (backtracking con
//    beam search): una hebra por (rama, candidato), solo cuentan los cuadrigramas cuyos
//    tokens ya están asignados.

#define NL 24
#define NULLSYM 24
#define NQ (NL * NL * NL * NL)
#define MAXTOK 64
#define MAXU 64
#define MAXP 8
#define MAXCT 4096
#define TPB 128
#define WB 255
#define UNASSIGNED 255
#define ANA_BITS 17
#define ANA_SIZE (1 << ANA_BITS)

// jobp (int): [ct_off, ct_len, ntok, lm_idx, mode, period, max_null_types, iters_total,
//              nunits, scorer]
#define JP 10
// jobf (float): [t0, max_null_frac, kl_weight, multi_prob, kl2_weight]
#define JF 5

__device__ __forceinline__ unsigned int xorshift(unsigned int &s) {
    s ^= s << 13; s ^= s >> 17; s ^= s << 5; return s;
}

struct Ctx {
    const float *lm;
    const float *logq;
    const float *logq2;   // log10 P(ab) conjunta de bigramas de la lengua (24x24)
    const unsigned char *units;
    const unsigned long long *akeys;
    const float *avals;
    const unsigned long long *zob;
    float ana_floor, max_null_frac, kl_w, kl2_w;
    int period, scorer;
};

__device__ __forceinline__ float ana_lookup(const Ctx &c, unsigned long long h) {
    unsigned int i = (unsigned int)((h ^ (h >> 29)) & (unsigned long long)(ANA_SIZE - 1));
    for (int p = 0; p < 64; p++) {
        unsigned long long k = c.akeys[i];
        if (k == h) return c.avals[i];
        if (k == 0ULL) return c.ana_floor;
        i = (i + 1) & (ANA_SIZE - 1);
    }
    return c.ana_floor;
}

__device__ float score_text(const unsigned char *ct, int n, const unsigned char *key,
                            const unsigned char *sh, const Ctx &c) {
    int counts[NL];
    for (int k = 0; k < NL; k++) counts[k] = 0;
    int nlet = 0, nnull = 0, ntoks = 0;
    float s = 0.f, total;
    // KL de BIGRAMAS: sin ella, con unidades multiletra el optimizador fabrica sílabas
    // frecuentes en bucle ("eriteratisent...") que puntúan MÁS que el texto real.
    // 1 byte por bigrama (satura en 255), puesto a cero de 4 en 4: mucho más barato.
    unsigned int c2w[NL * NL / 4];
    unsigned char *counts2 = (unsigned char *)c2w;
    int nbig = 0;
    if (c.scorer == 0 && c.kl2_w > 0.f) for (int k = 0; k < NL * NL / 4; k++) c2w[k] = 0u;
    if (c.scorer == 0) {
        int w0 = 0, w1 = 0, w2 = 0, filled = 0, cnt = 0, pl = -1;
        for (int i = 0; i < n; i++) {
            int t = ct[i];
            if (t == WB) continue;
            ntoks++;
            const unsigned char *u = c.units + key[t] * 4;
            int len = u[0];
            if (len == 0) { nnull++; continue; }
            int shv = (c.period > 1) ? sh[i % c.period] : 0;
            for (int k = 0; k < len; k++) {
                int l = u[1 + k] + shv; if (l >= NL) l -= NL;
                counts[l]++; nlet++;
                if (c.kl2_w > 0.f) {
                    if (pl >= 0) { unsigned char &q = counts2[pl * NL + l]; if (q < 255) q++; nbig++; }
                    pl = l;
                }
                if (filled >= 3) { s += __ldg(&c.lm[((w0 * NL + w1) * NL + w2) * NL + l]); cnt++; }
                else filled++;
                w0 = w1; w1 = w2; w2 = l;
            }
        }
        if (cnt < 8) return -1e9f;
        total = s / cnt * ntoks;
    } else {
        unsigned long long h = 0ULL;
        int wtok = 0, wlen = 0, nwords = 0;
        for (int i = 0; i <= n; i++) {
            int t = (i < n) ? ct[i] : WB;
            if (t == WB) {
                if (wtok > 0) {
                    s += (wlen > 0) ? ana_lookup(c, h) : c.ana_floor;  // palabra vacía = mala
                    nwords++;
                }
                h = 0ULL; wtok = 0; wlen = 0;
                continue;
            }
            ntoks++; wtok++;
            const unsigned char *u = c.units + key[t] * 4;
            int len = u[0];
            if (len == 0) { nnull++; continue; }
            int shv = (c.period > 1) ? sh[i % c.period] : 0;
            for (int k = 0; k < len; k++) {
                int l = u[1 + k] + shv; if (l >= NL) l -= NL;
                counts[l]++; nlet++; wlen++;
                h += c.zob[l];
            }
        }
        if (nwords < 4) return -1e9f;
        total = s / nwords * ntoks;
    }
    // KL(p_texto || p_lengua) en log10: evita el colapso a pocas letras frecuentes.
    if (c.kl_w > 0.f && nlet > 0) {
        float kl = 0.f;
        for (int k = 0; k < NL; k++) if (counts[k]) {
            float p = (float)counts[k] / nlet;
            kl += p * (__log10f(p) - c.logq[k]);
        }
        total -= c.kl_w * kl * ntoks;
    }
    if (c.scorer == 0 && c.kl2_w > 0.f && nbig > 0) {
        float kl2 = 0.f, inv = 1.f / nbig;
        for (int w = 0; w < NL * NL / 4; w++) {
            unsigned int x = c2w[w];
            if (!x) continue;
            for (int j = 0; j < 4; j++) {
                unsigned int q = (x >> (8 * j)) & 255u;
                if (q) { float p = q * inv; kl2 += p * (__log10f(p) - c.logq2[w * 4 + j]); }
            }
        }
        total -= c.kl2_w * kl2 * ntoks;
    }
    float frac = (float)nnull / max(ntoks, 1);
    if (frac > c.max_null_frac) total -= 20.f * (frac - c.max_null_frac) * ntoks;
    return total;
}

extern "C" __global__ void anneal(
    const unsigned char *__restrict__ ct_all, const float *__restrict__ lm_all,
    const float *__restrict__ logq_all, const float *__restrict__ logq2_all,
    const unsigned char *__restrict__ units_all,
    const unsigned long long *__restrict__ akeys_all, const float *__restrict__ avals_all,
    const float *__restrict__ afloor_all, const unsigned long long *__restrict__ zob,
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
    const int nunits = jp[8], scorer = jp[9];
    const float t0 = jobf[job * JF + 0];
    const float multi_prob = jobf[job * JF + 3];

    Ctx c;
    c.lm = lm_all + (size_t)lm_idx * NQ;
    c.logq = logq_all + lm_idx * NL;
    c.logq2 = logq2_all + lm_idx * NL * NL;
    c.units = units_all + lm_idx * MAXU * 4;
    c.akeys = akeys_all + (size_t)lm_idx * ANA_SIZE;
    c.avals = avals_all + (size_t)lm_idx * ANA_SIZE;
    c.zob = zob;
    c.ana_floor = afloor_all[lm_idx];
    c.max_null_frac = jobf[job * JF + 1];
    c.kl_w = jobf[job * JF + 2];
    c.kl2_w = jobf[job * JF + 4];
    c.period = period;
    c.scorer = scorer;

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
        cur = score_text(s_ct, n, key, sh, c);
        best_score[g] = cur;
        for (int i = 0; i < MAXTOK; i++) best_keys[(size_t)g * MAXTOK + i] = key[i];
        for (int i = 0; i < MAXP; i++) best_shifts[g * MAXP + i] = sh[i];
    } else {
        cur = cur_score[g];
    }
    float best = best_score[g];
    // modo biyectivo: la clave tiene NL posiciones ([0,ntok) en uso, resto = letras libres)
    const int keylen = (mode == 1) ? NL : ntok;
    const int nmulti = nunits - 25;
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
            a = xorshift(st) % ntok;
            b = xorshift(st) % keylen;
            if (a == b) continue;
            old_a = key[a]; old_b = key[b];
            key[a] = old_b; key[b] = old_a;
        } else {
            a = xorshift(st) % ntok;
            old_a = key[a];
            int nv;
            float u = (xorshift(st) & 0xFFFF) / 65536.0f;
            if (max_null_types > 0 && u < 0.06f) nv = NULLSYM;
            else if (nmulti > 0 && u < 0.06f + multi_prob) nv = 25 + xorshift(st) % nmulti;
            else nv = xorshift(st) % NL;
            if (nv == old_a) continue;
            int delta_null = (nv == NULLSYM) - (old_a == NULLSYM);
            if (nnull_types + delta_null > max_null_types) continue;
            key[a] = nv;
            nnull_types += delta_null;
        }
        float ns = score_text(s_ct, n, key, sh, c);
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

// ------------------------------------------------------------------------------------
// Árbol con poda: puntúa cada (rama b, candidato c) asignando cands[c] al token `tok`.
// Los tokens aún sin asignar (UNASSIGNED) cortan la ventana de cuadrigramas; los nulos
// son transparentes. Devuelve la log-prob media por cuadrigrama completo - kl_w * KL.
extern "C" __global__ void beam_score(
    const unsigned char *__restrict__ ct, int n, const unsigned char *__restrict__ beam, int B,
    int tok, const unsigned char *__restrict__ cands, int nc,
    const float *__restrict__ lm, const float *__restrict__ logq, const float *__restrict__ logq2,
    const unsigned char *__restrict__ units, float kl_w, float kl2_w, float empty_score, float *out)
{
    int g = blockIdx.x * blockDim.x + threadIdx.x;
    if (g >= B * nc) return;
    int b = g / nc, ci = g % nc;
    const unsigned char *key = beam + (size_t)b * MAXTOK;
    const int vnew = cands[ci];
    int counts[NL];
    for (int k = 0; k < NL; k++) counts[k] = 0;
    unsigned int c2w[NL * NL / 4];
    unsigned char *counts2 = (unsigned char *)c2w;
    for (int k = 0; k < NL * NL / 4; k++) c2w[k] = 0u;
    int w0 = 0, w1 = 0, w2 = 0, filled = 0, cnt = 0, nlet = 0, pl = -1, nbig = 0;
    float s = 0.f;
    for (int i = 0; i < n; i++) {
        int t = ct[i];
        if (t == WB) continue;
        int v = (t == tok) ? vnew : key[t];
        if (v == UNASSIGNED) { filled = 0; pl = -1; continue; }
        const unsigned char *u = units + v * 4;
        int len = u[0];
        for (int k = 0; k < len; k++) {
            int l = u[1 + k];
            counts[l]++; nlet++;
            if (pl >= 0) { unsigned char &q = counts2[pl * NL + l]; if (q < 255) q++; nbig++; }
            pl = l;
            if (filled >= 3) { s += __ldg(&lm[((w0 * NL + w1) * NL + w2) * NL + l]); cnt++; }
            else filled++;
            w0 = w1; w1 = w2; w2 = l;
        }
    }
    float score = (cnt > 0) ? s / cnt : empty_score;  // sin cuadrigramas aún: suelo de la lengua
    if (kl_w > 0.f && nlet > 0) {
        float kl = 0.f;
        for (int k = 0; k < NL; k++) if (counts[k]) {
            float p = (float)counts[k] / nlet;
            kl += p * (__log10f(p) - logq[k]);
        }
        score -= kl_w * kl;
    }
    if (kl2_w > 0.f && nbig > 0) {
        float kl2 = 0.f;
        for (int k = 0; k < NL * NL; k++) if (counts2[k]) {
            float p = (float)counts2[k] / nbig;
            kl2 += p * (__log10f(p) - logq2[k]);
        }
        score -= kl2_w * kl2;
    }
    out[g] = score;
}
