// E75 · Homofónico con reparto DE ÉPOCA: cada letra admite entre mn[l] y mx[l] signos distintos (vocales varios, consonantes 1-2).
// Como pareja_sa (una sola tabla), pero: (1) solo movimientos que respetan el reparto; (2) ventanas de 4 signos agrupadas con su
// número de apariciones. g: ng*4 signos; w: ng apariciones; f: apariciones de cada signo. key entra ya válida.
// fijo (o nulo): símbolos cuya letra no cambia (E84). pswap: fracción de intercambios.
#include <cmath>
#include <cstdint>
#include <vector>
struct Rng {
    uint64_t s;
    explicit Rng(uint64_t x) : s(x * 0x9E3779B97F4A7C15ULL + 88172645463325252ULL) {}
    uint32_t next() { s ^= s << 13; s ^= s >> 7; s ^= s << 17; return (uint32_t)(s >> 11); }
    float unif() { return (next() & 0xFFFFFF) / 16777216.f; }
};
extern "C" double epoca_sa(int ng, const int *g, const float *w, int nsym, const double *f, const float *Q, const int *mn,
                           const int *mx, uint8_t *key, long iters, float T0, float T1, unsigned seed, const uint8_t *fijo, float pswap)
{
    std::vector<std::vector<int>> win(nsym);
    for (int a = 0; a < ng; a++) for (int d = 0; d < 4; d++) {
        auto &v = win[g[4 * a + d]];
        if (v.empty() || v.back() != a) v.push_back(a);
    }
    auto W = [&](int a) { const int *x = g + 4 * a; return (double)w[a] * Q[((key[x[0]] * 24 + key[x[1]]) * 24 + key[x[2]]) * 24 + key[x[3]]]; };
    auto tiene = [&](int a, int s) { const int *x = g + 4 * a; return x[0] == s || x[1] == s || x[2] == s || x[3] == s; };
    auto h = [](double c) { return c <= 0 ? 0.0 : c * log10(c); };
    double c[24] = {0}; int nt[24] = {0};
    for (int s = 0; s < nsym; s++) { c[key[s]] += f[s]; nt[key[s]]++; }
    double cur = 0;
    for (int a = 0; a < ng; a++) cur += W(a);
    for (int l = 0; l < 24; l++) cur -= h(c[l]);
    double best = cur; std::vector<uint8_t> bk(key, key + nsym);
    Rng r(seed);
    for (long it = 0; it < iters; it++) {
        float T = T0 * powf(T1 / T0, (float)it / iters);
        int s = r.next() % nsym, t = -1, o = key[s], p;
        if (fijo && fijo[s]) continue;
        if (r.unif() < pswap) { t = r.next() % nsym; p = key[t]; if (p == o || (fijo && fijo[t])) continue; }
        else { p = r.next() % 24; if (p == o || nt[p] >= mx[p] || nt[o] <= mn[o]) continue; }
        double d = 0, m = f[s] - (t >= 0 ? f[t] : 0);
        auto suma = [&](double sg) {
            for (int a : win[s]) d += sg * W(a);
            if (t >= 0) for (int a : win[t]) if (!tiene(a, s)) d += sg * W(a);
        };
        suma(-1);
        d += h(c[o]) + h(c[p]) - h(c[o] - m) - h(c[p] + m);
        key[s] = p; if (t >= 0) key[t] = o;
        suma(1);
        if (d >= 0 || r.unif() < expf((float)(d / T))) {
            cur += d; c[o] -= m; c[p] += m;
            if (t < 0) { nt[o]--; nt[p]++; }
            if (cur > best) { best = cur; bk.assign(key, key + nsym); }
        } else { key[s] = o; if (t >= 0) key[t] = p; }
    }
    for (int i = 0; i < nsym; i++) key[i] = bk[i];
    return best;
}
