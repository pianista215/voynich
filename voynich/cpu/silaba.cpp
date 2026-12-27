// Solver de SÍLABA POR PARTES (E112): cada símbolo pertenece a una CLASE (p. ej. 0 = principio de palabra → ataque de sílaba,
// 1 = final de palabra → rima de sílaba) y solo puede traducirse por una UNIDAD de su clase (cadena de 0..k letras, del inventario de
// la lengua para esa clase; la cadena vacía está permitida). Varios símbolos pueden dar la misma unidad (homófonos).
// Igual que nomen.cpp: puntuación = Σ log10 P(d|abc) sobre el texto llano continuo − klw·(entropía por clase); delta EXACTA por
// segmentos con margen ≥ 3 letras. seq[i] = -1 → ilegible (corta las ventanas).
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

struct Ctx {
    int n, nsym;
    const int *seq, *doff;
    const uint8_t *dlet;
    const float *Q;
    std::vector<int> key;
    std::vector<std::vector<int>> occ;
    int ulen(int u) const { return doff[u + 1] - doff[u]; }
    int tlen(int i, const std::vector<int> &k) const { return seq[i] < 0 ? 1 : ulen(k[seq[i]]); }
    void emit(int i, const std::vector<int> &k, std::vector<uint8_t> &out) const {
        int s = seq[i];
        if (s < 0) { out.push_back(255); return; }
        int u = k[s];
        for (int j = doff[u]; j < doff[u + 1]; j++) out.push_back(dlet[j]);
    }
    double score_text(const std::vector<uint8_t> &t) const {
        double sc = 0;
        for (size_t a = 0; a + 3 < t.size(); a++) {
            if (t[a] == 255 || t[a + 1] == 255 || t[a + 2] == 255 || t[a + 3] == 255) continue;
            sc += Q[((t[a] * 24 + t[a + 1]) * 24 + t[a + 2]) * 24 + t[a + 3]];
        }
        return sc;
    }
    void segmentos(const int *C, int nc, std::vector<std::pair<int, int>> &segs) const {
        std::vector<int> pos;
        for (int c = 0; c < nc; c++) pos.insert(pos.end(), occ[C[c]].begin(), occ[C[c]].end());
        std::sort(pos.begin(), pos.end());
        segs.clear();
        for (int i : pos) {
            int L = i, acc = 0;
            while (L > 0 && acc < 3) { L--; acc += tlen(L, key); }
            int R = i; acc = 0;
            while (R < n - 1 && acc < 3) { R++; acc += tlen(R, key); }
            if (!segs.empty() && L <= segs.back().second) segs.back().second = std::max(segs.back().second, R);
            else segs.push_back({L, R});
        }
    }
    double delta(const int *C, int nc, const std::vector<int> &knew, std::vector<std::pair<int, int>> &segs,
                 std::vector<uint8_t> &buf) const {
        segmentos(C, nc, segs);
        double d = 0;
        for (auto &sg : segs) {
            buf.clear(); for (int i = sg.first; i <= sg.second; i++) emit(i, knew, buf); d += score_text(buf);
            buf.clear(); for (int i = sg.first; i <= sg.second; i++) emit(i, key, buf); d -= score_text(buf);
        }
        return d;
    }
};

static inline double hh(double c, double N) { return c <= 0 ? 0.0 : c * log10(c / N); }

// cls[s] = clase del símbolo; cbeg[ncls+1] = rango de unidades de cada clase (índices globales); doff[nu+1], dlet = letras de
// las unidades; ucum[nu] = peso acumulado DENTRO de cada clase para proponer unidades (∝ frecuencia^alfa).
// key[s] (entrada/salida) = unidad global (dentro del rango de su clase). Devuelve la mejor puntuación.
extern "C" double silaba_sa(int n, const int *seq, int nsym, const int *cls, int ncls, const int *cbeg, const int *doff,
                            const uint8_t *dlet, const float *ucum, const float *Q, int *key, long iters, float T0, float T1,
                            float klw, unsigned seed)
{
    Ctx X; X.n = n; X.nsym = nsym; X.seq = seq; X.doff = doff; X.dlet = dlet; X.Q = Q;
    X.key.assign(key, key + nsym); X.occ.assign(nsym, {});
    int nu = cbeg[ncls];
    std::vector<double> f(nsym, 0);
    for (int i = 0; i < n; i++) if (seq[i] >= 0) { X.occ[seq[i]].push_back(i); f[seq[i]]++; }
    std::vector<std::vector<int>> grupo(ncls);
    for (int s = 0; s < nsym; s++) if (f[s] > 0) grupo[cls[s]].push_back(s);
    std::vector<int> clases; for (int c = 0; c < ncls; c++) if (!grupo[c].empty()) clases.push_back(c);
    std::vector<double> cu(nu, 0), Nc(ncls, 0);
    for (int s = 0; s < nsym; s++) { cu[X.key[s]] += f[s]; Nc[cls[s]] += f[s]; }
    std::vector<uint8_t> all; for (int i = 0; i < n; i++) X.emit(i, X.key, all);
    double cur = X.score_text(all);
    for (int u = 0; u < nu; u++) {
        int c = 0; while (u >= cbeg[c + 1]) c++;
        cur -= klw * hh(cu[u], Nc[c]);
    }
    double best = cur; std::vector<int> bk = X.key;
    Rng r(seed);
    std::vector<int> knew = X.key;
    std::vector<std::pair<int, int>> segs; std::vector<uint8_t> buf;
    for (long it = 0; it < iters; it++) {
        float T = T0 * powf(T1 / T0, (float)it / iters);
        int c = clases[r.next() % clases.size()];
        const std::vector<int> &G = grupo[c];
        int s = G[r.next() % G.size()], t = -1;
        int C[2]; int nc = 1; C[0] = s;
        int o = X.key[s], p;
        if (r.unif() < 0.3f && G.size() > 1) {
            t = G[r.next() % G.size()];
            if (t == s || X.key[t] == o) continue;
            p = X.key[t]; C[1] = t; nc = 2;
        } else {
            int a = cbeg[c], b = cbeg[c + 1];
            float base = a > 0 ? ucum[a - 1] : 0.f;
            float u = base + r.unif() * (ucum[b - 1] - base);
            p = (int)(std::upper_bound(ucum + a, ucum + b, u) - ucum);
            if (p >= b) p = b - 1;
            if (p == o) continue;
        }
        knew[s] = p; if (t >= 0) knew[t] = o;
        double d = X.delta(C, nc, knew, segs, buf);
        double N = Nc[c];
        double e0 = hh(cu[o], N) + hh(cu[p], N);
        double fo = f[s], ft = t >= 0 ? f[t] : 0;
        double co = cu[o] - fo + ft, cp = cu[p] + fo - ft;
        double e1 = hh(co, N) + hh(cp, N);
        d -= klw * (e1 - e0);
        if (d >= 0 || r.unif() < expf((float)(d / T))) {
            X.key[s] = p; if (t >= 0) X.key[t] = o;
            cu[o] = co; cu[p] = cp;
            cur += d;
            if (cur > best) { best = cur; bk = X.key; }
        } else {
            knew[s] = o; if (t >= 0) knew[t] = p;
        }
    }
    for (int s = 0; s < nsym; s++) key[s] = bk[s];
    return best;
}
