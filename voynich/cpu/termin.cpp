// Solver homofónico con UNIDADES de 1-3 letras (hipótesis "el final de palabra es una terminación abreviada", E55).
// clave[símbolo] -> unidad; cada tabla (cls) tiene su lista de unidades permitidas (raíz: letras; rima: terminaciones).
// Puntuación = Σ log10 P(letra | 3 anteriores) − klw·Σ c·log(c/N) por tabla. El coste de la posición j depende solo
// de los símbolos j-3..j (toda unidad tiene >= 1 letra), así que cambiar un símbolo toca sus apariciones y las 3 siguientes.
#include <cmath>
#include <cstdint>
#include <vector>
struct Rng {
    uint64_t s;
    explicit Rng(uint64_t x) : s(x * 0x9E3779B97F4A7C15ULL + 88172645463325252ULL) {}
    uint32_t next() { s ^= s << 13; s ^= s >> 7; s ^= s << 17; return (uint32_t)(s >> 11); }
    float unif() { return (next() & 0xFFFFFF) / 16777216.f; }
};
struct Ctx { const int *seq; const int *key; const uint8_t *ul, *ut; const float *Q; };
static inline double pos(const Ctx &c, int j) {
    if (c.seq[j] < 0) return 0;
    int L[12], m = 0, own = 0;
    for (int i = j < 3 ? 0 : j - 3; i <= j; i++) {
        if (c.seq[i] < 0) { m = 0; continue; }
        int u = c.key[c.seq[i]];
        if (i == j) own = m;
        for (int k = 0; k < c.ul[u]; k++) L[m++] = c.ut[u * 3 + k];
    }
    double v = 0;
    for (int d = own < 3 ? 3 : own; d < m; d++) v += c.Q[((L[d-3] * 24 + L[d-2]) * 24 + L[d-1]) * 24 + L[d]];
    return v;
}
// per: premio por letra (compensa que las unidades largas cuestan más; ~ entropía por letra de la lengua si se desea)
extern "C" double termin_sa(int n, const int *seq, int nsym, const int *cls, int ncls, int nunit, const uint8_t *ul,
                            const uint8_t *ut, const int *lst, const int *lstoff, const float *Q, int *key, long iters,
                            float T0, float T1, float klw, unsigned seed)
{
    std::vector<std::vector<int>> aff(nsym);
    std::vector<int> f(nsym, 0);
    std::vector<double> cnt((size_t)ncls * nunit, 0.0), Nc(ncls, 0.0);
    for (int j = 0; j < n; j++) if (seq[j] >= 0) {
        f[seq[j]]++; cnt[cls[seq[j]] * nunit + key[seq[j]]]++; Nc[cls[seq[j]]]++;
        for (int i = j < 3 ? 0 : j - 3; i <= j; i++) if (seq[i] >= 0) {
            auto &v = aff[seq[i]];
            if (v.empty() || v.back() != j) v.push_back(j);
        }
    }
    Ctx c{seq, key, ul, ut, Q};
    auto h = [&](double x, int q) { return x <= 0 ? 0.0 : x * log10(x / Nc[q / nunit]); };
    auto en = [&](int s, int j) { for (int i = j < 3 ? 0 : j - 3; i <= j; i++) if (seq[i] == s) return true; return false; };
    double cur = 0;
    for (int j = 0; j < n; j++) cur += pos(c, j);
    for (size_t q = 0; q < cnt.size(); q++) cur -= klw * h(cnt[q], (int)q);
    double best = cur;
    std::vector<int> bk(key, key + nsym);
    Rng r(seed);
    for (long it = 0; it < iters; it++) {
        float T = T0 * powf(T1 / T0, (float)it / iters);
        int s = r.next() % nsym, t = -1, o = key[s], b = cls[s], p;
        if (r.unif() < 0.35f) {
            t = r.next() % nsym;
            if (cls[t] != b || key[t] == o) continue;
            p = key[t];
        } else {
            p = lst[lstoff[b] + r.next() % (lstoff[b + 1] - lstoff[b])];
            if (p == o) continue;
        }
        double d = 0;
        auto suma = [&](double sg) {
            for (int j : aff[s]) d += sg * pos(c, j);
            if (t >= 0) for (int j : aff[t]) if (!en(s, j)) d += sg * pos(c, j);
        };
        int dm = f[s] - (t >= 0 ? f[t] : 0), qo = b * nunit + o, qp = b * nunit + p;
        suma(-1);
        key[s] = p; if (t >= 0) key[t] = o;
        suma(+1);
        double h0 = h(cnt[qo], qo) + h(cnt[qp], qp);
        cnt[qo] -= dm; cnt[qp] += dm;
        d -= klw * (h(cnt[qo], qo) + h(cnt[qp], qp) - h0);
        if (d >= 0 || r.unif() < expf((float)(d / T))) {
            cur += d;
            if (cur > best) { best = cur; bk.assign(key, key + nsym); }
        } else { key[s] = o; if (t >= 0) key[t] = p; cnt[qo] += dm; cnt[qp] -= dm; }
    }
    for (int i = 0; i < nsym; i++) key[i] = bk[i];
    return best;
}
