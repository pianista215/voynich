#!/usr/bin/env python3
"""T9 · "LUPA QUE SE DESPLAZA" (usuario 2026-12-25). Si el texto se cifró con un aparato o una plantilla que recorre la línea
desde su principio y convierte cada letra en k glifos seguidos (ignorando los espacios, que serían falsos), los bloques de k glifos
ALINEADOS con esa ventana son las unidades del cifrado y tienen menos variedad (menos entropía) que los bloques desalineados.
Se busca ese efecto de FASE para k = 2, 3, 4.

Método, por línea (glifos seguidos, sin espacios):
- zona interior [2k, L−2k) (lejos de los glifos especiales de principio y final de línea); bloques [s, s+k) con s ≡ φ (mod k), φ = 0..k−1;
- mismas unidades por fase (submuestreo a la menor), entropía H_φ de los bloques;
- S = max_φ (media de las demás fases − H_φ): cuánto destaca la fase más ordenada (no se supone cuál; si la lupa empieza un glifo
  más allá, sale φ = 1);
- nulo: a cada línea se le cambia la fase por un desfase al azar (rompe una alineación común a todas las líneas, conserva todo lo
  demás) → z de S. También alineando desde el FINAL de línea, y el largo de línea módulo k (χ²).
Lecturas: tokenización `glyph` (ch, sh, cth… = 1 glifo), `eva` (letra a letra) y `glyph_i` (iin, ee… = 1); secciones todo/A/B; CON y SIN la letra alta inicial
(decisión 16). Controles: POSITIVO = lengua cifrada con k glifos por letra (homófonos, espacios falsos), también con 1 % de glifos
perdidos o añadidos (decisión 17) y con la ventana sin reiniciar en cada línea (ahí la prueba es ciega, por construcción);
NEGATIVOS = Markov de orden 3 sobre los glifos de las líneas del Voynich (mismos largos y mismos arranques) y la lengua sin cifrar.

Uso: .venv/bin/python scripts/analisis/lupa.py  → results/lupa.json, results/lupa.md
"""
from __future__ import annotations

import json
import os
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from voynich import langmodel  # noqa: E402

KS = (2, 3, 4)
NNULL = 200
MINLEN = 20                      # glifos por línea (con k = 4 la zona interior queda en ≥ 4 glifos)
LANGS_CP = ("la", "it", "gmh", "fr")
SEEDS = (1, 2, 3)
OUT = ROOT / "results"


def guard():
    from voynich.gpu.safety import CpuGuard
    return CpuGuard(yaml.safe_load((ROOT / "config/search.yaml").read_text()).get("cpu_safety"), aux=True)


# ------------------------------------------------------------------ textos
def voynich(sec: str, scheme: str, sm: bool) -> list[list[str]]:
    """Líneas como listas de glifos, sin espacios. Una palabra ilegible corta la línea (el número de glifos que falta es desconocido
    y rompería la alineación): se queda lo anterior."""
    if sm:
        os.environ["VMS_SIN_MAYUS"] = "1"
    else:
        os.environ.pop("VMS_SIN_MAYUS", None)
    from voynich.pareja import voynich_lines
    from voynich.tokenize import tokenize
    out = []
    for ln in voynich_lines(sec):
        g = []
        for w in ln:
            if not w or "?" in w:
                break
            g += tokenize(w, scheme)
        if len(g) >= MINLEN:
            out.append(g)
    os.environ.pop("VMS_SIN_MAYUS", None)
    return out


def letras(lang: str, n: int, seed: int) -> list[int]:
    t = (ROOT / "data/lang" / lang / "corpus.txt").read_text().replace(" ", "")
    t = t[: int(len(t) * 0.9)]
    i0 = int(np.random.default_rng(seed).integers(0, len(t) - n))
    return [langmodel.A2I[c] for c in t[i0:i0 + n] if c in langmodel.A2I]


