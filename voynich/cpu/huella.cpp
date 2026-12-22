// E91 · Encaje por estructura de una frase (con sus variantes de abreviatura) en todas las posiciones del texto.
// Ventana [s, s+L) válida si no contiene separador (nextsep[s] >= s+L). Para cada posición i de la ventana:
//   homo: si el signo seq[s+i] apareció antes DENTRO de la ventana (en p = prev[s+i] >= s), la frase debe tener el mismo
//         símbolo en p-s y en i: si sí, fuerza++; si no, fallo (vh). Se compara siempre con la aparición ANTERIOR.
//   mono: además, si el símbolo de la frase apareció antes en la frase (pl[i] >= 0), el signo debe ser el mismo (fallo vl si no).
// Para cada K <= Kmax: mejor fuerza con vh <= K (homo) y con vh + vl <= K (mono), su posición y su variante.
#include <cstdint>
extern "C" void huella(int n, const int *seq, const int *prev, const int *nextsep, int nv, const int *cat, const int *lens,
                       const int *offs, const int *pl, int K, int *bH, int *pH, int *vH, int *bM, int *pM, int *vM) {
    for (int v = 0; v < nv; v++) {
        const int L = lens[v];
        const int *f = cat + offs[v], *q = pl + offs[v];
        for (int s = 0; s + L <= n; s++) {
            if (nextsep[s] < s + L) continue;
            int F = 0, vh = 0, vl = 0;
            bool ok = true;
            for (int i = 0; i < L; i++) {
                const int k = s + i, p = prev[k];
                if (p >= s) {
                    if (f[p - s] == f[i]) F++;
                    else if (++vh > K) { ok = false; break; }
                }
                if (q[i] >= 0 && seq[s + q[i]] != seq[k]) vl++;
            }
            if (!ok) continue;
            for (int k = vh; k <= K; k++)
                if (F > bH[k]) { bH[k] = F; pH[k] = s; vH[k] = v; }
            for (int k = vh + vl; k <= K; k++)
                if (F > bM[k]) { bM[k] = F; pM[k] = s; vM[k] = v; }
        }
    }
}
