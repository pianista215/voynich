// E72 "bolsa de palabras": como pareja.cpp, pero con alfabeto de nl letras (24 + ESPACIO = 25) y símbolos fijos.
// El texto es una lista de palabras separadas por el símbolo ESPACIO (fijo a la letra 24); el modelo de lengua se entrena
// con las palabras del corpus BARAJADAS, así que la puntuación solo ve el interior de cada palabra y sus bordes:
// no depende del orden de las palabras (inmune a un "puzzle" de palabras o trozos más grandes).
#include <cmath>
#include <cstdint>
#include <vector>
struct Rng {
    uint64_t s;
    explicit Rng(uint64_t x) : s(x * 0x9E3779B97F4A7C15ULL + 88172645463325252ULL) {}
    uint32_t next() { s ^= s << 13; s ^= s >> 7; s ^= s << 17; return (uint32_t)(s >> 11); }
    float unif() { return (next() & 0xFFFFFF) / 16777216.f; }
};
// nl: tamaño del alfabeto del modelo (Q tiene nl^4 entradas); nlet: letras que puede recibir un símbolo libre (24).
extern "C" double bolsa_sa(int n, const int *seq, int nsym, int nl, int nlet, const float *Q, const float *uni,
                           uint8_t *key, long iters, float T0, float T1, float klw, unsigned seed, const uint8_t *fijo)
{
    auto W = [&](int a) { return Q[((key[seq[a]] * nl + key[seq[a + 1]]) * nl + key[seq[a + 2]]) * nl + key[seq[a + 3]]]; };
    std::vector<std::vector<int>> win(nsym);
    for (int a = 0; a + 3 < n; a++) {
        if (seq[a] < 0 || seq[a + 1] < 0 || seq[a + 2] < 0 || seq[a + 3] < 0) continue;
        for (int d = 0; d < 4; d++) {
            auto &v = win[seq[a + d]];
            if (v.empty() || v.back() != a) v.push_back(a);
        }
    }
    std::vector<int> f(nsym, 0);
    std::vector<double> cnt(nl, 0.0);
    double N = 0;
    for (int i = 0; i < n; i++) if (seq[i] >= 0 && !fijo[seq[i]]) { f[seq[i]]++; cnt[key[seq[i]]]++; N++; }
    (void)uni;
    auto h = [&](double c) { return c <= 0 ? 0.0 : c * log10(c / N); };
    double cur = 0;
    for (int a = 0; a + 3 < n; a++) if (seq[a] >= 0 && seq[a+1] >= 0 && seq[a+2] >= 0 && seq[a+3] >= 0) cur += W(a);
    for (int l = 0; l < nl; l++) cur -= klw * h(cnt[l]);
    double best = cur;
    std::vector<uint8_t> bk(key, key + nsym);
    Rng r(seed);
    for (long it = 0; it < iters; it++) {
        float T = T0 * powf(T1 / T0, (float)it / iters);
        int s = r.next() % nsym, t = -1, o = key[s], p, o2 = 0;
        if (fijo[s]) continue;
        if (r.unif() < 0.35f) {
            t = r.next() % nsym; p = key[t]; o2 = p;
            if (p == o || fijo[t]) continue;
        } else { p = r.next() % nlet; if (p == o) continue; }
        double d = 0;
        for (int a : win[s]) d -= W(a);
        if (t >= 0) for (int a : win[t]) {
            if (seq[a] == s || seq[a+1] == s || seq[a+2] == s || seq[a+3] == s) continue;
            d -= W(a);
        }
        auto mueve = [&](int de, int a, double m) {
            double v = h(cnt[de]) + h(cnt[a]);
            cnt[de] -= m; cnt[a] += m;
            d -= klw * (h(cnt[de]) + h(cnt[a]) - v);
        };
        mueve(o, p, f[s]); if (t >= 0) mueve(p, o, f[t]);
        key[s] = p; if (t >= 0) key[t] = o;
        for (int a : win[s]) d += W(a);
        if (t >= 0) for (int a : win[t]) {
            if (seq[a] == s || seq[a+1] == s || seq[a+2] == s || seq[a+3] == s) continue;
            d += W(a);
        }
        if (d >= 0 || r.unif() < expf((float)(d / T))) {
            cur += d;
            if (cur > best) { best = cur; bk.assign(key, key + nsym); }
        } else {
            key[s] = o; if (t >= 0) key[t] = o2;
            cnt[o] += f[s]; cnt[p] -= f[s];
            if (t >= 0) { cnt[p] += f[t]; cnt[o] -= f[t]; }
        }
    }
    for (int i = 0; i < nsym; i++) key[i] = bk[i];
    return best;
}
