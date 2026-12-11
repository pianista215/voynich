"""E68 · ¿Son las 299 etiquetas del zodiaco los días de un calendario tipo Cisiojanus? (idea 5 de E62)
Cada figura del zodiaco = un día del mes escrito en la página. Si la etiqueta de cada figura cifra la fiesta de ese día
(la palabra del Cisiojanus en la que cae el día) o su sílaba, su primer glifo debe depender de la primera letra de esa
palabra, y su largo del largo de la palabra. No sabemos dónde empieza el mes en el círculo ni en qué sentido se lee:
se prueban TODOS los arranques (rotación), los dos sentidos y los dos órdenes de anillos, y una clave única glifo->letra
para todo el zodiaco (ascenso por coordenadas, 20 arranques). Como elegir lo mejor de tantas alineaciones favorece por
azar, el control es lo mismo con las etiquetas barajadas dentro de cada mes (300 veces): p = fracción de controles >= real.
-> results/zodiaco.md
"""
import re
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from voynich.ivtff import clean_line  # noqa: E402
from voynich.tokenize import tokenize  # noqa: E402

C = yaml.safe_load((ROOT / "config/cisiojanus.yaml").read_text())


def silabas(w):
    """Reglas latinas: qu = consonante; ae, au, oe, eu = una sílaba; cualquier otra vocal, una sílaba cada una."""
    w = re.sub("ae|au|oe|eu", "A", w.replace("qu", "q"))
    return len(re.findall("[aeiouyA]", w))


def dias(m):
    """Día d (0..) -> (palabra en la que cae, sílaba i-ésima de esa palabra)."""
    out = []
    for w in " ".join(C["meses"][m]).split():
        out += [(w, i) for i in range(silabas(w))]
    assert len(out) == C["dias"][m], (m, len(out), C["dias"][m])
    return out


def etiquetas():
    """mes -> lista de anillos (listas de etiquetas en el orden de la transcripción). @Lz abre anillo, &Lz sigue."""
    M = {}
    for ln in (ROOT / "data/raw/voynich/ZL3b-n.txt").read_text().splitlines():
        m = re.match(r"<(f7[0-3][rv]\d?)\.\d+,([@&+=])Lz>\s*(.*)", ln)
        if m and m.group(1) in C["paginas"]:
            t = clean_line(m.group(3)).replace(".", "").replace(",", "")
            ring = M.setdefault(C["paginas"][m.group(1)], [])
            if m.group(2) == "@" or not ring:
                ring.append([])
            if t and "?" not in t:
                ring[-1].append(t)
    return M


def alineaciones(rings, D):
    """Todas las formas de repartir las etiquetas de un mes en días consecutivos: orden de anillos x sentido x arranque."""
    out = []
    for orden in (rings, rings[::-1]):
        seq = [e for r in orden for e in r]
        for s in (1, -1):
            for r0 in range(D):
                out.append([(e, (r0 + s * j) % D) for j, e in enumerate(seq)])
    return out


def prepara(variante, mes_etq):
    """Para cada mes: G, L (alineaciones x etiquetas*K) glifo y letra de las K primeras posiciones (K=3 si la variante
    acaba en '3', si no K=1), V máscara de posiciones existentes; X, Y largos de etiqueta y texto llano."""
    K = 3 if variante.endswith("3") else 1
    gv, lv, P = {}, {}, []
    for m, rings in mes_etq.items():
        dd = dias(m); A = alineaciones(rings, len(dd))
        def glifos(e):
            t = tokenize(e, "glyph"); return t[1:] if "tras_o" in variante and t[0] == "o" and len(t) > 1 else t
        def llano(d):
            w, i = dd[d]
            if variante.startswith("palabra") or not re.search("[aeiouy]", w):
                return w
            ss = re.findall(r"[^aeiouy]*[aeiouy]+[^aeiouy]*?(?=[^aeiouy]?[aeiouy]|$)", w) or [w]
            return ss[min(i, len(ss) - 1)]
        G = np.array([[gv.setdefault(g[j] if j < len(g) else "", len(gv)) for e, d in a for g in [glifos(e)] for j in range(K)] for a in A])
        L = np.array([[lv.setdefault(w[j] if j < len(w) else "", len(lv)) for e, d in a for w in [llano(d)] for j in range(K)] for a in A])
        V = np.array([[j < len(glifos(e)) and j < len(llano(d)) for e, d in a for j in range(K)] for a in A])
        X = np.array([[len(tokenize(e, "glyph")) for e, d in a] for a in A], float)
        Y = np.array([[len(llano(d)) for e, d in a] for a in A], float)
        P.append((G, L, X, Y, V))
    return P, len(gv), len(lv)


