// Solver homofónico de alfabeto grande y texto largo (hipótesis "una palabra = 1-2 letras", E54).
// clave[símbolo] -> letra (0..23). Puntuación = Σ log10 P(cuadrigrama) − kl_w·N·KL(letras || lengua).
// Incremental: cambiar un símbolo solo toca las ventanas que lo contienen. seq[i] = -1 -> corte.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <vector>
struct Rng {
    uint64_t s;
    explicit Rng(uint64_t x) : s(x * 0x9E3779B97F4A7C15ULL + 88172645463325252ULL) {}
    uint32_t next() { s ^= s << 13; s ^= s >> 7; s ^= s << 17; return (uint32_t)(s >> 11); }
    float unif() { return (next() & 0xFFFFFF) / 16777216.f; }
};
static inline float W(const float *Q, const int *seq, const uint8_t *k, int a) {
    return Q[((k[seq[a]] * 24 + k[seq[a + 1]]) * 24 + k[seq[a + 2]]) * 24 + k[seq[a + 3]]];
}
// allowed: nsym*24 (0/1) restringe letras por símbolo (puede ser todo 1). Devuelve la mejor puntuación.
extern "C" double pareja_sa(int n, const int *seq, int nsym, const float *Q, const float *uni, uint8_t *key,
                            long iters, float T0, float T1, float klw, float wu, unsigned seed)
{
    std::vector<std::vector<int>> win(nsym);  // ventanas válidas (inicio) que contienen el símbolo, sin repetir
    for (int a = 0; a + 3 < n; a++) {
        if (seq[a] < 0 || seq[a + 1] < 0 || seq[a + 2] < 0 || seq[a + 3] < 0) continue;
        for (int d = 0; d < 4; d++) {
            auto &v = win[seq[a + d]];
            if (v.empty() || v.back() != a) v.push_back(a);
        }
    }
    std::vector<int> f(nsym, 0);
    double cnt[24] = {0}, N = 0;
    for (int i = 0; i < n; i++) if (seq[i] >= 0) { f[seq[i]]++; cnt[key[seq[i]]]++; N++; }
    // klw·c·log(c/N) − wu·c·log(uni): klw=wu -> KL; wu=0, klw≈4 -> verosimilitud homofónica (emisión f_s/c_l)
    const double ru = klw > 0 ? wu / klw : 0;
    auto h = [&](double c, int l) { return c <= 0 ? 0.0 : c * (log10(c / N) - ru * log10(uni[l])); };
    double cur = 0;
    for (int a = 0; a + 3 < n; a++) if (seq[a] >= 0 && seq[a+1] >= 0 && seq[a+2] >= 0 && seq[a+3] >= 0) cur += W(Q, seq, key, a);
    for (int l = 0; l < 24; l++) cur -= klw * h(cnt[l], l);
    double best = cur;
    std::vector<uint8_t> bk(key, key + nsym);
    Rng r(seed);
    for (long it = 0; it < iters; it++) {
        float T = T0 * powf(T1 / T0, (float)it / iters);
        int s = r.next() % nsym, t = -1, o = key[s], p, o2 = 0;
        if (r.unif() < 0.35f) {                       // intercambio de letras entre dos símbolos
            t = r.next() % nsym; p = key[t]; o2 = p;
            if (p == o) continue;
        } else { p = r.next() % 24; if (p == o) continue; }
        double d = 0;
        for (int a : win[s]) d -= W(Q, seq, key, a);
        if (t >= 0) for (int a : win[t]) {
            if (seq[a] == s || seq[a+1] == s || seq[a+2] == s || seq[a+3] == s) continue;
            d -= W(Q, seq, key, a);
        }
        double c0 = cnt[o], c1 = cnt[p], dm = f[s] - (t >= 0 ? f[t] : 0);
        d -= klw * (h(c0 - dm, o) + h(c1 + dm, p) - h(c0, o) - h(c1, p));
        key[s] = p; if (t >= 0) key[t] = o;
        for (int a : win[s]) d += W(Q, seq, key, a);
        if (t >= 0) for (int a : win[t]) {
            if (seq[a] == s || seq[a+1] == s || seq[a+2] == s || seq[a+3] == s) continue;
            d += W(Q, seq, key, a);
        }
        if (d >= 0 || r.unif() < expf((float)(d / T))) {
            cur += d; cnt[o] -= dm; cnt[p] += dm;
            if (cur > best) { best = cur; bk.assign(key, key + nsym); }
        } else { key[s] = o; if (t >= 0) key[t] = o2; }
    }
    for (int i = 0; i < nsym; i++) key[i] = bk[i];
    return best;
}