def cifra_lupa(lang: str, largos: list[int], k: int, seed: int, err: float = 0.0, reinicia: bool = True, fuerte: bool = False,
               pool: list | None = None) -> list[list[str]]:
    """Control POSITIVO: cada letra = un bloque de k glifos (alfabeto de 20 glifos; 1-3 homófonos por letra según su frecuencia,
    uso desigual). La lupa arranca en cada principio de línea (reinicia) o sigue de corrido sin mirar las líneas (reinicia=False:
    las líneas se cortan en cualquier glifo). err = probabilidad por glifo de perderlo o de meter uno de más (mala lectura).
    fuerte: muchos más homófonos (1-12 por letra, ~150 códigos). pool: los códigos se sacan de los k-gramas del PROPIO Voynich (con
    su frecuencia), para que los bloques desalineados también parezcan Voynich (control más difícil)."""
    rng = np.random.default_rng(seed * 101 + k)
    G = [chr(97 + i) for i in range(20)]
    nlet = sum(largos) // k + 50
    L = letras(lang, nlet + 10, seed)
    f = np.bincount(L, minlength=langmodel.NL) + 1.0
    nh = (np.clip(np.round(f / f.sum() * 24 * 6), 1, 12) if fuerte else np.clip(np.round(f / f.sum() * 24 * 2), 1, 3)).astype(int)
    if pool:
        pk, pw = pool
    usados, cod = set(), {}
    for c in range(langmodel.NL):
        cod[c] = []
        while len(cod[c]) < nh[c]:
            b = pk[rng.choice(len(pk), p=pw)] if pool else tuple(G[i] for i in rng.integers(0, 20, k))
            if b not in usados:
                usados.add(b); cod[c].append(b)
    pesos = {c: rng.dirichlet(np.ones(len(cod[c])) * 0.7) for c in cod}

    def bloque(c):
        return list(cod[c][rng.choice(len(cod[c]), p=pesos[c])])

    def ensucia(g):
        if not err:
            return g
        o = []
        for x in g:
            r = rng.random()
            if r < err / 2:
                continue                                    # glifo perdido
            o.append(x)
            if r > 1 - err / 2:
                o.append(o[-1] if pool and o else G[rng.integers(0, 20)])   # glifo de más
        return o

    out, i = [], 0
    if reinicia:
        for n in largos:
            g = []
            while len(g) < n and i < len(L):
                g += bloque(L[i]); i += 1
            out.append(ensucia(g[: n - n % k] if n % k else g))   # la línea acaba en un bloque entero
    else:
        flujo = []
        for c in L:
            flujo += bloque(c)
        p = int(rng.integers(0, k))
        for n in largos:
            out.append(ensucia(flujo[p:p + n])); p += n
    return [g for g in out if len(g) >= MINLEN]


def kgramas(lines, k):
    """k-gramas de glifos del Voynich (todas las posiciones) con su frecuencia: material para los códigos del control difícil."""
    c = Counter(tuple(g[i:i + k]) for g in lines for i in range(len(g) - k + 1))
    ks = list(c)
    w = np.array([c[x] for x in ks], float)
    return ks, w / w.sum()


def claro(lang: str, largos: list[int], seed: int) -> list[list[str]]:
    """Control NEGATIVO: la lengua sin cifrar, letras seguidas, con los largos de línea del Voynich."""
    L = letras(lang, sum(largos) + 10, seed)
    out, i = [], 0
    for n in largos:
        out.append([langmodel.ALPHABET[c] for c in L[i:i + n]]); i += n
    return [g for g in out if len(g) >= MINLEN]


