"""E127d · CONTROL NEGATIVO de E127c: ¿la prueba meses/signos sale "llamativa" solo porque los rótulos VECINOS se parecen (E127: vecinos 0,646 frente a
0,710 al azar) y las listas de nombres también tienen vecinos parecidos (septembER-octobER-…, aquARIO-capricornIO-sagitARIO)?
Juegos falsos de 12 rótulos astronómicos de OTRAS páginas (f67-f73, f85-f86; 1-2 palabras, >= 4 letras), en dos versiones:
  (a) orden al azar;  (b) ordenados para que los vecinos se parezcan como los de las caras (distancia media de vecinos 0,62-0,67).
Para cada juego, la misma prueba de E126b (40 órdenes al azar) con las 4 listas que salieron en E127c (meses enm, gmh, fr; signos osp), esquema glyph.
Fracción de pruebas con p <= 0,05: si en (b) es alta, lo de las caras no cuenta.
Uso: nice -n 10 .venv/bin/python scripts/analisis/rotulos_caras_control.py -> results/rotulos_caras_control.md
"""
import itertools
import re
import sys
import time
import zlib
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/analisis"))
import rotulos as R  # noqa: E402
from caras_f67r2 import ed, glif, limpio  # noqa: E402
from voynich.gpu.safety import CpuGuard  # noqa: E402
from voynich.langmodel import normalize_words  # noqa: E402
from voynich.search import pages  # noqa: E402

import os
TODAS = os.environ.get("TODAS") == "1"     # E127e: las 20 listas (comparación justa: las 4 de arriba se eligieron porque las caras salían bien)
LISTAS = [("meses", "enm"), ("meses", "gmh"), ("meses", "fr"), ("signos", "osp")]
if TODAS:
    LISTAS = [("meses", l) for l in R.MESES] + [("signos", l) for l in R.SIGNOS]
NJ = 12   # juegos por versión
CARAS_GLYPH = 6   # results/rotulos_caras.md, filas glyph con p <= 0,05 (fr meses, gmh meses, enm meses, it signos, ca signos, osp signos)


def pool_ref():
    P = {f: p for f, p in pages().items() if not f.startswith("C_")}
    caras = [l for t, l in P["f67r2"].items if t == "L"][19:31]
    ref = set()
    for f, p in P.items():
        m = re.match(r"f(\d+)", f)
        n = int(m.group(1)) if m else 0
        if (67 <= n <= 73 or 85 <= n <= 86) and f != "f67r2":
            for t, l in p.items:
                if t == "L" and l not in caras and 1 <= len(l.split(".")) <= 2 and len(limpio(l)) >= 4 and "?" not in l:
                    ref.add(l)
    return sorted(ref)


def vecinos(lbls):
    G = [glif(limpio(x)) for x in lbls]
    return float(np.mean([ed(G[i], G[(i + 1) % 12]) for i in range(12)]))


def juego(ref, rng, ordenado):
    while True:
        S = [ref[k] for k in rng.choice(len(ref), 12, replace=False)]
        if not ordenado:
            return S, vecinos(S)
        G = [glif(limpio(x)) for x in S]
        D = np.array([[ed(a, b) for b in G] for a in G])
        # cadena voraz desde un punto al azar y luego cambios al azar hasta caer en 0,62-0,67
        o = [int(rng.integers(12))]
        while len(o) < 12:
            o.append(min((j for j in range(12) if j not in o), key=lambda j: D[o[-1], j]))
        for _ in range(300):
            v = np.mean([D[o[i], o[(i + 1) % 12]] for i in range(12)])
            if 0.62 <= v <= 0.67:
                return [S[i] for i in o], float(v)
            i, j = rng.choice(12, 2, replace=False)
            q = o.copy(); q[i], q[j] = q[j], q[i]
            vq = np.mean([D[q[k], q[(k + 1) % 12]] for k in range(12)])
            if (v < 0.62 and vq > v) or (v > 0.67 and vq < v):
                o = q


