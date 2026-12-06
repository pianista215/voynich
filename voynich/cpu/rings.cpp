// Ataque a la hipótesis de los ANILLOS (idea del usuario, 2026-12-06): disco tipo César con los glifos
// del Voynich en el anillo exterior (orden desconocido) y el alfabeto ORDENADO en el interior.
// Grupo de palabras q = (nº de palabra) div `every` (every = 1: gira en cada palabra; Alberti proponía
// cambiar cada 3-4 palabras). Varios anillos (n <= 4):
//   alt: el grupo q usa el anillo (q mod n), cada uno con su desfase off[r] (off[0] = 0)
//   odo: cuentakilómetros: el 2º anillo avanza k2 pasos por cada vuelta (M grupos) del primero
// símbolo(g, q) = (pos[g] + k*q + off[q mod n] + k2*(q div M)) mod M
//
// 1) ring_solve (M = 24): los ESPACIOS DEL MANUSCRITO son la orden de girar. Backtracking por palabras
//    con poda (beam): a cada palabra se le asigna una palabra del diccionario consistente con lo ya
//    fijado, o "desconocida" con penalización.
// 2) ring_stream_solve (M = 25: abc…z + ESPACIO): el espacio va CIFRADO dentro del texto y los huecos
//    visibles son falsos. Se descifra glifo a glifo y se gira al leer el glifo-espacio. Beam por
//    POSICIÓN en el texto (estilo Viterbi): cada rama consume una palabra del diccionario (o una
//    desconocida de 1-8 glifos, con penalización) seguida de un glifo que debe caer en la casilla
//    ESPACIO; solo compiten ramas que han llegado al mismo glifo.
// En los dos, k, desfases y k2 se ramifican la primera vez que hacen falta.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <queue>
#include <unordered_set>
#include <vector>

static const int MAXG = 64, MAXL = 16, MAXM = 32;
static const unsigned char U = 255;

struct State {
    unsigned char key[MAXG];
    unsigned char keyinv[MAXM];
    unsigned char k, k2, off[4];
    float score;
    int p, w;  // (solo flujo) glifo siguiente por leer y nº de palabras leídas
    uint64_t hash() const {
        uint64_t h = 1469598103934665603ULL;
        for (int i = 0; i < MAXG; i++) { h ^= key[i]; h *= 1099511628211ULL; }
        h ^= k; h *= 1099511628211ULL; h ^= k2; h *= 1099511628211ULL;
        for (int i = 0; i < 4; i++) { h ^= off[i]; h *= 1099511628211ULL; }
        h ^= (uint64_t)p * 2654435761ULL; h ^= (uint64_t)w << 32;
        return h;
    }
};

struct Cmp { bool operator()(const State &a, const State &b) const { return a.score > b.score; } };

struct Ctx { int nrings, odo, injective, ntok, every, M; };

// desplazamiento de la palabra j; devuelve false si falta algún parámetro (y dice cuál)
static inline bool shift_of(const State &s, const Ctx &c, int j, int &sh, int &need) {
    const int q = j / c.every, M = c.M;
    sh = 0; need = -1;
    // anillos alternos: el desfase del anillo r se mide en su PRIMERA palabra (q = r), así
    // sh = off[r] + k*(q - r): la primera palabra de cada anillo solo necesita su desfase y k solo
    // hace falta en la segunda vuelta (nunca se ramifican k y desfase a la vez: 25 ramas, no 625)
    int r = (!c.odo && c.nrings > 1) ? q % c.nrings : 0;
    int steps = q - r;
    if (steps % M) { if (s.k == U) { need = 0; return false; } sh += s.k * steps; }
    if (r) { if (s.off[r] == U) { need = 1 + r; return false; } sh += s.off[r]; }
    if (c.odo && q >= M) { if (s.k2 == U) { need = 5; return false; } sh += s.k2 * (q / M); }
    sh %= M;
    return true;
}