def markov3(lines: list[list[str]], seed: int, k: int = 3) -> list[list[str]]:
    """Control NEGATIVO: cada línea se regenera con una cadena de Markov de orden 3 sobre los glifos de las líneas (con marca de
    principio de línea: conserva los arranques), con el mismo largo. Sin ventana que recorra la línea."""
    rng = np.random.default_rng(seed)
    T = defaultdict(Counter)
    for g in lines:
        s = ["^"] * k + g
        for i in range(k, len(s)):
            T[tuple(s[i - k:i])][s[i]] += 1
    P = {c: (list(n), np.array(list(n.values()), float) / sum(n.values())) for c, n in T.items()}
    allc = Counter(x for g in lines for x in g)
    fb = (list(allc), np.array(list(allc.values()), float) / sum(allc.values()))
    out = []
    for g in lines:
        ctx, o = ("^",) * k, []
        while len(o) < len(g):
            us, pr = P.get(ctx, fb)
            u = us[rng.choice(len(us), p=pr)]
            o.append(u); ctx = ctx[1:] + (u,)
        out.append(o)
    return out


# ------------------------------------------------------------------ medida
def _ids(lines):
    voc = {}
    return [np.array([voc.setdefault(x, len(voc)) for x in g], np.int64) for g in lines], len(voc)


def bloques(lines_ids, k, V):
    """Para cada línea: lista (por fase φ relativa al principio de línea) de códigos de bloque en la zona interior."""
    out = []
    for a in lines_ids:
        L = len(a)
        lo, hi = 2 * k, L - 2 * k
        por = []
        for ph in range(k):
            s0 = lo + ((ph - lo) % k)
            ss = np.arange(s0, hi - k + 1, k)
            if len(ss) == 0:
                por.append(np.zeros(0, np.int64)); continue
            c = np.zeros(len(ss), np.int64)
            for j in range(k):
                c = c * V + a[ss + j]
            por.append(c)
        out.append(por)
    return out


def _H(c):
    _, n = np.unique(c, return_counts=True)
    p = n / n.sum()
    return float(-(p * np.log2(p)).sum()), len(n)


def fases(B, k, desf, rng):
    """H por fase con las líneas desfasadas `desf` (0 = alineación real); mismas unidades por fase."""
    por = [[] for _ in range(k)]
    for lb, d in zip(B, desf):
        for ph in range(k):
            por[(ph + d) % k].append(lb[ph])
    por = [np.concatenate(p) if p else np.zeros(0, np.int64) for p in por]
    n = min(len(p) for p in por)
    if n < 200:
        return None
    Hs = [_H(rng.choice(p, n, replace=False) if len(p) > n else p) for p in por]
    return [h for h, _ in Hs], [t for _, t in Hs], n


def S_de(Hs):
    Hs = np.array(Hs)
    m = [(Hs.sum() - h) / (len(Hs) - 1) - h for h in Hs]
    i = int(np.argmax(m))
    return float(m[i]), i


def mide(lines, k, seed=0, desde="principio"):
    if desde == "final":
        lines = [g[::-1] for g in lines]
    ids, V = _ids(lines)
    B = bloques(ids, k, V)
    rng = np.random.default_rng(seed)
    r = fases(B, k, [0] * len(B), rng)
    if r is None:
        return None
    Hs, tipos, n = r
    S, ph = S_de(Hs)
    nul = []
    for _ in range(NNULL):
        rr = fases(B, k, rng.integers(0, k, len(B)), rng)
        nul.append(S_de(rr[0])[0])
    nul = np.array(nul)
    z = (S - nul.mean()) / (nul.std() + 1e-12)
    # largo de línea módulo k (la lupa deja líneas de bloques enteros)
    md = np.bincount([len(g) % k for g in lines], minlength=k)
    e = md.sum() / k
    chi2 = float(((md - e) ** 2 / e).sum())
    return {"S": round(S, 4), "fase": ph, "z": round(float(z), 2), "H": [round(h, 3) for h in Hs], "tipos": tipos, "n": n,
            "null_p95": round(float(np.percentile(nul, 95)), 4), "mod": md.tolist(), "chi2_mod": round(chi2, 1), "lineas": len(lines)}


