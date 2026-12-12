// E70 (frase probable que crece): copia de pareja.cpp (E54) con símbolos CONGELADOS (fijo[s] = 1: su letra no cambia).
// Solver homofónico de alfabeto grande y texto largo.
// clave[símbolo] -> letra (0..23). Puntuación = Σ log10 P(cuadrigrama) − klw·Σ c·log(c/N) por tabla (verosimilitud homofónica).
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
// cls[símbolo] = tabla (principio/final/sola): el reparto de letras se puntúa POR TABLA; sin esto el recocido cae en la
// trampa "principio = consonante, final = vocal" (E54).
extern "C" double frase_sa(int n, const int *seq, int nsym, const int *cls, int ncls, const float *Q, const float *uni, uint8_t *key,
                           long iters, float T0, float T1, float klw, float wu, unsigned seed, const uint8_t *fijo)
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
    std::vector<double> cnt(24 * ncls, 0.0), Nc(ncls, 0.0);
    for (int i = 0; i < n; i++) if (seq[i] >= 0) { f[seq[i]]++; cnt[cls[seq[i]] * 24 + key[seq[i]]]++; Nc[cls[seq[i]]]++; }
    // klw·c·log(c/N) − wu·c·log(uni): klw=wu -> KL; wu=0, klw≈4 -> verosimilitud homofónica (emisión f_s/c_l)
    const double ru = klw > 0 ? wu / klw : 0;
    auto h = [&](double c, int q) { int l = q % 24; return c <= 0 ? 0.0 : c * (log10(c / Nc[q / 24]) - ru * log10(uni[l])); };
    double cur = 0;
    for (int a = 0; a + 3 < n; a++) if (seq[a] >= 0 && seq[a+1] >= 0 && seq[a+2] >= 0 && seq[a+3] >= 0) cur += W(Q, seq, key, a);
    for (int l = 0; l < 24 * ncls; l++) cur -= klw * h(cnt[l], l);
    double best = cur;
    std::vector<uint8_t> bk(key, key + nsym);
    Rng r(seed);
    for (long it = 0; it < iters; it++) {
        float T = T0 * powf(T1 / T0, (float)it / iters);
        int s = r.next() % nsym, t = -1, o = key[s], p, o2 = 0;
        if (fijo[s]) continue;
        if (r.unif() < 0.35f) {                       // intercambio de letras entre dos símbolos
            t = r.next() % nsym; p = key[t]; o2 = p;
            if (p == o || fijo[t]) continue;
        } else { p = r.next() % 24; if (p == o) continue; }
        double d = 0;
        for (int a : win[s]) d -= W(Q, seq, key, a);
        if (t >= 0) for (int a : win[t]) {
            if (seq[a] == s || seq[a+1] == s || seq[a+2] == s || seq[a+3] == s) continue;
            d -= W(Q, seq, key, a);
        }
        // movimiento de masa entre letras, por tabla: s: o->p ; t: p->o
        int b = cls[s] * 24, e = t >= 0 ? cls[t] * 24 : 0;
        auto mueve = [&](int de, int a, double m) {
            double v = h(cnt[de], de) + h(cnt[a], a);
            cnt[de] -= m; cnt[a] += m;
            d -= klw * (h(cnt[de], de) + h(cnt[a], a) - v);
        };
        mueve(b + o, b + p, f[s]); if (t >= 0) mueve(e + p, e + o, f[t]);
        key[s] = p; if (t >= 0) key[t] = o;
        for (int a : win[s]) d += W(Q, seq, key, a);
        if (t >= 0) for (int a : win[t]) {
            if (seq[a] == s || seq[a+1] == s || seq[a+2] == s || seq[a+3] == s) continue;
            d += W(Q, seq, key, a);
        }
        if (d >= 0 || r.unif() < expf((float)(d / T))) {
            cur += d;
            if (cur > best) { best = cur; bk.assign(key, key + nsym); }
        } else {
            key[s] = o; if (t >= 0) key[t] = o2;
            cnt[b + o] += f[s]; cnt[b + p] -= f[s];
            if (t >= 0) { cnt[e + p] += f[t]; cnt[e + o] -= f[t]; }
        }
    }
    for (int i = 0; i < nsym; i++) key[i] = bk[i];
    return best;
}