// asigna el símbolo `want` al glifo gi con desplazamiento sh (o comprueba que ya lo es)
static inline bool put(State &t, const Ctx &c, int gi, int want, int sh) {
    if (gi >= c.ntok || gi >= MAXG) return false;
    if (t.key[gi] != U) return (t.key[gi] + sh) % c.M == want;
    int p = ((want - sh) % c.M + c.M) % c.M;
    if (c.injective && t.keyinv[p] != U) return false;
    t.key[gi] = (unsigned char)p;
    if (c.injective) t.keyinv[p] = (unsigned char)gi;
    return true;
}

static inline bool apply(State &t, const Ctx &c, const unsigned char *g, const unsigned char *d, int L, int sh) {
    for (int i = 0; i < L; i++) if (!put(t, c, g[i], d[i], sh)) return false;
    return true;
}

static void init_state(State &s0, const Ctx &c, int fixed_k) {
    memset(&s0, 0, sizeof s0);
    memset(s0.key, U, sizeof s0.key); memset(s0.keyinv, U, sizeof s0.keyinv);
    s0.k = fixed_k > 0 ? (unsigned char)fixed_k : U; s0.k2 = c.odo ? U : 0;
    memset(s0.off, U, sizeof s0.off); s0.off[0] = 0;
    if (c.odo || c.nrings == 1) for (int r = 1; r < 4; r++) s0.off[r] = 0;
}

// ramifica los parámetros que necesita la palabra j
static void complete_params(const std::vector<State> &in, const Ctx &c, int j_of_state_is_w,
                            int jfixed, std::vector<State> &out) {
    out.clear();
    std::vector<State> todo(in);
    while (!todo.empty()) {
        State s = todo.back(); todo.pop_back();
        int j = j_of_state_is_w ? s.w : jfixed;
        int sh, need;
        if (shift_of(s, c, j, sh, need)) { out.push_back(s); continue; }
        int lo = (need == 0) ? 1 : 0;  // k = 0 sería una sustitución simple (ya cubierta)
        for (int v = lo; v < c.M; v++) {
            State t = s;
            if (need == 0) t.k = (unsigned char)v;
            else if (need == 5) t.k2 = (unsigned char)v;
            else t.off[need - 1] = (unsigned char)v;
            todo.push_back(t);
        }
    }
}

struct Beam {
    int B;
    std::priority_queue<State, std::vector<State>, Cmp> heap;
    std::unordered_set<uint64_t> seen;
    explicit Beam(int b) : B(b) {}
    void push(const State &t) {
        if ((int)heap.size() >= B && t.score <= heap.top().score) return;
        if (!seen.insert(t.hash()).second) return;
        heap.push(t);
        if ((int)heap.size() > B) heap.pop();
    }
    void drain(std::vector<State> &out) {
        out.clear();
        while (!heap.empty()) { out.push_back(heap.top()); heap.pop(); }
        seen.clear();
    }
};

static void write_out(const State &b, unsigned char *key_out, int *params_out) {
    memcpy(key_out, b.key, MAXG);
    params_out[0] = b.k; params_out[1] = b.k2;
    for (int r = 0; r < 4; r++) params_out[2 + r] = b.off[r];
}

extern "C" float ring_solve(
    int nwords, const int *order, const int *woff, const int *wlen, const unsigned char *glyphs, int ntok,
    int nrings, int odo, int injective, int fixed_k, int every,
    const int *dcount, const int *doff, const int *lpoff, const unsigned char *dlet, const float *dlogp,
    int beam, int per_parent, float skip_pen,
    unsigned char *key_out, int *params_out)
{
    Ctx c{nrings, odo, injective, ntok, every < 1 ? 1 : every, 24};
    std::vector<State> cur(1), expanded;
    init_state(cur[0], c, fixed_k);
    for (int idx = 0; idx < nwords; idx++) {
        const int j = order[idx];  // orden de recorrido libre; j = posición real (para el giro)
        const unsigned char *g = glyphs + woff[j];
        const int L = wlen[j];
        complete_params(cur, c, 0, j, expanded);
        Beam bm(beam);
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
                    bm.push(t); taken++;
                }
            }
            State t = s; t.score = s.score - skip_pen;
            bm.push(t);
        }
        bm.drain(cur);
        if (cur.empty()) break;
    }
    const State *best = &cur[0];
    for (const State &s : cur) if (s.score > best->score) best = &s;
    write_out(*best, key_out, params_out);
    return best->score;
}