def uno(arg):
    ver, s, lbls, tipo, lid = arg
    guard = CpuGuard(yaml.safe_load((ROOT / "config/search.yaml").read_text()).get("cpu_safety"), aux=True)
    G = [R.glifos(x, "glyph") for x in lbls]
    W = normalize_words((R.MESES if tipo == "meses" else R.SIGNOS)[lid])
    rng = np.random.default_rng(zlib.crc32(f"{ver}{s}{tipo}{lid}".encode()))
    t = time.time()
    sc, z, p = R.evalua(G, W, rng)
    guard.after_launch(time.time() - t, lambda: False)
    return ver, s, tipo, lid, p


def main():
    ref = pool_ref()
    rng = np.random.default_rng(7)
    args, info = [], []
    for ver in (("vecinos parecidos",) if TODAS else ("azar", "vecinos parecidos")):
        for s in range(NJ):
            lbls, v = juego(ref, rng, ver != "azar")
            info.append((ver, s, v, lbls))
            for tipo, lid in LISTAS:
                args.append((ver, s, lbls, tipo, lid))
    with Pool(4) as pl:
        res = pl.map(uno, args)
    o = ["# E127d · Control negativo de E127c: juegos falsos de 12 rótulos astronómicos", "",
         (f"{len(ref)} rótulos de referencia; {NJ} juegos × las {len(LISTAS)} listas de E126b, esquema glyph, 40 órdenes al azar." if TODAS else
          f"{len(ref)} rótulos de referencia; {NJ} juegos por versión × 4 listas (meses enm, gmh, fr; signos osp), esquema glyph, 40 órdenes al azar."), "",
         ("Las caras de f67r2 (E127c, glyph, 40 órdenes): 6 de 20 listas con p ≤ 0,05." if TODAS else "Las caras de f67r2 (E127c, mismas 4 listas, glyph, 40 órdenes): 4 de 4 con p ≤ 0,05."), "",
         f"| versión | distancia media de vecinos | pruebas con p ≤ 0,05 | juegos con ≥ 3 de {len(LISTAS)} listas p ≤ 0,05 |", "|---|---|---|---|"]
    for ver in (("vecinos parecidos",) if TODAS else ("azar", "vecinos parecidos")):
        ps = [(s, p) for v, s, t, l, p in res if v == ver]
        porj = {}
        for s, p in ps:
            porj.setdefault(s, []).append(p <= 0.05)
        vv = np.mean([v for vr, s, v, _ in info if vr == ver])
        o.append(f"| {ver} | {vv:.3f} | {sum(p <= 0.05 for _, p in ps)}/{len(ps)} | {sum(sum(x) >= 3 for x in porj.values())}/{len(porj)} |")
        if TODAS:
            o += ["", f"Listas con p ≤ 0,05 por juego (de {len(LISTAS)}): " + ", ".join(str(sum(x)) for x in porj.values()) +
                  f". Las caras de f67r2 (glyph, 40 órdenes): {CARAS_GLYPH}/{len(LISTAS)}; juegos falsos con tantas o más: "
                  f"{sum(sum(x) >= CARAS_GLYPH for x in porj.values())}/{len(porj)}.", ""]
    o += ["", "Detalle (p por lista: " + ", ".join(f"{t} {l}" for t, l in LISTAS) + "):", ""]
    for ver, s, v, lbls in info:
        ps = [p for vr, ss, t, l, p in res if vr == ver and ss == s]
        o.append(f"- {ver} #{s} (vecinos {v:.2f}): {' '.join(f'{p:.3f}' for p in ps)} — {', '.join(lbls)}")
    (ROOT / f"results/rotulos_caras_control{'_todas' if TODAS else ''}.md").write_text("\n".join(o) + "\n")
    print("\n".join(o))


if __name__ == "__main__":
    main()
