"""E85/E86, comprobaciones: (1) estribillos de las cantigas sin desplegar y con escritura variable; Voynich uniendo variantes; (2) huella de
repeticiones (salmos.py) contra cantigas y occitano, con control. -> results/cantos.md"""
import re
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import frases as F  # noqa: E402
import salmos as S  # noqa: E402
rng = np.random.default_rng(1); o = ["# Comprobaciones de E85 y E86", "", "| texto (11.000 palabras) | 3 palabras, 2+ | azar | 3+ en la misma página/canto | 4 palabras, 2+ | azar |", "|---|---|---|---|---|---|"]
can = F.cantigas(); t = (F.ROOT / "data/raw/corpus/gp/cantigas.txt").read_text(errors="replace")
sin = [re.findall(r"[^\W\d_]+", re.sub(r"(?m)^(\||es:|obra).*$", "", c).lower()) for c in re.split(r"obra=Cantigas de Santa Maria", t)[1:]]
var = lambda p: [[w + (str(rng.integers(1, 4)) if rng.random() < p else "") for w in c] for c in can]  # noqa: E731
T = {"Cantigas, estribillo entero": can, "Cantigas, sin desplegar": sin, "Cantigas, 20 % escrito de otra forma": var(.2), "Cantigas, 40 % escrito de otra forma": var(.4)}
T = {k: F.muestra(v, 11000) for k, v in T.items()}; B0, P = F.bloques()
for s in "AB":
    b = [(p[0], [x[0] for x in w]) for p, w in B0 if p[1] == "P" and P[p[0]].currier == s]; k = 0; q = []
    ps = list(dict.fromkeys(p for p, _ in b)); rng.shuffle(ps); u = set()
    for p in ps:
        if k < 11000: u.add(p); k += sum(len(w) for x, w in b if x == p)
    b = [x for x in b if x[0] in u]; T[f"Voynich {s}"] = b; T[f"Voynich {s}, variantes unidas"] = [(p, [S.fus(w) for w in q]) for p, q in b]
for k, b in T.items():
    r3, r4 = F.medida(b, 3), F.medida(b, 4); a = [F.baraja(b) for _ in range(20)]
    o.append(f"| {k} | {r3[0]} | {np.mean([F.medida(x,3)[0] for x in a]):.0f} | {r3[2]} | {r4[0]} | {np.mean([F.medida(x,4)[0] for x in a]):.1f} |"); print(o[-1], flush=True)
oc_ = F.trocea((F.ROOT / "data/lang/oc/corpus.txt").read_text().split(), 200); H = {"cantigas": (can, S.huella(can)), "occitano": (oc_, S.huella(oc_))}
V = {s: [[w for pa in pg for l in pa for w in l] for pg in S.oc.texto(s)] for s in "AB"}; o += ["", "| huella contra | control: tramos de 120 palabras, 20 % escrito distinto | Voynich | mejor tramo | barajado | p |", "|---|---|---|---|---|---|"]
for t, (Q, h) in H.items():
    az = max(S.alinea(S.huella(S.baraja(V["A"])), h)[0] for _ in range(6)); ini = np.cumsum([0] + [len(p) + 1 for p in Q]); ok = 0
    for _ in range(6):
        k = int(rng.choice([i for i, p in enumerate(Q) if len(p) >= 120])); q = int(rng.integers(len(Q[k]) - 119)); x = [w + (str(rng.integers(1, 4)) if rng.random() < .2 else "") for w in Q[k][q:q + 120]]
        b = S.alinea(S.huella(S.baraja(V["A"]) + [x]), h); lo = ini[k] + 1 + q; ok += b[0] > az and lo <= b[2] <= lo + 120
    for s in "AB":
        b = S.alinea(S.huella(V[s]), h); z = np.array([S.alinea(S.huella(S.baraja(V[s])), h)[0] for _ in range(12)])
        o.append(f"| {t} | {ok}/6 | {s} | {b[0]:.1f} | {z.mean():.1f} ± {z.std():.1f}, máx. {z.max():.1f} | {(1+(z>=b[0]).sum())/13:.2f} |"); print(o[-1], flush=True)
        (F.ROOT / "results/cantos.md").write_text("\n".join(o) + "\n")
