"""E128i: ¿apóstoles + santas del canon (p 0,013) sale igual con rótulos FALSOS de otras páginas astronómicas? 16 juegos de 12+8 rótulos al azar."""
import sys, os, time, zlib, json, numpy as np, yaml
sys.path.insert(0, "scripts/analisis"); sys.path.insert(0, ".")
os.environ["LISTAS"] = "amplia"
import rueda as RU, rotulos as R
from rotulos_caras_control import pool_ref
from voynich.gpu.safety import CpuGuard
from voynich.langmodel import normalize_words
from multiprocessing import Pool
A, B, E = "apostoles_canon", "santas_canon", "glyph"
NJ, N = int(os.environ.get("NJ", "16")), int(os.environ.get("N", "100"))
ref = pool_ref()
def juego(j):
    rng = np.random.default_rng(1000 + j); S = [ref[k] for k in rng.choice(len(ref), 20, replace=False)]
    return S[:12], S[12:]
def t(arg):
    j, s = arg
    g = CpuGuard(yaml.safe_load(open("config/search.yaml")).get("cpu_safety"), aux=True)
    ca, ce = juego(j); GA = [R.glifos(x, E) for x in ca]; GB = [R.glifos(x, E) for x in ce]
    WA, WB = normalize_words(RU.DOCE[A]), normalize_words(RU.OCHO[B])
    if s >= 0:
        rng = np.random.default_rng(zlib.crc32(f"f{j}_{s}".encode())); WA = list(rng.permutation(WA)); WB = list(rng.permutation(WB))
    t0 = time.time(); r = RU.par(GA, GB, WA, WB); g.after_launch(time.time() - t0, lambda: False)
    return j, s, r[0]
if __name__ == "__main__":
    print(len(ref), "rótulos de referencia", flush=True)
    with Pool(3) as p:
        res = p.map(t, [(j, s) for j in range(NJ) for s in range(-1, N)], chunksize=8)
    ps = []
    for j in range(NJ):
        real = [r[2] for r in res if r[0] == j and r[1] == -1][0]; v = np.array([r[2] for r in res if r[0] == j and r[1] >= 0])
        p = (1 + (v <= real).sum()) / (N + 1); ps.append(p)
        print(f"juego {j:2d}: real {real:.1f} nulo {v.mean():.1f}±{v.std():.1f} p = {p:.3f}", flush=True)
    ps = np.array(ps); print(f"juegos falsos con p <= 0,0133: {(ps <= 0.0133).sum()}/{NJ}; p <= 0,05: {(ps <= 0.05).sum()}/{NJ}")
    json.dump([float(x) for x in ps], open(sys.argv[1], "w"))