extern "C" float ring_stream_solve(
    int n, const unsigned char *ct, int ntok,
    int nrings, int odo, int injective, int fixed_k, int every,
    const int *dcount, const int *doff, const int *lpoff, const unsigned char *dlet, const float *dlogp,
    int beam, int per_parent, float skip_pen_glyph, int max_skip, const unsigned char *init_key,
    unsigned char *key_out, int *params_out)
{
    Ctx c{nrings, odo, injective, ntok, every < 1 ? 1 : every, 25};
    const int SPACE = 24;
    std::vector<Beam *> bucket(n + 1, nullptr);  // montículo acotado por posición (memoria O(B·ventana))
    auto add = [&](const State &t) {
        if (!bucket[t.p]) bucket[t.p] = new Beam(beam);
        bucket[t.p]->push(t);
    };
    State s0; init_state(s0, c, fixed_k); s0.score = 0.f; s0.p = 0; s0.w = 0;
    if (init_key)  // FASE 2: anillo exterior ya hallado por ring_invariant_sa
        for (int g = 0; g < MAXG; g++) if (init_key[g] < 25) {
            s0.key[g] = init_key[g];
            if (injective) s0.keyinv[init_key[g]] = (unsigned char)g;
        }
    add(s0);
    std::vector<State> cur, expanded;
    State best; bool have = false; int best_p = -1;
    for (int p = 0; p <= n; p++) {
        if (!bucket[p]) continue;
        bucket[p]->drain(cur);
        delete bucket[p]; bucket[p] = nullptr;
        // la rama que más lejos llega (a igualdad, la de mejor puntuación por glifo) es la solución
        for (const State &s : cur)
            if (!have || p > best_p || (p == best_p && s.score > best.score)) { best = s; have = true; best_p = p; }
        if (p == n) break;
        complete_params(cur, c, 1, 0, expanded);
        for (const State &s : expanded) {
            int sh, need;
            shift_of(s, c, s.w, sh, need);
            // a) palabra del diccionario de longitud L + glifo-espacio
            int taken = 0;
            for (int L = 1; L < MAXL && p + L < n; L++) {
                const unsigned char *base = dlet + doff[L];
                int tk = 0;
                for (int w = 0; w < dcount[L] && tk < per_parent; w++) {
                    State t = s;
                    if (!apply(t, c, ct + p, base + (size_t)w * L, L, sh)) continue;
                    if (!put(t, c, ct[p + L], SPACE, sh)) continue;
                    t.score = s.score + dlogp[lpoff[L] + w];
                    t.p = p + L + 1; t.w = s.w + 1;
                    add(t); tk++; taken++;
                }
            }
            // b) palabra desconocida de 1..max_skip glifos (no pueden ser espacio) + glifo-espacio
            for (int L = 1; L <= max_skip && p + L < n; L++) {
                State t = s;
                bool ok = true;
                for (int i = 0; i < L && ok; i++) {
                    int gi = ct[p + i];
                    if (gi >= c.ntok) { ok = false; break; }
                    if (t.key[gi] != U && (t.key[gi] + sh) % c.M == SPACE) ok = false;
                }
                if (!ok) break;  // un espacio ya conocido corta la palabra: más largas tampoco valen
                if (!put(t, c, ct[p + L], SPACE, sh)) continue;
                t.score = s.score - skip_pen_glyph * L;
                t.p = p + L + 1; t.w = s.w + 1;
                add(t);
            }
        }
    }
    for (Beam *b : bucket) delete b;
    write_out(best, key_out, params_out);
    // penaliza el texto que la mejor rama no llegó a descifrar (si no, una rama parada en p=0 gana)
    return have ? best.score - 2.f * skip_pen_glyph * (n - best_p) : -1e30f;
}

