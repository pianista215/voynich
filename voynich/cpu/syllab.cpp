// Solver de la hipótesis "cada palabra del Voynich = una SÍLABA" (E41, 2026-12-07).
// Homofónico de alfabeto grande: clave[tipo de palabra] -> sílaba. Puntuación:
//   S = Σ_i log P(s_i | s_{i-1})  (bigramas de sílabas de la lengua; pares con una posición desconocida no cuentan)
//       − kl_w · N · KL(frecuencias de sílabas resultantes || frecuencias de la lengua)
// Recocido simulado con puntuación INCREMENTAL: cambiar la sílaba de un tipo solo toca los pares vecinos de
// sus apariciones y dos términos del KL.
#include <cmath>
#include <cstdint>
#include <cstring>
#include <vector>

struct Rng {
    uint64_t s;
    explicit Rng(uint64_t x) : s(x * 0x9E3779B97F4A7C15ULL + 1) {}
    uint32_t next() { s ^= s << 13; s ^= s >> 7; s ^= s << 17; return (uint32_t)(s >> 11); }
    float unif() { return (next() & 0xFFFFFF) / 16777216.f; }
};

static inline float pairscore(const float *B, int nsyl, int a, int b) {
    return (a < 0 || b < 0) ? 0.f : B[a * nsyl + b];
}

// letras de cada sílaba (para cuadrigramas de LETRAS sobre el texto pegado): slen[s], slet[s*8+k]
static const unsigned char *g_slen, *g_slet;
static const float *g_Q;
static float g_wq;

// Cuadrigramas de letras que tocan la sílaba de la posición i (contexto: 3 sílabas a cada lado)
static double local_quad(int n, const int *seq, const int *key, int i) {
    if (g_wq == 0.f) return 0.0;
    int L[64], own0 = -1, own1 = -1, m = 0;
    for (int j = i - 3; j <= i + 3; j++) {
        if (j < 0 || j >= n) continue;
        if (seq[j] < 0) { if (j < i) { m = 0; continue; } else break; }  // desconocido: corta
        int s = key[seq[j]], l = g_slen[s];
        if (l == 0) { if (j < i) { m = 0; continue; } else break; }
        if (j == i) own0 = m;
        for (int k = 0; k < l && m < 64; k++) L[m++] = g_slet[s * 8 + k];
        if (j == i) own1 = m;
    }
    if (own0 < 0) return 0.0;
    double sc = 0;
    for (int a = 0; a + 3 < m; a++) {
        if (a + 3 < own0 || a >= own1) continue;  // solo los que tocan la sílaba i
        sc += g_Q[((L[a] * 24 + L[a + 1]) * 24 + L[a + 2]) * 24 + L[a + 3]];
    }
    return g_wq * sc;
}

