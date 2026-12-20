"""E76 (Steganographia: cuentan palabras alternas) y E78 (Bacon: mensaje en la elección k/t, ch/sh, l/r, a/o). Clave única por sección,
real frente a wshuf y markov, solo CPU, reanudable -> results/stegano.jsonl, results/bacon.jsonl.
--cp: control de extremo a extremo: esconde latín/italiano DENTRO del Voynich con ese método y lo busca con el mismo programa.
Uso: nice -n 10 .venv/bin/python -W ignore scripts/ocultos.py stegano|bacon [--cp]"""
import argparse
import sys
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from voynich import derivadas, langmodel, ocultos as oc, pareja as p, unica  # noqa: E402
from voynich.tokenize import tokenize  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("ataque", choices=["stegano", "bacon"])
ap.add_argument("--sections", default="B,A")
ap.add_argument("--threads", type=int, default=6)
ap.add_argument("--iters", type=int, default=200_000)
ap.add_argument("--cp", action="store_true")
a = ap.parse_args()


def variantes():
    """(nombre, unidad, función texto -> símbolos), de lo más probable a lo menos."""
    if a.ataque == "stegano":
        for letras in oc.LETRAS:
            for un in ("linea", "parrafo"):
                for d in (0, 1):
                    yield f"{letras}/{un}/{d}", un, lambda U, d=d, l=letras: oc.steganographia(U, d, l)
    else:
        for c, canal in oc.canales().items():
            for un in oc.UNIDADES:
                yield f"{c}/{un}", un, lambda U, canal=canal: oc.bacon(U, canal)


def indexa(S, minimo=5):
    voc = [x for x, c in Counter(x for x in S if x is not None).most_common() if c >= minimo]
    ix = {x: i for i, x in enumerate(voc)}
    return np.array([ix.get(x, -1) for x in S], np.int32), voc


def configs():
    for sec in a.sections.split(","):
        T = oc.texto(sec)
        for nom, un, f in variantes():
            seq, voc = indexa(f(oc.unidades(T, un)))
            ws = [seq[i:i + 1] for i in range(len(seq))]
            for lang in derivadas.BASE:
                yield f"{nom}/{sec}/{lang}", seq, ws, np.zeros(len(voc), np.int32), voc, lang


# ------------------------------------------------------------------ controles positivos
def letras_de(lang):
    w = (ROOT / "data/lang" / lang / "corpus.txt").read_text().split()
    return iter(langmodel.to_ids("".join(w[int(len(w) * .8):])).astype(int))


def esconde_stegano(U, d, letras, it, rng):
    """Cambia los glifos que cuentan por latín cifrado con homófonos (tantos signos como glifos tiene el Voynich)."""
    G = [g for g, _ in Counter(x for u in U if u for w in u for x in tokenize(w, "glyph")).most_common(22) if g != "?"]
    orden = [langmodel.A2I[c] for c in "eiatnusrocmldpqbfghxyzkw"]         # las letras frecuentes llevan 1 signo; las raras se quedan sin él
    glifo = {l: G[i] for i, l in enumerate(rng.permutation(orden[:len(G)]))}
    verdad = {g: l for l, g in glifo.items()}; V = []
    for u in U:
        if u is None:
            V.append(None); continue
        u = list(u)
        for j in range(d, len(u), 2):
            g = list(tokenize(u[j], "glyph"))
            for i in oc.elegidas(u[j], letras):
                l = next(it)
                while l not in glifo: l = next(it)
                if i < len(g): g[i] = glifo[l]
            u[j] = g
        V.append(u)
    return V, verdad


def esconde_bacon(U, canal, it):
    """Elige k/t, ch/sh, l/r, a/o según los 5 bits de cada letra; el resto del Voynich queda igual."""
    inv = {v: k for k, v in oc.PARES.items()}; V = []
    for u in U:
        if u is None:
            V.append(None); continue
        n = len(oc.bits(u, canal)) // 5; b = iter([l >> k & 1 for l in (next(it) for _ in range(n)) for k in range(5)])
        def cambia(m):
            q = oc.PARES[m.group()][0]
            if q not in canal: return m.group()
            x = next(b, None)
            return m.group() if x is None else inv[q, x ^ canal[q]]
        V.append([oc.VAR.sub(cambia, w) for w in u])
    return V, {l: l for l in range(24)}


def controles():
    rng = np.random.default_rng(1)
    pruebas = [("inicial", "linea", 0), ("inicial", "parrafo", 1), ("todas", "linea", 1), ("impares", "linea", 0), ("pares", "parrafo", 0)] \
        if a.ataque == "stegano" else [("k", "parrafo"), ("ch", "pagina"), ("l", "linea"), ("a", "linea"), ("todas5", "linea")]
    for sec in a.sections.split(","):
        T = oc.texto(sec)
        for x in pruebas:
            for lang in ("la", "it"):
                U = oc.unidades(T, x[1])
                if a.ataque == "stegano":
                    V, verdad = esconde_stegano(U, x[2], x[0], letras_de(lang), rng)
                    S = []                                  # las palabras cifradas ya vienen en glifos
                    for u in V:
                        if u is None:
                            S.append(None); continue
                        for w in u[x[2]::2]:
                            S += [w[i] for i in {"inicial": range(1), "todas": range(len(w)), "impares": range(0, len(w), 2),
                                                 "pares": range(1, len(w), 2)}[x[0]]]
                else:
                    canal = oc.canales()[x[0]]
                    V, verdad = esconde_bacon(U, canal, letras_de(lang)); S = oc.bacon(V, canal)
                seq, voc = indexa(S); lm = unica.modelo_sin_rachas(lang)
                r = p.solve(seq, np.zeros(len(voc), np.int32), lm, threads=a.threads, iters=a.iters); s = seq[seq >= 0]
                t = np.array([verdad.get(v, 99) for v in voc])
                print(f"CONTROL {a.ataque} {'/'.join(map(str, x))}/{sec}/{lang} n={len(s)} sym={len(voc)} acierto "
                      f"{[round(float((k[s] == t[s]).mean()), 2) for _, k in r][:5]} leg {p.leg(seq, r[0][1], lm):.2f} "
                      f"{p.text(seq, r[0][1])[:60]}", flush=True)


if a.cp:
    controles()
else:
    unica.ataca(f"{a.ataque}.jsonl", configs(), threads=a.threads, iters=a.iters, modelo=unica.modelo_sin_rachas)
