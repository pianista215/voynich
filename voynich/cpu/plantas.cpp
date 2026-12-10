// Primera palabra de cada página = nombre de planta (E58). clave[glifo]->letra; puntuación = Σ_páginas máx_nombres
// g(letras iniciales que coinciden), con g = L² si el nombre se agota o la palabra se agota (palabra = nombre abreviado), y
// 0 si hay menos de 3 letras. Homofónico; recocido simple (116 palabras: se recalculan solo las que contienen el glifo).
#include <cmath>
#include <cstdint>
#include <vector>
struct Rng { uint64_t s; explicit Rng(uint64_t x): s(x*0x9E3779B97F4A7C15ULL+88172645463325252ULL) {}
  uint32_t next(){ s^=s<<13; s^=s>>7; s^=s<<17; return (uint32_t)(s>>11);} float unif(){ return (next()&0xFFFFFF)/16777216.f; } };
static float pal(const int *w, int n, const int *key, const int *names, const int *noff, int nn) {
    int best = 0;
    for (int k = 0; k < nn; k++) {
        const int *x = names + noff[k]; int m = noff[k + 1] - noff[k], L = 0;
        while (L < n && L < m && key[w[L]] == x[L]) L++;
        int v = (L >= 3 && (L == n)) ? L * L : (L >= 4 ? L * L / 3 : 0);  // palabra entera / solo el principio
        if (v > best) best = v;
    }
    return (float)best;
}
extern "C" float plantas_sa(int nw, const int *w, const int *off, int nsym, const int *names, const int *noff, int nn,
                            int *key, long iters, float T0, float T1, unsigned seed)
{
    std::vector<std::vector<int>> in(nsym);
    for (int i = 0; i < nw; i++) for (int j = off[i]; j < off[i + 1]; j++)
        if (in[w[j]].empty() || in[w[j]].back() != i) in[w[j]].push_back(i);
    std::vector<float> sc(nw); float cur = 0;
    for (int i = 0; i < nw; i++) cur += sc[i] = pal(w + off[i], off[i + 1] - off[i], key, names, noff, nn);
    float best = cur; std::vector<int> bk(key, key + nsym); std::vector<float> nv(nw);
    Rng r(seed);
    for (long it = 0; it < iters; it++) {
        float T = T0 * powf(T1 / T0, (float)it / iters), d = 0;
        int s = r.next() % nsym, o = key[s], t = -1, p = r.next() % 24;
        if (r.unif() < .3f) { t = r.next() % nsym; p = key[t]; }
        if (p == o) continue;
        key[s] = p; if (t >= 0) key[t] = o;
        for (int q = 0; q < (t >= 0 ? 2 : 1); q++) for (int i : in[q ? t : s]) nv[i] = sc[i];
        for (int q = 0; q < (t >= 0 ? 2 : 1); q++) for (int i : in[q ? t : s]) {
            float v = pal(w + off[i], off[i + 1] - off[i], key, names, noff, nn);
            d += v - nv[i]; nv[i] = v;
        }
        if (d >= 0 || r.unif() < expf(d / T)) {
            for (int q = 0; q < (t >= 0 ? 2 : 1); q++) for (int i : in[q ? t : s]) sc[i] = nv[i];
            cur += d; if (cur > best) { best = cur; bk.assign(key, key + nsym); }
        } else { key[s] = o; if (t >= 0) key[t] = p; }
    }
    for (int i = 0; i < nsym; i++) key[i] = bk[i];
    return best;
}