extern "C" float syllab_sa(int n, const int *seq, int ntypes, int nsyl, const float *B, const float *logq,
                           const float *cumq, int *key, int iters, float T0, float kl_w, unsigned seed,
                           int restarts_keep_best, const unsigned char *slen, const unsigned char *slet,
                           const float *Q, float wq, int bijective)
{
    g_slen = slen; g_slet = slet; g_Q = Q; g_wq = wq;
    std::vector<std::vector<int>> occ(ntypes);
    for (int i = 0; i < n; i++) if (seq[i] >= 0) occ[seq[i]].push_back(i);
    std::vector<int> cnt(nsyl, 0);
    long N = 0;
    for (int i = 0; i < n; i++) if (seq[i] >= 0) { cnt[key[seq[i]]]++; N++; }
    auto S_of = [&](int i) { return seq[i] >= 0 ? key[seq[i]] : -1; };
    auto klterm = [&](int c, int s) -> double {  // c·log(c/N) − c·logq  (en log10, como B)
        return c > 0 ? c * (std::log10((double)c / N) - logq[s]) : 0.0;
    };
    double total = 0;
    for (int i = 1; i < n; i++) total += pairscore(B, nsyl, S_of(i - 1), S_of(i));
    for (int i = 0; i < n; i++) total += local_quad(n, seq, key, i) / 2.0;  // aprox. (cada cuadrigrama ~2 veces)
    double kl = 0;
    for (int s = 0; s < nsyl; s++) kl += klterm(cnt[s], s);
    double cur = total - kl_w * kl;
    double best = cur;
    std::vector<int> best_key(key, key + ntypes);
    Rng rng(seed);
    std::vector<int> mark(n, -1);
    int stamp = 0;
    std::vector<int> owner(nsyl, -1);  // biyectivo: qué tipo usa cada sílaba
    if (bijective) for (int t = 0; t < ntypes; t++) if (!occ[t].empty()) owner[key[t]] = t;
    std::vector<int> pairs;
    for (int it = 0; it < iters; it++) {
        float T = T0 * (1.f - (float)it / iters) + 1e-3f;
        int t = rng.next() % ntypes;
        if (occ[t].empty()) continue;
        int a = key[t];
        // nueva sílaba muestreada según su frecuencia en la lengua (o uniforme 1 de cada 4 veces)
        int b;
        if (rng.next() & 3) {
            float u = rng.unif();
            int lo = 0, hi = nsyl - 1;
            while (lo < hi) { int m = (lo + hi) / 2; if (cumq[m] < u) lo = m + 1; else hi = m; }
            b = lo;
        } else b = rng.next() % nsyl;
        if (b == a) continue;
        if (bijective) {  // biyectivo: si la sílaba b ya la usa otro tipo t2, se INTERCAMBIAN (t<->t2)
            int t2 = owner[b];
            if (t2 >= 0) {
                // delta exacto del intercambio = mover t a b y t2 a a; se evalúa como dos movimientos
                double before = 0, after = 0;
                stamp++; pairs.clear();
                for (int tt : {t, t2}) for (int i : occ[tt]) {
                    if (i > 0 && mark[i] != stamp) { mark[i] = stamp; pairs.push_back(i); }
                    if (i + 1 < n && mark[i + 1] != stamp) { mark[i + 1] = stamp; pairs.push_back(i + 1); }
                }
                for (int j : pairs) before += pairscore(B, nsyl, S_of(j - 1), S_of(j));
                for (int tt : {t, t2}) for (int i : occ[tt]) before += local_quad(n, seq, key, i);
                key[t] = b; key[t2] = a;
                for (int j : pairs) after += pairscore(B, nsyl, S_of(j - 1), S_of(j));
                for (int tt : {t, t2}) for (int i : occ[tt]) after += local_quad(n, seq, key, i);
                int f1 = (int)occ[t].size(), f2 = (int)occ[t2].size();
                double dkl = klterm(cnt[a] - f1 + f2, a) + klterm(cnt[b] - f2 + f1, b) - klterm(cnt[a], a) - klterm(cnt[b], b);
                double d = (after - before) - kl_w * dkl;
                if (d >= 0 || rng.unif() < std::exp(d / T)) {
                    cnt[a] += f2 - f1; cnt[b] += f1 - f2; owner[a] = t2; owner[b] = t; cur += d;
                    if (cur > best) { best = cur; std::memcpy(best_key.data(), key, sizeof(int) * ntypes); }
                } else { key[t] = a; key[t2] = b; }
                continue;
            }
        }
        // pares afectados (sin duplicar)
        stamp++;
        pairs.clear();
        for (int i : occ[t]) {
            if (i > 0 && mark[i] != stamp) { mark[i] = stamp; pairs.push_back(i); }        // par (i-1, i)
            if (i + 1 < n && mark[i + 1] != stamp) { mark[i + 1] = stamp; pairs.push_back(i + 1); }  // par (i, i+1)
        }
        double before = 0, after = 0;
        for (int j : pairs) before += pairscore(B, nsyl, S_of(j - 1), S_of(j));
        for (int i : occ[t]) before += local_quad(n, seq, key, i);
        key[t] = b;
        for (int j : pairs) after += pairscore(B, nsyl, S_of(j - 1), S_of(j));
        for (int i : occ[t]) after += local_quad(n, seq, key, i);
        int f = (int)occ[t].size();
        double dkl = klterm(cnt[a] - f, a) + klterm(cnt[b] + f, b) - klterm(cnt[a], a) - klterm(cnt[b], b);
        double d = (after - before) - kl_w * dkl;
        if (d >= 0 || rng.unif() < std::exp(d / T)) {
            cnt[a] -= f; cnt[b] += f; cur += d;
            if (bijective) { owner[a] = -1; owner[b] = t; }
            if (cur > best) { best = cur; std::memcpy(best_key.data(), key, sizeof(int) * ntypes); }
        } else {
            key[t] = a;
        }
    }
    if (restarts_keep_best) std::memcpy(key, best_key.data(), sizeof(int) * ntypes);
    return (float)(best / (N > 1 ? N : 1));
}
