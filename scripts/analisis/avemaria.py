"""E77 · ¿"Ave María" de Tritemio (Polygraphia, 1518)? Cada palabra = una letra y cada POSICIÓN usa su propia tabla (<= 24 palabras).
Huella: dos palabras en la misma columna (posición mod P) de unidades distintas coinciden mucho más que dos palabras cualesquiera.
K = coincidencia en la misma columna / coincidencia global. La cuenta empieza en cada línea, párrafo o página; P = 2..400 o sin repetir.
Referencia: palabras barajadas dentro de su unidad (quita el efecto de la posición). Control +: latín cifrado así con los largos del
Voynich, con tablas de palabras propias y con palabras COMPARTIDAS entre tablas. -> results/avemaria.md"""
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT))
from voynich import langmodel, ocultos as oc  # noqa: E402

PS = [*range(2, 61), 72, 80, 96, 100, 120, 132, 144, 192, 200, 240, 288, 384, 400, 10**6]


def prepara(U):
    ix: dict = {}
    w = np.array([ix.setdefault(x, len(ix)) for u in U for x in u]); u = np.repeat(np.arange(len(U)), [len(x) for x in U])
    return w, u, np.concatenate([np.arange(len(x)) for x in U]), len(ix)


def coincide(w, u, c, V):
    """Coincidencia de pares de la misma columna c y de unidades DISTINTAS."""
    def pares(k): n = np.unique(k, return_counts=True)[1].astype(float); return (n * (n - 1)).sum()
    c = c.astype(np.int64); M = int(u.max()) + 1
    return (pares(c * V + w) - pares((c * M + u) * V + w)) / max(pares(c) - pares(c * M + u), 1)


def perfil(U, azar=20, seed=0):
    U = [[x for x in u if "?" not in x] for u in U]; U = [u for u in U if u]
    w, u, j, V = prepara(U); rng = np.random.default_rng(seed)
    g = coincide(w, u, np.zeros_like(j), V); real = np.array([coincide(w, u, j % P, V) / g for P in PS])
    S = []
    for _ in range(azar):                                    # baraja dentro de cada unidad
        o = np.lexsort((rng.random(len(w)), u)); S.append([coincide(w[o], u, j % P, V) / g for P in PS])
    S = np.array(S); i = int(np.argmax(real / S.mean(0)))
    col = [len(np.unique(w[j == x])) for x in range(3) if (j == x).sum() > 100]
    return PS[i], real[i], S[:, i].mean(), (real[i] - S[:, i].mean()) / max(S[:, i].std(), 1e-9), col


def cifra(U, P, compartidas, rng):
    t = "".join((ROOT / "data/lang/la/corpus.txt").read_text()[-900_000:].split()); it = iter(langmodel.to_ids(t)); n = 400
    tab = [rng.permutation(n)[:24] if compartidas else np.arange(24) + 24 * k for k in range(P)]
    return [[str(tab[k % P][next(it)]) for k in range(len(u))] for u in U]


o = ["# E77 · ¿\"Ave María\" de Tritemio? (una tabla de palabras por posición)", "",
     "| texto | cuenta desde | mejor P | coincidencia en columna / global | barajado | z | palabras distintas en las posiciones 1, 2, 3 |",
     "|---|---|---|---|---|---|---|"]
for sec in ("B", "A"):
    T = oc.texto(sec)
    for un in oc.UNIDADES:
        U = [u for u in oc.unidades(T, un) if u]; rng = np.random.default_rng(3)
        casos = [(f"**Voynich {sec}**", U)]
        if un != "linea" or sec == "B":
            casos += [("control +, tablas propias (P=12)", cifra(U, 12, False, rng)), ("control +, tablas con palabras compartidas (P=12)", cifra(U, 12, True, rng)),
                      ("control +, tablas compartidas (P=384)", cifra(U, 384, True, rng))]
        for nom, X in casos:
            P, r, s, z, col = perfil(X)
            o.append(f"| {nom} | {un} {sec} | {'sin repetir' if P == 10**6 else P} | {r:.2f} | {s:.2f} | {z:.0f} | {', '.join(map(str, col))} |")
            print(o[-1], flush=True)
(ROOT / "results/avemaria.md").write_text("\n".join(o) + "\n")