// 3) ring_invariant_sa: FASE 1 del ataque al espacio cifrado. Dentro de una palabra todos los glifos
//    llevan el mismo giro, así que cada ventana de 4 glifos se puntúa con su MEJOR giro:
//      score(pos) = Σ_i max_s Q25[(pos[c_i]+s), …, (pos[c_{i+3}]+s)]   (Q25: cuadrigramas CON espacio)
//    Es invariante al paso k, al nº de anillos, a "cada m palabras" y al cuentakilómetros: el recocido
//    halla el orden del anillo exterior sin saber nada de lo demás (hasta un giro global). Puntuación
//    incremental: al cambiar un glifo solo se recalculan las ventanas que lo contienen.
static inline float win(const float *D, const unsigned char *pos, const unsigned char *ct, int i, int M) {
    // D[d1][d2][d3] = log10 Σ_s P4(s, s+d1, s+d1+d2, s+d1+d2+d3): probabilidad del PATRÓN DE
    // DIFERENCIAS de la ventana, que no cambia al girar el anillo (una consulta por ventana)
    int a = pos[ct[i]], b = pos[ct[i + 1]], c = pos[ct[i + 2]], d = pos[ct[i + 3]];
    if ((a | b | c | d) & 0x80) return 0.f;  // glifo fuera del anillo
    int d1 = b - a; if (d1 < 0) d1 += M;
    int d2 = c - b; if (d2 < 0) d2 += M;
    int d3 = d - c; if (d3 < 0) d3 += M;
    return D[(d1 * M + d2) * M + d3];
}

extern "C" float ring_invariant_sa(int n, const unsigned char *ct, int ntok, const float *Q, int M,  // Q = tabla D
                                   int injective, int iters, int restarts, unsigned int seed, float T0,
                                   const unsigned char *init_pos, int ninit, unsigned char *pos_out)
{
    const int G = ntok < MAXG ? ntok : MAXG;
    std::vector<std::vector<int>> wins(G);  // ventanas que contienen cada glifo
    for (int i = 0; i + 3 < n; i++)
        for (int t = 0; t < 4; t++) {
            int g = ct[i + t];
            if (g < G && (wins[g].empty() || wins[g].back() != i)) wins[g].push_back(i);
        }
    unsigned int st = seed * 2654435761u + 12345u;
    auto rnd = [&]() { st ^= st << 13; st ^= st >> 17; st ^= st << 5; return st; };
    std::vector<unsigned char> pos(256, 0x80), best_pos(256, 0x80), cur(256);
    std::vector<int> mark(n, -1);
    float best_total = -1e30f;
    int stamp = 0;
    for (int rs = 0; rs < restarts; rs++) {
        // posiciones iniciales: permutación aleatoria de 0..M-1 para los M glifos más frecuentes
        std::vector<int> perm(M);
        for (int i = 0; i < M; i++) perm[i] = i;
        for (int i = M - 1; i > 0; i--) std::swap(perm[i], perm[rnd() % (i + 1)]);
        for (int g = 0; g < 256; g++) pos[g] = 0x80;
        if (rs < ninit) {  // arranque desde el árbol con poda (ring_invariant_beam)
            for (int g = 0; g < G; g++) pos[g] = init_pos[rs * MAXG + g];
        } else {
            for (int g = 0; g < G; g++) pos[g] = (g < M) ? perm[g] : (injective ? 0x80 : rnd() % M);
        }
        float total = 0.f;
        for (int i = 0; i + 3 < n; i++) total += win(Q, pos.data(), ct, i, M);
        const float T0r = (rs < ninit) ? T0 * 0.1f : T0;  // desde el árbol: solo refinar
        for (int it = 0; it < iters; it++) {
            float T = T0r * (1.f - (float)it / iters) + 0.01f;
            int a = rnd() % G, b;
            unsigned char pa = pos[a], pb;
            if (injective) {  // intercambio de dos glifos (o glifo con casilla libre)
                int target = rnd() % M;
                b = -1;
                for (int g = 0; g < G; g++) if (pos[g] == target) { b = g; break; }
                if (b == a) continue;
                pb = (b >= 0) ? pos[b] : 0;
                // ventanas afectadas
                stamp++;
                float before = 0.f, after = 0.f;
                std::vector<int> aff;
                for (int i : wins[a]) if (mark[i] != stamp) { mark[i] = stamp; aff.push_back(i); }
                if (b >= 0) for (int i : wins[b]) if (mark[i] != stamp) { mark[i] = stamp; aff.push_back(i); }
                for (int i : aff) before += win(Q, pos.data(), ct, i, M);
                pos[a] = (unsigned char)target; if (b >= 0) pos[b] = pa;
                for (int i : aff) after += win(Q, pos.data(), ct, i, M);
                float d = after - before;
                if (d >= 0 || (rnd() % 100000) / 100000.f < expf(d / T)) total += d;
                else { pos[a] = pa; if (b >= 0) pos[b] = pb; }
            } else {          // homofónico: reasignar un glifo a otra casilla
                int target = rnd() % M;
                stamp++;
                float before = 0.f, after = 0.f;
                for (int i : wins[a]) before += win(Q, pos.data(), ct, i, M);
                pos[a] = (unsigned char)target;
                for (int i : wins[a]) after += win(Q, pos.data(), ct, i, M);
                float d = after - before;
                if (d >= 0 || (rnd() % 100000) / 100000.f < expf(d / T)) total += d;
                else pos[a] = pa;
            }
        }
        if (total > best_total) { best_total = total; best_pos = pos; }
    }
    for (int g = 0; g < MAXG; g++) pos_out[g] = (g < G) ? best_pos[g] : 0x80;
    return best_total / (n > 3 ? n - 3 : 1);
}


