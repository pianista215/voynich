// Kernels de búsqueda para el proyecto Voynich.
//
// 1) anneal: cada hilo = una cadena independiente de recocido simulado sobre una clave
//    de sustitución generalizada:
//      key[token] -> UNIDAD (0..nunits-1). Tabla de unidades por lengua [len, l0, l1, l2]:
//        0..23 letra simple · 24 NULO (separador/nulo) · 25.. unidad multiletra
//        (dígrafos de la lengua: qu, ll, ny, lh, sch, th... o abreviaturas: -us, -rum, con-)
//      + desplazamiento periódico opcional (Alberti / Vigenère con alfabeto mezclado):
//        letra_final = (letra + shift[clase[i]]) % 24
//      clase[i] la calcula el host: i % periodo (Alberti/Vigenère), posición en el texto,
//      número de palabra, posición dentro de la palabra... (cifrados posicionales caseros).
//      Los desplazamientos pueden ser libres (se buscan) o fijos (César progresivo k·clase).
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
#define MAXP 24
#define MAXCT 4096
#define TPB 128
#define WB 255
#define UNASSIGNED 255
#define ANA_BITS 17
#define ANA_SIZE (1 << ANA_BITS)

// jobp (int): [ct_off, ct_len, ntok, lm_idx, mode, period(=nº clases), max_null_types,
//              iters_total, nunits, scorer, allow_inc, shift_free, frozen_tok]
// frozen_tok: token CONGELADO (crib: "este glifo es la conjunción"), -1 = ninguno. Su valor
// lo fija el host en la clave inicial y ningún movimiento lo cambia.
#define JP 13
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
    const unsigned char *pc;    // clase de posición de cada token (índice en shift)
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
    // 2 bytes por bigrama, puesto a cero de 2 en 2. (Con 1 byte saturaba en 255 y los bucles "ententent..." dejaban de
    // pagar: puntuaban más que un texto real y podían taparlo. Corregido 2026-12-20, E79.)
    unsigned int c2w[NL * NL / 2];
    unsigned short *counts2 = (unsigned short *)c2w;
    int nbig = 0;
    if (c.scorer == 0 && c.kl2_w > 0.f) for (int k = 0; k < NL * NL / 2; k++) c2w[k] = 0u;
    if (c.scorer == 0) {
        int w0 = 0, w1 = 0, w2 = 0, filled = 0, cnt = 0, pl = -1;
        for (int i = 0; i < n; i++) {
            int t = ct[i];
            if (t == WB) continue;
            ntoks++;
            const unsigned char *u = c.units + key[t] * 4;
            int len = u[0];
            if (len == 0) { nnull++; continue; }
            int shv = (c.period > 1) ? sh[c.pc[i]] : 0;
            for (int k = 0; k < len; k++) {
                int l = u[1 + k] + shv; if (l >= NL) l -= NL;
                counts[l]++; nlet++;
                if (c.kl2_w > 0.f) {
                    if (pl >= 0) { counts2[pl * NL + l]++; nbig++; }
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
            int shv = (c.period > 1) ? sh[c.pc[i]] : 0;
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
        for (int w = 0; w < NL * NL / 2; w++) {
            unsigned int x = c2w[w];
            if (!x) continue;
            for (int j = 0; j < 2; j++) {
                unsigned int q = (x >> (16 * j)) & 65535u;
                if (q) { float p = q * inv; kl2 += p * (__log10f(p) - c.logq2[w * 2 + j]); }
            }
        }
        total -= c.kl2_w * kl2 * ntoks;
    }
    float frac = (float)nnull / max(ntoks, 1);
    if (frac > c.max_null_frac) total -= 20.f * (frac - c.max_null_frac) * ntoks;
    return total;
}

// ------------------------------------------------------------------------------------
// PUNTUACIÓN INCREMENTAL (solo si cada glifo es siempre UNA letra: sin nulos, sin
// multiletra, puntuador de cuadrigramas). Al cambiar la clave solo se recalculan las
// ventanas de 4 y los bigramas que tocan las posiciones del glifo cambiado (listas de
// posiciones precalculadas por el host), y se mantienen las sumas de KL de forma exacta:
//   KL1 = S1u/n - log10 n - S2u/n   con S1u = sum c·log10 c, S2u = sum c·log10 q
//   KL2 = S1b/Nb - log10 Nb - S2b/Nb (bigramas, Nb = n-1)
// El estado se recalcula desde cero al empezar cada lanzamiento (sin deriva acumulada).
struct IncS {
    float q, S1u, S2u, S1b, S2b;
    int cu[NL];
    unsigned short cb[NL * NL];
};

__device__ __forceinline__ int LET(const unsigned char *ct, const unsigned char *key,
                                   const unsigned char *sh, int period, int i) {
    int l = key[ct[i]];
    if (period > 1) { l += sh[i % period]; if (l >= NL) l -= NL; }
    return l;
}

__device__ void inc_init(IncS &S, const unsigned char *ct, int n, const unsigned char *key,
                         const unsigned char *sh, int period, const Ctx &c, const float *clogc) {
    S.q = 0.f;
    for (int k = 0; k < NL; k++) S.cu[k] = 0;
    for (int k = 0; k < NL * NL; k++) S.cb[k] = 0;
    int w0 = 0, w1 = 0, w2 = 0;
    for (int i = 0; i < n; i++) {
        int l = LET(ct, key, sh, period, i);
        S.cu[l]++;
        if (i >= 1) S.cb[w2 * NL + l]++;
        if (i >= 3) S.q += __ldg(&c.lm[((w0 * NL + w1) * NL + w2) * NL + l]);
        w0 = w1; w1 = w2; w2 = l;
    }
    S.S1u = S.S2u = S.S1b = S.S2b = 0.f;
    for (int k = 0; k < NL; k++) { S.S1u += clogc[S.cu[k]]; S.S2u += S.cu[k] * c.logq[k]; }
    for (int k = 0; k < NL * NL; k++) if (S.cb[k]) { S.S1b += clogc[S.cb[k]]; S.S2b += S.cb[k] * c.logq2[k]; }
}

__device__ __forceinline__ float inc_score(float q, const IncS &S, int n, const Ctx &c) {
    float total = q / (n - 3) * n;
    if (c.kl_w > 0.f) {
        float kl = S.S1u / n - log10f((float)n) - S.S2u / n;
        total -= c.kl_w * kl * n;
    }
    if (c.kl2_w > 0.f) {
        float Nb = (float)(n - 1);
        float kl2 = S.S1b / Nb - log10f(Nb) - S.S2b / Nb;
        total -= c.kl2_w * kl2 * n;
    }
    return total;
}

// Recorre las posiciones afectadas (unión ordenada de A y B, o una progresión de paso
// `sstep` para un cambio de desplazamiento periódico). Devuelve la suma de cuadrigramas de
// las ventanas afectadas y aplica `sign` (-1 quitar / +1 poner) a los contadores.
__device__ float inc_sweep(IncS &S, const unsigned char *ct, int n, const unsigned char *key,
                           const unsigned char *sh, int period, const Ctx &c, const float *clogc,
                           const unsigned short *A, int na, const unsigned short *B, int nb,
                           int ss, int sstep, int sign) {
    float qs = 0.f;
    int lastw = -1, lastb = -1, ia = 0, ib = 0, sp = ss;
    while (true) {
        int p;
        if (sstep > 0) {
            if (sp >= n) break;
            p = sp; sp += sstep;
        } else {
            if (ia < na && (ib >= nb || A[ia] <= B[ib])) { p = A[ia++]; if (ib < nb && B[ib] == p) ib++; }
            else if (ib < nb) p = B[ib++];
            else break;
        }
        int l = LET(ct, key, sh, period, p);
        int cc = S.cu[l];
        S.S1u += clogc[cc + sign] - clogc[cc];
        S.S2u += sign * c.logq[l];
        S.cu[l] = cc + sign;
        int s0 = max(lastw + 1, p - 3), s1 = min(p, n - 4);
        for (int s = s0; s <= s1; s++) {
            int l0 = LET(ct, key, sh, period, s), l1 = LET(ct, key, sh, period, s + 1);
            int l2 = LET(ct, key, sh, period, s + 2), l3 = LET(ct, key, sh, period, s + 3);
            qs += __ldg(&c.lm[((l0 * NL + l1) * NL + l2) * NL + l3]);
        }
        if (s1 > lastw) lastw = s1;
        int b0 = max(lastb + 1, p - 1), b1 = min(p, n - 2);
        for (int s = b0; s <= b1; s++) {
            int bi = LET(ct, key, sh, period, s) * NL + LET(ct, key, sh, period, s + 1);
            int c2 = S.cb[bi];
            S.S1b += clogc[c2 + sign] - clogc[c2];
            S.S2b += sign * c.logq2[bi];
            S.cb[bi] = c2 + sign;
        }
        if (b1 > lastb) lastb = b1;
    }
    return qs;
}

extern "C" __global__ void anneal(
    const unsigned char *__restrict__ ct_all, const float *__restrict__ lm_all,
    const float *__restrict__ logq_all, const float *__restrict__ logq2_all,
    const unsigned char *__restrict__ units_all,
    const unsigned long long *__restrict__ akeys_all, const float *__restrict__ avals_all,
    const float *__restrict__ afloor_all, const unsigned long long *__restrict__ zob,
    const int *__restrict__ jobp, const float *__restrict__ jobf,
    const int *__restrict__ block_job,
    const unsigned short *__restrict__ pos_all, const int *__restrict__ posoff_all,
    const unsigned char *__restrict__ pc_all,
    unsigned char *keys, unsigned char *shifts, float *cur_score,
    unsigned char *best_keys, unsigned char *best_shifts, float *best_score,
    unsigned int *rng, int *iter_done, int chunk_iters)
{
    __shared__ unsigned char s_ct[MAXCT];
    __shared__ unsigned char s_pc[MAXCT];
    __shared__ unsigned char s_key[TPB * MAXTOK];
    __shared__ float s_clogc[MAXCT + 2];  // c·log10(c) para las sumas de KL incrementales
    const int tid = threadIdx.x;
    const int g = blockIdx.x * blockDim.x + tid;
    const int job = block_job[blockIdx.x];
    const int *jp = jobp + job * JP;
    const int ct_off = jp[0], n = jp[1], ntok = jp[2], lm_idx = jp[3];
    const int mode = jp[4], period = jp[5], max_null_types = jp[6], iters_total = jp[7];
    const int nunits = jp[8], scorer = jp[9], shift_free = jp[11], frozen = jp[12];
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

    for (int i = tid; i < n; i += blockDim.x) { s_ct[i] = ct_all[ct_off + i]; s_pc[i] = pc_all[ct_off + i]; }
    c.pc = s_pc;
    for (int i = tid; i < MAXCT + 2; i += blockDim.x) s_clogc[i] = i > 0 ? i * log10f((float)i) : 0.f;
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
    const bool inc = jp[10] && scorer == 0 && max_null_types == 0 && nunits == 25 && n >= 8
                     && period <= 1;

    if (inc) {
        const int *po = posoff_all + job * (MAXTOK + 1);
        IncS S;
        inc_init(S, s_ct, n, key, sh, period, c, s_clogc);
        cur = inc_score(S.q, S, n, c);
        if (it == 0) { best = cur; best_score[g] = cur; }
        for (; it < end; it++) {
            float T = t0 * (1.0f - (float)it / iters_total) + 1e-3f;
            int kind = xorshift(st) % 100;
            int mv, a = -1, b = -1, nv = 0, sk = -1, nsh = 0;
            if (period > 1 && kind < 20) {
                mv = 0; sk = 1 + (xorshift(st) % (period - 1)); nsh = xorshift(st) % NL;
                if (nsh == sh[sk]) continue;
            } else if (mode == 1 || kind < 60) {
                mv = 1; a = xorshift(st) % ntok; b = xorshift(st) % keylen;
                if (a == b || key[a] == key[b] || a == frozen || b == frozen) continue;
            } else {
                mv = 2; a = xorshift(st) % ntok; nv = xorshift(st) % NL;
                if (nv == key[a] || a == frozen) continue;
            }
            const unsigned short *A = 0, *B = 0;
            int na = 0, nb = 0, ss = 0, sstep = 0;
            if (mv == 0) { ss = sk; sstep = period; }
            else {
                A = pos_all + po[a]; na = po[a + 1] - po[a];
                if (mv == 1 && b < ntok) { B = pos_all + po[b]; nb = po[b + 1] - po[b]; }
            }
            float qo = inc_sweep(S, s_ct, n, key, sh, period, c, s_clogc, A, na, B, nb, ss, sstep, -1);
            int old1 = 0, old2 = 0;
            if (mv == 0) { old1 = sh[sk]; sh[sk] = nsh; }
            else if (mv == 1) { old1 = key[a]; old2 = key[b]; key[a] = old2; key[b] = old1; }
            else { old1 = key[a]; key[a] = nv; }
            float qn = inc_sweep(S, s_ct, n, key, sh, period, c, s_clogc, A, na, B, nb, ss, sstep, +1);
            float qnew = S.q + qn - qo;
            float ns = inc_score(qnew, S, n, c);
            float d = ns - cur;
            bool accept = d >= 0.f;
            if (!accept) {
                float u = (xorshift(st) & 0xFFFFFF) / 16777216.0f;
                accept = u < __expf(d / T);
            }
            if (accept) {
                S.q = qnew; cur = ns;
                if (cur > best) {
                    best = cur;
                    for (int i = 0; i < MAXTOK; i++) best_keys[(size_t)g * MAXTOK + i] = key[i];
                    for (int i = 0; i < MAXP; i++) best_shifts[g * MAXP + i] = sh[i];
                }
            } else {  // deshacer: quitar lo nuevo, restaurar la clave, volver a poner lo viejo
                inc_sweep(S, s_ct, n, key, sh, period, c, s_clogc, A, na, B, nb, ss, sstep, -1);
                if (mv == 0) sh[sk] = old1;
                else if (mv == 1) { key[a] = old1; key[b] = old2; }
                else key[a] = old1;
                inc_sweep(S, s_ct, n, key, sh, period, c, s_clogc, A, na, B, nb, ss, sstep, +1);
            }
        }
    }

    for (; !inc && it < end; it++) {
        float T = t0 * (1.0f - (float)it / iters_total) + 1e-3f;
        unsigned int r = xorshift(st);
        int kind = r % 100;
        int a = -1, b = -1, old_a = 0, old_b = 0, sk = -1, old_s = 0;
        if (period > 1 && shift_free && kind < 20) {
            sk = 1 + (xorshift(st) % (period - 1));
            old_s = sh[sk];
            sh[sk] = xorshift(st) % NL;
        } else if (mode == 1 || kind < 60) {
            a = xorshift(st) % ntok;
            b = xorshift(st) % keylen;
            if (a == b || a == frozen || b == frozen) continue;
            old_a = key[a]; old_b = key[b];
            key[a] = old_b; key[b] = old_a;
        } else {
            a = xorshift(st) % ntok;
            if (a == frozen) continue;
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
    unsigned int c2w[NL * NL / 2];
    unsigned short *counts2 = (unsigned short *)c2w;
    for (int k = 0; k < NL * NL / 2; k++) c2w[k] = 0u;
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
            if (pl >= 0) { counts2[pl * NL + l]++; nbig++; }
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
