"""E91 · Control positivo 2: la oración ENTERA (o 18 palabras seguidas) abreviada al 30 %, con UNA abreviatura no prevista (letra perdida)
y una errata, insertada en el texto. Hallada si ALGUNA de sus piezas cae sobre su sitio y supera a sus 100 trozos de azar. -> se añade a
results/fragmentos_control.md"""
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts")); sys.path.insert(0, str(ROOT / "scripts/analisis"))
from voynich import fragmentos as F  # noqa: E402
import fragmentos as S  # noqa: E402

TH = int(sys.argv[1]) if len(sys.argv) > 1 else 2
B = {fid: (l, ws) for fid, l, ws in F.biblioteca()}
largas = [f for f, (l, ws) in B.items() if l == "la" and len(ws) >= 18]
P = F.piezas()
o = ["", "## Control positivo 2 · oración entera (18 palabras seguidas) con una abreviatura no prevista y una errata", "",
     "Abreviada al 30 %; una letra perdida en una palabra y un signo cambiado. Hallada = alguna pieza de esas 18 palabras cae sobre su sitio",
     "y supera a sus 100 trozos de azar (p = 1/101), con algún K.", "", "| agrupación | halladas | piezas halladas por inserción (media) |", "|---|---|---|"]
for esq in ("glyph", "verbose"):
    seq, prev, ns, lugar, voc = F.secuencia(esq, "fwd", False)
    seqv = np.array(sorted(voc.values()))
    casos = []
    for sd in range(3):
        r = np.random.default_rng(300 + sd)
        for fid in r.choice(largas, 4, replace=False):
            l, ws = B[fid]; i0 = int(r.integers(0, len(ws) - 17)); casos.append((sd, fid, l, ws[i0:i0 + 18]))
    # piezas que caen dentro: las de la biblioteca cuyo texto es un trozo de esas 18 palabras
    dentro = []
    for sd, fid, l, ws in casos:
        txt = " " + " ".join(ws) + " "
        dentro.append([p for p in P if p[1] == l and p[0].split("@")[0] == fid and (" " + " ".join(p[2]) + " ") in txt])
    N = S.nulos(seq, prev, ns, [p for d in dentro for p in d], False, 100, TH)
    hall, npz = 0, []
    for (sd, fid, l, ws), d in zip(casos, dentro):
        r = np.random.default_rng(S.semilla("c2", sd, fid, esq))
        ws2 = list(ws); c = [i for i, w in enumerate(ws2) if len(w) >= 5]; i = int(r.choice(c)); w = ws2[i]; k = int(r.integers(1, len(w) - 1)); ws2[i] = w[:k] + w[k + 1:]
        raya = r.random() < 0.5
        partes = [F.abrevia(w, l) if r.random() < 0.3 else w for w in ws2]
        if not raya: partes = [x.replace("~", "") for x in partes]
        txt = "".join(partes); sims = sorted(set(txt)); inv = r.permutation(seqv)
        tabla = {ch: [int(inv[j])] for j, ch in enumerate(sims)}; extra = list(inv[len(sims):])
        for ch in sorted(sims, key=lambda x: -txt.count(x)):
            if extra: tabla[ch].append(int(extra.pop()))
        sig = [int(r.choice(tabla[ch])) for ch in txt]; j = int(r.integers(len(sig))); sig[j] = int(r.choice([x for x in seqv if x != sig[j]]))
        L = len(sig)
        while True:
            s0 = int(r.integers(0, len(seq) - L))
            if ns[s0] >= s0 + L: break
        q = seq.copy(); q[s0:s0 + L] = sig; qp, qn = F.indices(q)
        n = 0
        for pid, _, pw in d:
            res = F.puntua(q, qp, qn, F.variantes(pw, l)); nd = N[(l, F.cubo(pw, l))]["homo"]
            if any(s0 <= res["homo"][1][kk] < s0 + L and (1 + (nd[:, kk] >= res["homo"][0][kk]).sum()) / 101 <= 1 / 101 + 1e-9 for kk in range(F.KMAX + 1) if res["homo"][0][kk] >= 0):
                n += 1
        hall += n > 0; npz.append(n)
        print(esq, fid, len(d), "piezas,", n, "halladas", flush=True)
    o.append(f"| {esq} | {hall}/{len(casos)} | {np.mean(npz):.1f} de {np.mean([len(x) for x in dentro]):.1f} |")
print("\n".join(o))
with open(ROOT / "results/fragmentos_control.md", "a") as fh:
    fh.write("\n".join(o) + "\n")
