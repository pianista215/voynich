// Ataque a la hipótesis de los ANILLOS (idea del usuario, 2026-12-06): disco tipo César con los glifos
// del Voynich en el anillo exterior (orden desconocido) y el alfabeto ORDENADO en el interior, que gira
// k pasos por cada palabra del manuscrito. Varios anillos (n <= 4):
//   alt: la palabra j usa el anillo (j mod n), cada uno con su desfase off[r] (off[0] = 0)
//   odo: cuentakilómetros: el 2º anillo avanza k2 pasos por cada vuelta (24 palabras) del primero
// letra(g, j) = (key[g] + k*j + off[j mod n] + k2*(j/24)) mod 24
//
// Búsqueda: BACKTRACKING POR PALABRAS CON PODA (beam). Se recorren las palabras en orden; cada rama
// asigna a la palabra j una palabra del diccionario de su longitud CONSISTENTE con lo ya fijado (fija
// glifos nuevos), o la deja "desconocida" con penalización. Los parámetros desconocidos (k, desfases,
// k2) se ramifican la primera vez que una palabra los necesita. Se conservan las B mejores ramas
// (montículo de mínimos, sin duplicados). Diccionario ordenado por frecuencia: por rama solo se toman
// las `per_parent` palabras consistentes más frecuentes.
#include <algorithm>
#include <cstdint>
#include <cstring>
#include <queue>
#include <unordered_set>
#include <vector>

static const int NL = 24, MAXG = 64, MAXL = 16;
static const unsigned char U = 255;

struct State {
    unsigned char key[MAXG];
    unsigned char keyinv[NL];
    unsigned char k, k2, off[4];
    float score;
    uint64_t hash() const {
        uint64_t h = 1469598103934665603ULL;
        for (int i = 0; i < MAXG; i++) { h ^= key[i]; h *= 1099511628211ULL; }
        h ^= k; h *= 1099511628211ULL; h ^= k2; h *= 1099511628211ULL;
        for (int i = 0; i < 4; i++) { h ^= off[i]; h *= 1099511628211ULL; }
        return h;
    }
};

struct Cmp { bool operator()(const State &a, const State &b) const { return a.score > b.score; } };

struct Ctx {
    int nrings, odo, injective, ntok;
};

// desplazamiento de la palabra j; devuelve false si falta algún parámetro (y dice cuál)
static inline bool shift_of(const State &s, const Ctx &c, int j, int &sh, int &need) {
    sh = 0; need = -1;
    if (j % NL) { if (s.k == U) { need = 0; return false; } sh += s.k * j; }
    if (!c.odo && c.nrings > 1) {
        int r = j % c.nrings;
        if (r) { if (s.off[r] == U) { need = 1 + r; return false; } sh += s.off[r]; }
    }
    if (c.odo && j >= NL) { if (s.k2 == U) { need = 5; return false; } sh += s.k2 * (j / NL); }
    sh %= NL;
    return true;
}

// intenta asignar la palabra del diccionario `d` (longitud L) a los glifos `g` con desplazamiento sh
static inline bool apply(State &t, const Ctx &c, const unsigned char *g, const unsigned char *d, int L, int sh) {
    for (int i = 0; i < L; i++) {
        int gi = g[i];
        if (gi >= c.ntok) return false;
        int want = d[i];
        if (t.key[gi] != U) {
            if ((t.key[gi] + sh) % NL != want) return false;
        } else {
            int p = ((want - sh) % NL + NL) % NL;
            if (c.injective && t.keyinv[p] != U) return false;
            t.key[gi] = (unsigned char)p;
            if (c.injective) t.keyinv[p] = (unsigned char)gi;
        }
    }
    return true;
}

extern "C" float ring_solve(
    int nwords, const int *order, const int *woff, const int *wlen, const unsigned char *glyphs, int ntok,
    int nrings, int odo, int injective, int fixed_k,
    const int *dcount, const int *doff, const int *lpoff, const unsigned char *dlet, const float *dlogp,
    int beam, int per_parent, float skip_pen,
    unsigned char *key_out, int *params_out)
{
    Ctx c{nrings, odo, injective, ntok};
    std::vector<State> cur(1);
    State &s0 = cur[0];
    memset(s0.key, U, sizeof s0.key); memset(s0.keyinv, U, sizeof s0.keyinv);
    s0.k = fixed_k > 0 ? (unsigned char)fixed_k : U; s0.k2 = odo ? U : 0;
    memset(s0.off, U, sizeof s0.off); s0.off[0] = 0;
    if (odo || nrings == 1) for (int r = 1; r < 4; r++) s0.off[r] = 0;
    s0.score = 0.f;

    std::vector<State> expanded;
    for (int idx = 0; idx < nwords; idx++) {
        const int j = order[idx];  // orden de recorrido libre; j = posición real (para el giro)
        const unsigned char *g = glyphs + woff[j];
        int L = wlen[j];
        // 1) completar parámetros que esta palabra necesita
        expanded.clear();
        std::vector<State> todo(cur);
        while (!todo.empty()) {
            State s = todo.back(); todo.pop_back();
            int sh, need;
            if (shift_of(s, c, j, sh, need)) { expanded.push_back(s); continue; }
            int lo = (need == 0) ? 1 : 0;  // k = 0 sería una sustitución simple (ya cubierta)
            for (int v = lo; v < NL; v++) {
                State t = s;
                if (need == 0) t.k = (unsigned char)v;
                else if (need == 5) t.k2 = (unsigned char)v;
                else t.off[need - 1] = (unsigned char)v;
                todo.push_back(t);
            }
        }
        // 2) extender cada rama con palabras del diccionario (o "desconocida")
        std::priority_queue<State, std::vector<State>, Cmp> heap;
        std::unordered_set<uint64_t> seen;
        auto push = [&](const State &t) {
            if ((int)heap.size() >= beam && t.score <= heap.top().score) return;
            uint64_t h = t.hash();
            if (!seen.insert(h).second) return;
            heap.push(t);
            if ((int)heap.size() > beam) heap.pop();  // (el hash del expulsado queda en seen: aceptable)
        };
        for (const State &s : expanded) {
            int sh, need;
            shift_of(s, c, j, sh, need);
            int taken = 0;
            if (L >= 1 && L < MAXL) {
                const unsigned char *base = dlet + doff[L];
                for (int w = 0; w < dcount[L] && taken < per_parent; w++) {
                    State t = s;
                    if (!apply(t, c, g, base + (size_t)w * L, L, sh)) continue;
                    t.score = s.score + dlogp[lpoff[L] + w];
                    push(t); taken++;
                }
            }
            State t = s; t.score = s.score - skip_pen;
            push(t);
        }
        cur.clear();
        while (!heap.empty()) { cur.push_back(heap.top()); heap.pop(); }
        if (cur.empty()) break;
    }
    const State *best = &cur[0];
    for (const State &s : cur) if (s.score > best->score) best = &s;
    memcpy(key_out, best->key, MAXG);
    params_out[0] = best->k; params_out[1] = best->k2;
    for (int r = 0; r < 4; r++) params_out[2 + r] = best->off[r];
    return best->score;
}
