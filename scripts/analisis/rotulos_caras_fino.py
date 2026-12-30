"""E127c · Repetición FINA de la prueba meses/signos (E126b) con los 12 rótulos de las CARAS de f67r2: 400 órdenes al azar (en vez de 40) para las
filas que salieron p <= 0,05 con 40, en glyph y eva, y el alineamiento ganador (qué rótulo va con qué nombre). 4 procesos, nice, CpuGuard.
Uso: nice -n 10 .venv/bin/python scripts/analisis/rotulos_caras_fino.py -> results/rotulos_caras_fino.md
"""
import sys
import time
import zlib
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/analisis"))
sys.argv.append("--caras")
import rotulos as R  # noqa: E402
from voynich.gpu.safety import CpuGuard  # noqa: E402
from voynich.langmodel import normalize_words  # noqa: E402

FILAS = [("meses", "fr"), ("meses", "enm"), ("meses", "gmh"), ("meses", "cs_old"), ("signos", "it"), ("signos", "osp"), ("signos", "ca"),
         ("meses", "la"), ("signos", "la")]      # las dos latinas como referencia
NPERM = 400


def uno(arg):
    tipo, lid, esq = arg
    guard = CpuGuard(yaml.safe_load((ROOT / "config/search.yaml").read_text()).get("cpu_safety"), aux=True)
    lbls = list(R.rotulos().values())[0]
    G = [R.glifos(x, esq) for x in lbls]
    W = normalize_words((R.MESES if tipo == "meses" else R.SIGNOS)[lid])
    rng = np.random.default_rng(zlib.crc32(f'{tipo}{lid}{esq}'.encode()))
    sc = R.mejor_rot(G, W)
    nul = []
    for _ in range(NPERM):
        t = time.time()
        nul.append(R.mejor_rot(G, list(rng.permutation(W)))[0][0])
        guard.after_launch(time.time() - t, lambda: False)
    nul = np.array(nul)
    d, r = sc[0][1], sc[0][2]
    orden = [W[(r + d * k) % 12] for k in range(12)]
    return tipo, lid, esq, sc[0][0], sc[1][0], float((nul.mean() - sc[0][0]) / nul.std()), float(np.mean(nul <= sc[0][0])), orden, lbls, d


def main():
    args = [(t, l, e) for t, l in FILAS for e in ("glyph", "eva")]
    with Pool(4) as p:
        res = p.map(uno, args)
    o = ["# E127c · Meses/signos con los rótulos de las caras de f67r2: repetición con 400 órdenes al azar", "",
         "| lista | lengua | esquema | mejor | 2.ª | z | p (400) | rótulo 1 (qotoear, 9 en punto) = | sentido |", "|---|---|---|---|---|---|---|---|---|"]
    for tipo, lid, esq, b, s2, z, p, orden, lbls, d in res:
        o.append(f"| {tipo} | {lid} | {esq} | {b:.1f} | {s2:.1f} | {z:.1f} | {p:.4f} | {orden[0]} | {'nombres en su orden yendo en el sentido del reloj' if d == 1 else 'nombres en su orden yendo al revés del reloj'} |")
    o += ["", "Alineamientos (rótulo → nombre):", ""]
    for tipo, lid, esq, b, s2, z, p, orden, lbls, d in res:
        o.append(f"- {tipo} {lid} {esq} (p {p:.3f}): " + ", ".join(f"{a}={w}" for a, w in zip(lbls, orden)))
    (ROOT / "results/rotulos_caras_fino.md").write_text("\n".join(o) + "\n")
    print("\n".join(o))


if __name__ == "__main__":
    main()
