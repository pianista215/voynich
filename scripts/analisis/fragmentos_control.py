"""E91 · Revisión ANTES de lanzar (decisión 15): (1) recuento independiente del encaje (C frente a Python puro) y equivalencia con E88 a K=0;
(2) control positivo con el largo real: piezas de la biblioteca abreviadas al 30 % (tasa de CoMMA en latín), cifradas con homófonos sobre los
signos REALES de la agrupación e insertadas en el texto del Voynich; tres casos: limpio, una errata, una abreviatura no prevista (letra perdida).
-> results/fragmentos_control.md"""
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts"))
from voynich import fragmentos as F  # noqa: E402
import fragmentos as S  # noqa: E402  (scripts/fragmentos.py)

TH = int(sys.argv[1]) if len(sys.argv) > 1 else 2
o = ["# E91 · Revisión antes de lanzar", ""]
P = F.piezas()
rng = np.random.default_rng(7)

# ---- (1) recuento independiente
seq, prev, ns, lugar, voc = F.secuencia("glyph", "fwd", False)
sub = seq[:4000].copy(); sub[-1] = -1
pv, nx = F.indices(sub)
mal = 0
for j in rng.choice(len(P), 25, replace=False):
    _, l, ws = P[j]
    vs = F.variantes(ws, l)[:6]
    for rev in (False, True):
        a = F.puntua(sub, pv, nx, vs, rev); b = F.puntua_py(sub, vs, rev)
        for m in ("homo", "mono"):
            if a[m][0].tolist() != b[m]:
                mal += 1; print("DISTINTO", ws, rev, m, a[m][0].tolist(), b[m])
o.append(f"**Recuento independiente** (C frente a Python puro, 25 piezas × 6 variantes × 2 sentidos × 2 modos sobre 4.000 signos): {mal} diferencias.")


def encaja88(g, f, modo):  # copia literal de E88 (scripts/analisis/arranques.py)
    if len(g) < len(f): return -1
    a, b, n = {}, {}, 0
    for x, y in zip(g, f):
        if x in a:
            if a[x] != y: return -1
            n += 1
        elif modo == "mono" and y in b: return -1
        a[x] = y; b[y] = x
    return n


mal88 = 0
for j in rng.choice(len(P), 15, replace=False):
    _, l, ws = P[j]
    for v in F.variantes(ws, l)[:3]:
        r = F.puntua(sub, pv, nx, [v])
        for m in ("homo", "mono"):
            best = max([encaja88(sub[s:s + len(v)].tolist(), v, m) for s in range(len(sub) - len(v) + 1) if min(sub[s:s + len(v)]) >= 0] + [-1])
            mal88 += best != r[m][0][0]
o.append(f"**Equivalencia con E88 a K=0** (45 variantes × 2 modos): {mal88} diferencias.")
print(o[-2:], flush=True)

# ---- (2) control positivo
def cifra(ws, lang, seqv, caso, rng):
    """Abrevia ~30 % de las palabras, cifra con homófonos sobre signos reales y devuelve la lista de signos."""
    ws = list(ws)
    if caso == "abrev_nueva":
        c = [i for i, w in enumerate(ws) if len(w) >= 5]
        if c:
            i = int(rng.choice(c)); w = ws[i]; k = int(rng.integers(1, len(w) - 1)); ws[i] = w[:k] + w[k + 1:]
    raya = rng.random() < 0.5
    txt = "".join(F.abrevia(w, lang) if rng.random() < 0.3 else w for w in ws)
    if not raya:
        txt = txt.replace("~", "")
    sims = sorted(set(txt)); inv = rng.permutation(seqv)
    # cada símbolo, un signo distinto; los sobrantes, segundo homófono de los símbolos más frecuentes
    tabla = {c: [int(inv[i])] for i, c in enumerate(sims)}
    extra = list(inv[len(sims):]); frec = sorted(sims, key=lambda c: -txt.count(c))
    for c in frec:
        if extra: tabla[c].append(int(extra.pop()))
    out = [int(rng.choice(tabla[c])) for c in txt]
    if caso == "errata":
        i = int(rng.integers(len(out))); out[i] = int(rng.choice([x for x in seqv if x != out[i]]))
    return out, txt


for esq in ("glyph", "verbose"):
    seq, prev, ns, lugar, voc = F.secuencia(esq, "fwd", False)
    seqv = np.array(sorted(voc.values()))
    elegidas = []
    for sd in range(3):
        r2 = np.random.default_rng(100 + sd)
        la = [p for p in P if p[1] == "la" and sum(map(len, p[2])) >= 24]; vu = [p for p in P if p[1] != "la"]
        elegidas += [(sd, la[i]) for i in r2.choice(len(la), 6, replace=False)] + [(sd, vu[i]) for i in r2.choice(len(vu), 2, replace=False)]
    N = S.nulos(seq, prev, ns, [p for _, p in elegidas], False, 100, TH)
    filas = {c: [] for c in ("limpio", "errata", "abrev_nueva")}
    for sd, (pid, l, ws) in elegidas:
        for caso in filas:
            r3 = np.random.default_rng(S.semilla(sd, pid, caso, esq))
            sig, txt = cifra(ws, l, seqv, caso, r3)
            L = len(sig)
            while True:
                s0 = int(r3.integers(0, len(seq) - L))
                if ns[s0] >= s0 + L: break
            q = seq.copy(); q[s0:s0 + L] = sig
            qp, qn = F.indices(q)
            r = F.puntua(q, qp, qn, F.variantes(ws, l))
            nd = N[(l, F.cubo(ws, l))]
            res = []
            for k in range(F.KMAX + 1):
                f = int(r["homo"][0][k]); p = (1 + (nd["homo"][:, k] >= f).sum()) / (1 + len(nd["homo"]))
                res.append((f, p, abs(int(r["homo"][1][k]) - s0) <= L))
            filas[caso].append((pid, l, txt, res))
    o += ["", f"## Control positivo · {esq} ({len(seq)} signos, {len(voc)} tipos) · 3 semillas × 8 piezas (6 latín, 2 vulgares) · modo homo", "",
          "«hallada» = la mejor posición cae sobre la inserción y la pieza supera a sus 100 trozos de azar (p = 1/101).", "",
          "| caso | K=0 | K=1 | K=2 | K=3 | hallada con algún K |", "|---|---|---|---|---|---|"]
    for caso, fl in filas.items():
        h = [sum(1 for *_, res in fl if res[k][2] and res[k][1] <= 1 / 101 + 1e-9) for k in range(F.KMAX + 1)]
        alg = sum(1 for *_, res in fl if any(x[2] and x[1] <= 1 / 101 + 1e-9 for x in res))
        o.append(f"| {caso} | " + " | ".join(f"{x}/{len(fl)}" for x in h) + f" | {alg}/{len(fl)} |")
    o += ["", "Fallos (caso, pieza, texto cifrado, [fuerza, p, sobre la inserción] por K):", ""]
    for caso, fl in filas.items():
        for pid, l, txt, res in fl:
            if not any(x[2] and x[1] <= 1 / 101 + 1e-9 for x in res):
                o.append(f"- {caso} · {pid} ({l}) `{txt}` · " + "; ".join(f"K{k}: {f}, {p:.3f}, {'sí' if e else 'no'}" for k, (f, p, e) in enumerate(res)))
    print("\n".join(o[-12:]), flush=True)
(ROOT / "results/fragmentos_control.md").write_text("\n".join(o) + "\n")