def clave_unica(P, ng, nl, rng, arranques=20, vueltas=12):
    """Fracción máxima de aciertos glifo -> letra (posición a posición) con UNA clave para todo el zodiaco."""
    best = 0
    for _ in range(arranques):
        ali = [rng.integers(len(G)) for G, *_ in P]
        for _ in range(vueltas):
            cnt = np.zeros((ng, nl))
            for (G, L, X, Y, V), a in zip(P, ali):
                np.add.at(cnt, (G[a][V[a]], L[a][V[a]]), 1)
            k = cnt.argmax(1)
            nuevo = [int(((k[G] == L) & V).sum(1).argmax()) for G, L, X, Y, V in P]
            if nuevo == ali:
                break
            ali = nuevo
        best = max(best, sum(int(((k[G[a]] == L[a]) & V[a]).sum()) for (G, L, X, Y, V), a in zip(P, ali)))
    return best / sum(V[0].sum() for *_, V in P)


def largo(P):
    """Suma por mes de la mejor correlación (alineación) entre largo de etiqueta y largo del texto llano."""
    s = 0.0
    for G, L, X, Y, V in P:
        Xc, Yc = X - X.mean(1, keepdims=True), Y - Y.mean(1, keepdims=True)
        r = (Xc * Yc).sum(1) / np.sqrt((Xc ** 2).sum(1) * (Yc ** 2).sum(1) + 1e-12)
        s += r.max()
    return s / len(P)


def baraja(mes_etq, rng):
    out = {}
    for m, rings in mes_etq.items():
        todas = [e for r in rings for e in r]; rng.shuffle(todas); it = iter(todas)
        out[m] = [[next(it) for _ in r] for r in rings]
    return out


def falsas(E, rng, ruido=0.3):
    """Control positivo: misma forma de anillos, pero cada etiqueta = 'o' + la palabra del Cisiojanus de su día cifrada
    letra a letra (clave homofónica al azar sobre glifos EVA); arranque, sentido y orden de anillos al azar; una
    fracción `ruido` de etiquetas sustituida por etiquetas reales (figuras sin fiesta, errores)."""
    gl = ["a", "e", "d", "k", "l", "n", "r", "s", "t", "y", "ch", "sh", "cth", "ckh", "p", "f", "g", "i", "m", "q", "cph", "cfh", "x", "v", "b", "j"]
    clave = dict(zip("abcdefghijklmnopqrstuvwxyz", [gl[i] for i in rng.permutation(26)]))
    reales = [e for rs in E.values() for r in rs for e in r]; out = {}
    for m, rings in E.items():
        dd = dias(m); A = alineaciones(rings, len(dd)); a = A[rng.integers(len(A))]; it = iter(a)
        def cifra(w): return "o" + "".join(clave[c] for c in w)
        out[m] = [[cifra(dd[next(it)[1]][0]) if rng.random() > ruido else reales[rng.integers(len(reales))] for _ in r] for r in rings]
    return out


def main(nperm=300, cp=False):
    rng = np.random.default_rng(68)
    E = etiquetas(); E = falsas(E, rng) if cp else E; n = sum(len(r) for rs in E.values() for r in rs)
    rep = [f"# E68 · Etiquetas del zodiaco frente al Cisiojanus{' — CONTROL POSITIVO (etiquetas falsas)' if cp else ''}\n",
           f"{n} etiquetas legibles en {len(E)} meses ({', '.join(f'{m}: {sum(map(len, r))}' for m, r in sorted(E.items()))}). "
           f"Glifos iniciales: {Counter(tokenize(e, 'glyph')[0] for rs in E.values() for r in rs for e in r).most_common(6)}.\n",
           f"Control: etiquetas barajadas dentro de cada mes, {nperm} veces; p = fracción de controles >= real.\n",
           "| prueba | real | controles (media / 95 %) | p |", "|---|---|---|---|"]
    for var in ("palabra", "palabra_tras_o", "palabra_tras_o3", "silaba", "silaba_tras_o", "silaba_tras_o3"):
        P, ng, nl = prepara(var, E)
        real = (clave_unica(P, ng, nl, rng), largo(P))
        ctl = []
        for _ in range(nperm):
            Pc, ngc, nlc = prepara(var, baraja(E, rng)); ctl.append((clave_unica(Pc, ngc, nlc, rng), largo(Pc)))
        ctl = np.array(ctl)
        for j, nom in enumerate(("glifo -> letra, clave única (1 o 3 primeras posiciones)", "correlación de largos")):
            if j == 1 and "tras_o" in var:
                continue
            p = (np.sum(ctl[:, j] >= real[j]) + 1) / (nperm + 1)
            rep.append(f"| {var}: {nom} | {real[j]:.3f} | {ctl[:, j].mean():.3f} / {np.quantile(ctl[:, j], .95):.3f} | {p:.3f} |")
            print(rep[-1], flush=True)
    (ROOT / f"results/zodiaco{'_cp' if cp else ''}.md").write_text("\n".join(rep) + "\n")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 300, "--cp" in sys.argv)
