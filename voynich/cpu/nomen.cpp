// Solver de NOMENCLÁTOR (E105): cada símbolo es o bien una LETRA (palabras deletreadas con homófonos) o bien una PALABRA-CÓDIGO
// (una palabra entera de la lengua, de un diccionario). La salida tiene longitud variable: cambiar una palabra-código cambia la
// longitud de su trozo. Puntuación = Σ log10 P(d|abc) sobre el texto llano continuo + klw·(entropía por clase) (verosimilitud
// homofónica, como pareja.cpp). Delta EXACTA por segmentos: alrededor de cada aparición de los símbolos que cambian se toma un
// margen de ≥ 3 letras de tokens que no cambian; toda ventana de 4 que toca una letra cambiada cae dentro del segmento.
// seq[i] = -1 -> ilegible (corta las ventanas).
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
    int n, nsym, nd;
    const int *seq, *isw, *doff;
    const uint8_t *dlet;
    const float *Q;
    std::vector<int> key;
    std::vector<std::vector<int>> occ;
    int len_of(int s, const std::vector<int> &k) const { return isw[s] ? doff[k[s] + 1] - doff[k[s]] : 1; }
    int tlen(int i, const std::vector<int> &k) const { return seq[i] < 0 ? 1 : len_of(seq[i], k); }
    void emit(int i, const std::vector<int> &k, std::vector<uint8_t> &out) const {
        int s = seq[i];
        if (s < 0) { out.push_back(255); return; }
        if (!isw[s]) { out.push_back((uint8_t)k[s]); return; }
        for (int j = doff[k[s]]; j < doff[k[s] + 1]; j++) out.push_back(dlet[j]);
    }
    double score_text(const std::vector<uint8_t> &t) const {
        double sc = 0;
        for (size_t a = 0; a + 3 < t.size(); a++) {
            if (t[a] == 255 || t[a + 1] == 255 || t[a + 2] == 255 || t[a + 3] == 255) continue;
            sc += Q[((t[a] * 24 + t[a + 1]) * 24 + t[a + 2]) * 24 + t[a + 3]];
        }
        return sc;
    }
    // segmentos (inicio, fin) en tokens alrededor de las apariciones de los símbolos de C, con margen ≥ 3 letras, fusionados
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

// isw[s]: 0 = letra, 1 = palabra-código. dict: doff[nd+1], dlet (letras 0..23). dfreq: peso para proponer palabras (prob.).
// key[s] (entrada/salida): letra o índice del diccionario. Devuelve la mejor puntuación (y deja la mejor clave en key).
extern "C" double nomen_sa(int n, const int *seq, int nsym, const int *isw, int nd, const int *doff, const uint8_t *dlet,
                           const float *dcum, const float *Q, int *key, long iters, float T0, float T1, float klw, unsigned seed)
{
    Ctx X; X.n = n; X.nsym = nsym; X.nd = nd; X.seq = seq; X.isw = isw; X.doff = doff; X.dlet = dlet; X.Q = Q;
    X.key.assign(key, key + nsym); X.occ.assign(nsym, {});
    std::vector<double> f(nsym, 0);
    for (int i = 0; i < n; i++) if (seq[i] >= 0) { X.occ[seq[i]].push_back(i); f[seq[i]]++; }
    std::vector<int> letras, codigos;
    for (int s = 0; s < nsym; s++) (isw[s] ? codigos : letras).push_back(s);
    std::vector<double> cl(24, 0), cw(nd, 0);
    double Nl = 0, Nw = 0;
    for (int s = 0; s < nsym; s++) { if (isw[s]) { cw[X.key[s]] += f[s]; Nw += f[s]; } else { cl[X.key[s]] += f[s]; Nl += f[s]; } }
    std::vector<uint8_t> all; for (int i = 0; i < n; i++) X.emit(i, X.key, all);
    double cur = X.score_text(all);
    for (int l = 0; l < 24; l++) cur -= klw * hh(cl[l], Nl);
    for (int w = 0; w < nd; w++) cur -= klw * hh(cw[w], Nw);
    double best = cur; std::vector<int> bk = X.key;
    Rng r(seed);
    std::vector<int> knew = X.key;
    std::vector<std::pair<int, int>> segs; std::vector<uint8_t> buf;
    auto propone_palabra = [&]() {
        float u = r.unif() * dcum[nd - 1];
        return (int)(std::upper_bound(dcum, dcum + nd, u) - dcum) % nd;
    };
    for (long it = 0; it < iters; it++) {
        float T = T0 * powf(T1 / T0, (float)it / iters);
        bool usa_codigo = !codigos.empty() && (letras.empty() || r.unif() < 0.5f);
        const std::vector<int> &grupo = usa_codigo ? codigos : letras;
        int s = grupo[r.next() % grupo.size()], t = -1;
        int C[2]; int nc = 1; C[0] = s;
        int o = X.key[s], p;
        if (r.unif() < 0.3f && grupo.size() > 1) {      // intercambio dentro de la misma clase
            t = grupo[r.next() % grupo.size()];
            if (t == s || X.key[t] == o) continue;
            p = X.key[t]; C[1] = t; nc = 2;
        } else {
            p = usa_codigo ? propone_palabra() : (int)(r.next() % 24);
            if (p == o) continue;
        }
        knew[s] = p; if (t >= 0) knew[t] = o;
        double d = X.delta(C, nc, knew, segs, buf);
        // entropía por clase
        std::vector<double> &cc = usa_codigo ? cw : cl; double N = usa_codigo ? Nw : Nl;
        double e0 = hh(cc[o], N) + hh(cc[p], N);
        double fo = f[s], ft = t >= 0 ? f[t] : 0;
        double co = cc[o] - fo + ft, cp = cc[p] + fo - ft;
        double e1 = hh(co, N) + hh(cp, N);
        d -= klw * (e1 - e0);
        if (d >= 0 || r.unif() < expf((float)(d / T))) {
            X.key[s] = p; if (t >= 0) X.key[t] = o;
            cc[o] = co; cc[p] = cp;
            cur += d;
            if (cur > best) { best = cur; bk = X.key; }
        } else {
            knew[s] = o; if (t >= 0) knew[t] = p;
        }
    }
    for (int s = 0; s < nsym; s++) key[s] = bk[s];
    return best;
}