# ------------------------------------------------------------------ principal
def main():
    g = guard()
    R = {"voynich": {}, "markov": {}, "positivo": {}, "claro": {}}
    t0 = time.time()
    largos_B = None
    for scheme in ("glyph", "eva", "glyph_i"):
        for sec in ("todo", "A", "B"):
            for sm in (False, True):
                g.after_launch(1.0, lambda: False)          # guardián de temperatura (aux: reanuda a 78 °C)
                lines = voynich(sec, scheme, sm)
                if scheme == "glyph" and sec == "B" and not sm:
                    largos_B = [len(x) for x in lines]; lines_B = lines
                for k in KS:
                    for desde in ("principio", "final"):
                        key = f"{scheme}/{sec}/{'sm' if sm else 'cm'}/k{k}/{desde}"
                        R["voynich"][key] = mide(lines, k, desde=desde)
                    if sec in ("todo", "B") and not sm:
                        for sd in (1, 2):
                            R["markov"][f"{scheme}/{sec}/k{k}/s{sd}"] = mide(markov3(lines, sd), k)
                print(f"{scheme}/{sec}/{'sm' if sm else 'cm'} {len(lines)} líneas  {time.time() - t0:.0f}s", flush=True)
    for lang in LANGS_CP:
        for k in KS:
            for sd in SEEDS:
                pool = kgramas(lines_B, k)
                for var, kw in (("limpio", {}), ("err1", {"err": 0.01}), ("err3", {"err": 0.03}), ("fuerte", {"fuerte": True}),
                                ("vms", {"pool": pool}), ("vms_fuerte", {"pool": pool, "fuerte": True}),
                                ("vms_fuerte_err1", {"pool": pool, "fuerte": True, "err": 0.01}), ("sin_reinicio", {"reinicia": False})):
                    R["positivo"][f"{lang}/k{k}/{var}/s{sd}"] = mide(cifra_lupa(lang, largos_B, k, sd, **kw), k)
            R["claro"][f"{lang}/k{k}"] = mide(claro(lang, largos_B, 1), k)
        print(f"controles {lang} {time.time() - t0:.0f}s", flush=True)
        g.after_launch(1.0, lambda: False)
    (OUT / "lupa.json").write_text(json.dumps(R, indent=1, ensure_ascii=False))
    informe(R)


def informe(R):
    def fila(k, r):
        if not r:
            return f"| {k} | — | | | | | |"
        return (f"| {k} | {r['S']:+.4f} | {r['fase']} | **{r['z']:.1f}** | {' / '.join(f'{h:.2f}' for h in r['H'])} | "
                f"{r['mod']} (χ² {r['chi2_mod']}) | {r['lineas']} |")
    cab = ["| configuración | S (bits) | fase | z | H por fase | largo mód k | líneas |", "|---|---|---|---|---|---|---|"]
    md = ["# T9 · ¿Una «lupa» de k glifos que recorre la línea? (efecto de fase)", "",
          "S = cuánto menos entropía tiene la fase más ordenada que las demás (bloques de k glifos en el interior de la línea); z frente a "
          f"desfasar cada línea al azar ({NNULL} veces). Con 3 lecturas (glyph, eva, glyph_i) × 3 secciones × 2 (letra alta) × 2 (principio/final) × 3 k = 108 "
          "pruebas, |z| ≥ 3,5 para contar (Bonferroni). χ² del largo de línea mód k: con k−1 grados de libertad, > 9,2 (k=2: 6,6) es p < 0,01.", ""]
    md += ["## Controles positivos (lengua cifrada con k glifos por letra)", ""] + cab
    md += [fila(k, r) for k, r in R["positivo"].items()]
    md += ["", "## Controles negativos", ""] + cab
    md += [fila("markov3/" + k, r) for k, r in R["markov"].items()] + [fila("claro/" + k, r) for k, r in R["claro"].items()]
    md += ["", "## Voynich", ""] + cab + [fila(k, r) for k, r in R["voynich"].items()]
    (OUT / "lupa.md").write_text("\n".join(md) + "\n")
    print("\n".join(md[-len(R['voynich']) - 2:]))


if __name__ == "__main__":
    main()