// ---- Fase 1: HMM (Baum-Welch). Estados = letras, o pares de letras (orden 2); emisión P(símbolo|letra) aprendida.
// A: transiciones de la lengua. order=1: A[24*24]=P(b|a). order=2: A[24^3]=P(c|ab). E: 24*nsym (entrada/salida).
extern "C" double pareja_em(int n, const int *seq, int nsym, const float *A, const float *pi, float *E, int order, int iters)
{
    const int K = 24, S = order == 1 ? K : K * K, P = order == 1 ? 1 : K;  // P = nº de "letra anterior" por estado
    std::vector<float> al((size_t)n * S), sc(n), beta(S), nb(S), cnt(K * nsym), tmp(S);
    double ll = 0;
    for (int it = 0; it <= iters; it++) {
        ll = 0;
        for (int i = 0; i < n; i++) {
            float *x = &al[(size_t)i * S]; const float *y = i ? &al[(size_t)(i - 1) * S] : nullptr;
            int s = seq[i];
            if (s < 0 || !y) memcpy(x, pi, S * sizeof(float));
            else if (order == 1) {
                memset(x, 0, S * sizeof(float));
                for (int a = 0; a < K; a++) { float v = y[a]; const float *r = A + a * K; for (int b = 0; b < K; b++) x[b] += v * r[b]; }
            } else {
                memset(x, 0, S * sizeof(float));
                for (int a = 0; a < K; a++) for (int b = 0; b < K; b++) {
                    float v = y[a * K + b]; const float *r = A + (a * K + b) * K; float *d = x + b * K;
                    for (int c = 0; c < K; c++) d[c] += v * r[c];
                }
            }
            if (s >= 0) for (int p = 0; p < P; p++) for (int c = 0; c < K; c++) x[p * K + c] *= E[c * nsym + s];
            float z = 0; for (int j = 0; j < S; j++) z += x[j];
            if (z < 1e-30f) z = 1e-30f;
            float iz = 1 / z; for (int j = 0; j < S; j++) x[j] *= iz;
            sc[i] = z; if (s >= 0) ll += log10(z);
        }
        if (it == iters) break;
        std::fill(cnt.begin(), cnt.end(), 0.f);
        std::fill(beta.begin(), beta.end(), 1.f);
        for (int i = n - 1; i >= 0; i--) {
            const float *x = &al[(size_t)i * S]; int s = seq[i];
            if (s >= 0) {
                float g = 0; for (int j = 0; j < S; j++) { tmp[j] = x[j] * beta[j]; g += tmp[j]; }
                float ig = 1 / (g > 1e-30f ? g : 1e-30f);
                for (int p = 0; p < P; p++) for (int c = 0; c < K; c++) cnt[c * nsym + s] += tmp[p * K + c] * ig;
            }
            if (i == 0) break;
            if (s < 0) { std::fill(beta.begin(), beta.end(), 1.f); continue; }
            for (int p = 0; p < P; p++) for (int c = 0; c < K; c++) tmp[p * K + c] = beta[p * K + c] * E[c * nsym + s];
            float m = 0;
            if (order == 1) for (int a = 0; a < K; a++) { float v = 0; for (int b = 0; b < K; b++) v += A[a * K + b] * tmp[b]; nb[a] = v; m += v; }
            else for (int a = 0; a < K; a++) for (int b = 0; b < K; b++) {
                float v = 0; const float *r = A + (a * K + b) * K, *d = &tmp[b * K];
                for (int c = 0; c < K; c++) v += r[c] * d[c];
                nb[a * K + b] = v; m += v;
            }
            float im = S / (m > 1e-30f ? m : 1e-30f);
            for (int j = 0; j < S; j++) beta[j] = nb[j] * im;
        }
        for (int c = 0; c < K; c++) {
            float z = 0; for (int s = 0; s < nsym; s++) { cnt[c * nsym + s] += 1e-3f; z += cnt[c * nsym + s]; }
            for (int s = 0; s < nsym; s++) E[c * nsym + s] = cnt[c * nsym + s] / z;
        }
    }
    return ll;
}
