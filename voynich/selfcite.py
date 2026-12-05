"""¿Autocopia (Timm & Schinner, 2020) o lengua?

Hipótesis de autocopia: el texto se generó copiando palabras de líneas cercanas (sobre todo
las ANTERIORES) y modificándolas ligeramente. Si es así, las variantes "a un símbolo de
distancia" de cada palabra se concentran en las líneas vecinas y caen con la distancia.
En una lengua, ese perfil es casi plano (solo repetición temática y palabras funcionales).

Para cada palabra (>= 3 símbolos) y cada desplazamiento k de línea (-K..K) en la misma
página se mide:
  exacta%  : hay una palabra IDÉNTICA en la línea i+k
  var1%    : hay una palabra a distancia de edición 1 (no idéntica) en la línea i+k
y lo mismo frente a líneas al azar de OTRAS páginas ("lejos"). Las lenguas reales se
trocean en "líneas" y "páginas" del mismo tamaño medio que las del Voynich.
"""
from __future__ import annotations

import random
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
K = 6


def _near1(a, b) -> bool:
    la, lb = len(a), len(b)
    if a == b or abs(la - lb) > 1:
        return False
    if la == lb:
        d = 0
        for x, y in zip(a, b):
            if x != y:
                d += 1
                if d > 1:
                    return False
        return d == 1
    s, l = (a, b) if la < lb else (b, a)
    i = 0
    while i < len(s) and s[i] == l[i]:
        i += 1
    return s[i:] == l[i + 1:]


def profile(pages: list[list[list[str]]], seed: int = 0, far_samples: int = 3) -> dict:
    """pages: lista de páginas; página = lista de líneas; línea = lista de palabras."""
    rng = random.Random(seed)
    ex = defaultdict(int)
    v1 = defaultdict(int)
    den = defaultdict(int)
    all_lines = [(pi, li) for pi, p in enumerate(pages) for li in range(len(p))]
    for pi, page in enumerate(pages):
        sets = [set(l) for l in page]
        for li, line in enumerate(page):
            for w in line:
                if len(w) < 3:
                    continue
                targets = []
                for k in range(-K, K + 1):
                    if k == 0:
                        continue
                    j = li + k
                    if 0 <= j < len(page):
                        targets.append((k, page[j], sets[j]))
                for _ in range(far_samples):
                    qi, qj = rng.choice(all_lines)
                    if qi != pi:
                        targets.append(("lejos", pages[qi][qj], None))
                for k, tl, ts in targets:
                    den[k] += 1
                    if (w in ts) if ts is not None else (w in tl):
                        ex[k] += 1
                    elif any(_near1(w, u) for u in tl):
                        v1[k] += 1
    keys = [k for k in range(-K, K + 1) if k != 0] + ["lejos"]
    return {k: (ex[k] / max(1, den[k]), v1[k] / max(1, den[k]), den[k]) for k in keys}


def voynich_pages(section: str | None = None):
    from .search import pages
    out = []
    for p in pages().values():
        if section and p.currier != section:
            continue
        lines = []
        for l in p.lines:
            ws = [w for w in l.replace(",", ".").replace("?", "").split(".") if w]
            if ws:
                lines.append(ws)
        if len(lines) >= 5:
            out.append(lines)
    return out


def chop(words: list[str], wpl: int, lpp: int) -> list[list[list[str]]]:
    lines = [words[i:i + wpl] for i in range(0, len(words) - wpl, wpl)]
    return [lines[i:i + lpp] for i in range(0, len(lines) - lpp, lpp)]


def run(max_words: int = 36000) -> str:
    import yaml
    vp = voynich_pages()
    nw = sum(len(l) for p in vp for l in p)
    nl = sum(len(p) for p in vp)
    wpl = round(nw / nl)
    lpp = round(nl / len(vp))
    res = {}
    for sec in ("A", "B"):  # "lejos" dentro de la misma sección: A y B tienen vocabularios distintos
        res[f"Voynich Currier {sec}"] = profile(voynich_pages(sec))
    langs = list(yaml.safe_load((ROOT / "config" / "languages.yaml").read_text()))
    for l in langs:
        f = ROOT / "data" / "lang" / l / "corpus.txt"
        if f.exists():
            ws = f.read_text().split()
            mid = len(ws) // 3
            res[l] = profile(chop(ws[mid:mid + max_words], wpl, lpp))

    def row(name, pr, idx):
        cells = [f"{pr[k][idx]*100:4.1f}" for k in (-3, -2, -1, 1, 2, 3)]
        near = np.mean([pr[k][idx] for k in (-1, 1)])
        far = pr["lejos"][idx]
        return (f"| {name:20} | " + " | ".join(cells) + f" | {far*100:4.1f} | "
                f"{near/max(far,1e-9):4.2f} |")

    head = ("| texto | k=-3 | k=-2 | k=-1 | k=+1 | k=+2 | k=+3 | lejos | cerca/lejos |\n"
            "|---|---|---|---|---|---|---|---|---|")
    out = [f"# ¿Autocopia o lengua? (líneas de ~{wpl} palabras, páginas de ~{lpp} líneas)", "",
           "k = desplazamiento de línea (k=-1 la línea anterior). Valores en % de palabras (≥3 símbolos).", "",
           "## Variante a UN símbolo de distancia (no idéntica) en la línea i+k", "", head]
    for n, pr in res.items():
        out.append(row(n, pr, 1))
    out += ["", "## Palabra IDÉNTICA en la línea i+k", "", head]
    for n, pr in res.items():
        out.append(row(n, pr, 0))
    out += ["", "**Cómo leerlo:** en una lengua, `cerca/lejos` es bajo (perfil casi plano). La "
            "autocopia predice `cerca/lejos` claramente mayor en las variantes a un símbolo. "
            "(No se mide la dirección anterior→siguiente: esta estadística es simétrica por "
            "construcción.)"]
    return "\n".join(out) + "\n"