// 4) ring_invariant_beam: árbol con poda para la FASE 1. Coloca los glifos de uno en uno (orden dado:
//    el más frecuente primero) en casillas libres del anillo; puntúa solo las ventanas con sus 4
//    glifos ya colocados (tabla D de diferencias). El primero va a la casilla 0 (giro global libre).
//    Devuelve las `nout` mejores ramas completas (para refinarlas con el recocido).
extern "C" int ring_invariant_beam(int n, const unsigned char *ct, int ntok, const float *D, int M,
                                   const int *order, int nord, int beam, int nout, unsigned char *out)
{
    struct B { unsigned char pos[MAXG]; unsigned int used; float score; };
    std::vector<std::vector<int>> wins(MAXG);
    for (int i = 0; i + 3 < n; i++)
        for (int t = 0; t < 4; t++) {
            int g = ct[i + t];
            if (g < MAXG && (wins[g].empty() || wins[g].back() != i)) wins[g].push_back(i);
        }
    std::vector<B> cur(1), nxt;
    memset(cur[0].pos, 0x80, MAXG); cur[0].used = 0; cur[0].score = 0.f;
    for (int lv = 0; lv < nord; lv++) {
        int g = order[lv];
        nxt.clear();
        for (const B &b : cur) {
            for (int p = 0; p < M; p++) {
                if (b.used & (1u << p)) continue;
                if (lv == 0 && p != 0) continue;
                B t = b; t.pos[g] = (unsigned char)p; t.used |= 1u << p;
                float add = 0.f;
                for (int i : wins[g]) {
                    // la ventana cuenta cuando su último glifo pendiente es g
                    bool complete = true;
                    for (int q = 0; q < 4; q++) if (t.pos[ct[i + q]] & 0x80) { complete = false; break; }
                    if (complete) add += win(D, t.pos, ct, i, M);
                }
                t.score += add;
                nxt.push_back(t);
            }
        }
        int keep = std::min((int)nxt.size(), beam);
        std::partial_sort(nxt.begin(), nxt.begin() + keep, nxt.end(),
                          [](const B &a, const B &b) { return a.score > b.score; });
        nxt.resize(keep);
        cur.swap(nxt);
    }
    int k = std::min((int)cur.size(), nout);
    for (int i = 0; i < k; i++) memcpy(out + (size_t)i * MAXG, cur[i].pos, MAXG);
    return k;
}
