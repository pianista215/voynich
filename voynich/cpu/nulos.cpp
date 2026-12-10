// Homofónico de clave única CON NULOS (E60): clave[símbolo] -> letra 0..23 o 24 = nulo (el glifo no vale nada).
// Puntuación = Σ log10 P(d|abc) sobre las letras NO nulas − Σ_l c_l·log10(c_l/N1). Es la verosimilitud exacta de
// "cada símbolo es letra o relleno": un nulo aporta 0, así que no hace falta penalización (solo un tope `maxnul`).
// Los nulos se saltan al buscar las 3 letras anteriores; -1 = corte.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <vector>
struct Rng {
    uint64_t s;
    explicit Rng(uint64_t x) : s(x * 0x9E3779B97F4A7C15ULL + 88172645463325252ULL) {}
    uint32_t next() { s ^= s << 13; s ^= s >> 7; s ^= s << 17; return (uint32_t)(s >> 11); }
    float unif() { return (next() & 0xFFFFFF) / 16777216.f; }
};
static const int NUL = 24;
extern "C" double nulos_sa(int n, const int *seq, int nsym, const float *Q, uint8_t *key, long iters, float T0, float T1,
                           float pnul, int maxnul, unsigned seed)
{
    std::vector<std::vector<int>> pos(nsym);
    for (int i = 0; i < n; i++) if (seq[i] >= 0) pos[seq[i]].push_back(i);
    std::vector<uint8_t> x(n);                          // letra de cada posición; 255 = corte
    for (int i = 0; i < n; i++) x[i] = seq[i] < 0 ? 255 : key[seq[i]];
    std::vector<int> st(n, 0); int stamp = 0;
    auto val = [&](int i) -> float {                    // x[i] es letra
        int c[3], m = 0;
        for (int j = i - 1; j >= 0 && m < 3; j--) { if (x[j] == 255) return 0; if (x[j] != NUL) c[m++] = x[j]; }
        return m < 3 ? 0.f : Q[((c[2] * 24 + c[1]) * 24 + c[0]) * 24 + x[i]];
    };
    auto suma = [&](int s, int t) {                     // puntuación de las posiciones que dependen de s (y t)
        double d = 0; stamp++;
        for (int z = 0; z < 2; z++) {
            int u = z ? t : s; if (u < 0) break;
            for (int i : pos[u]) {
                int m = 0;
                if (x[i] < NUL && st[i] != stamp) { st[i] = stamp; d += val(i); }
                for (int j = i + 1; j < n && m < 3; j++) {
                    if (x[j] == 255) break;
                    if (x[j] == NUL) continue;
                    m++;
                    if (st[j] != stamp) { st[j] = stamp; d += val(j); }
                }
            }
        }
        return d;
    };
    auto pon = [&](int s, int l) { key[s] = l; for (int i : pos[s]) x[i] = l; };
    std::vector<double> c(25, 0.0);
    for (int s = 0; s < nsym; s++) c[key[s]] += pos[s].size();
    auto H = [&]() { double N1 = 0, h = 0; for (int l = 0; l < 24; l++) { N1 += c[l]; if (c[l] > 0) h += c[l] * log10(c[l]); }
                     return h - (N1 > 0 ? N1 * log10(N1) : 0); };
    double cur = 0;
    for (int i = 0; i < n; i++) if (x[i] < NUL) cur += val(i);
    cur -= H();
    double best = cur; std::vector<uint8_t> bk(key, key + nsym);
    Rng r(seed);
    for (long it = 0; it < iters; it++) {
        float T = T0 * powf(T1 / T0, (float)it / iters);
        int s = r.next() % nsym, t = -1, o = key[s], p;
        if (r.unif() < 0.35f) { t = r.next() % nsym; p = key[t]; }
        else p = r.unif() < pnul ? NUL : (int)(r.next() % 24);
        if (p == o) continue;
        double fs = pos[s].size(), ft = t >= 0 ? pos[t].size() : 0;
        double nn = c[NUL] + (p == NUL ? fs : o == NUL ? -fs : 0) + (t < 0 ? 0 : o == NUL ? ft : p == NUL ? -ft : 0);
        if (nn > maxnul && nn > c[NUL]) continue;
        double d = -suma(s, t) + H();
        pon(s, p); c[o] -= fs; c[p] += fs;
        if (t >= 0) { pon(t, o); c[p] -= ft; c[o] += ft; }
        d += suma(s, t) - H();
        if (d >= 0 || r.unif() < expf((float)(d / T))) {
            cur += d;
            if (cur > best) { best = cur; bk.assign(key, key + nsym); }
        } else {
            pon(s, o); c[p] -= fs; c[o] += fs;
            if (t >= 0) { pon(t, p); c[o] -= ft; c[p] += ft; }
        }
    }
    for (int i = 0; i < nsym; i++) key[i] = bk[i];
    return best;
}
