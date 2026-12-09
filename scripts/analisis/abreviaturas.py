"""¿Los finales del Voynich son ABREVIATURAS de escriba ("9" = -us / con-)? Comprobaciones previas (E51).

1. Posición del "9" (EVA y): ¿al final, como -us, y al principio, como con-/cum-, igual que en un manuscrito latino?
2. ¿Cuántas palabras de cada lengua acaban en algo abreviable? (¿llega al 32-45 % de la y?)
3. ¿Raíz y final se combinan libremente (paradigma: ros-a, ros-am, ros-is) o el final lo dicta el glifo anterior?
   H(final), H(final|glifo anterior), H(final|raíz), % de palabras cuya raíz aparece con ≥ 2 finales (raíces vistas ≥ 5 veces).
4. ¿Qué hace abreviar con la entropía? latín normal / abreviado suave / suspensión total, frente al Voynich (h1, h2, longitud).
Muestras del mismo tamaño (N palabras) para que sean comparables.
Reproducir: nice .venv/bin/python -I scripts/analisis/abreviaturas.py -> results/abreviaturas.md
"""
import re
import sys
from collections import Counter, defaultdict

import numpy as np

sys.path.insert(0, ".")
from voynich.search import pages  # noqa: E402

N = 9000
rng = np.random.default_rng(0)


def H(c):
    v = np.array(list(c.values()), float)
    v /= v.sum()
    return float(-(v * np.log2(v)).sum())


def cond(pairs):  # H(y|x)
    return H(Counter(pairs)) - H(Counter(x for x, _ in pairs))


def glyphs(w):  # grupos EVA que son un solo signo
    return re.findall(r"cth|ckh|cph|cfh|ch|sh|.", w)


def vwords(sec):
    ws = [w for p in pages().values() if p.currier == sec and p.illustration != "combo" for l in p.lines
          for w in l.replace(",", ".").split(".") if w and re.fullmatch("[a-z]+", w)]
    return [tuple(glyphs(w)) for w in ws][:N]


def lwords(lang):
    ws = open(f"data/lang/{lang}/corpus.txt").read().split()
    return ws[len(ws) // 3: len(ws) // 3 + N]


# abreviaturas usuales; mayúsculas/dígitos = signos. 9 = con-/-us, 4 = -rum, 7 = et, 3 = -m/-et/-que, p = per...
def suave(w):
    w = {"et": "7", "est": "E", "per": "P", "pro": "R", "quod": "Q", "qui": "K"}.get(w, w)
    w = re.sub(r"^(con|com|cum)", "9", w)
    w = re.sub(r"us$", "9", w)
    w = re.sub(r"rum$", "4", w)
    w = re.sub(r"que$", "3", w)
    w = re.sub(r"(er|re)$", "S", w)
    w = re.sub(r"ur$", "2", w)
    return re.sub(r"[mn]$", "~", w)


def suspension(w):  # toda terminación -> uno de 4 signos según su tipo
    if len(w) < 4:
        return suave(w)
    w = re.sub(r"^(con|com|cum)", "9", w)
    for pat, s in ((r"(orum|arum|ibus|[aeiou]s)$", "9"), (r"(ntur|tur|[aeiou]r|er[ea])$", "2"),
                   (r"([aeiou]nt|[aeiou]t)$", "3"), (r"[aeiou][mn]$", "~"), (r"[aeiou]{1,2}$", "9")):
        n = re.sub(pat, s, w)
        if n != w:
            return n
    return w


def fila(name, ws):
    ws = [tuple(w) for w in ws if len(w)]
    flat = [g for w in ws for g in w]
    h1 = H(Counter(flat))
    h2 = cond(list(zip(flat, flat[1:])))
    hw = cond([(a, b) for w in ws for a, b in zip(w, w[1:])])
    w2 = [w for w in ws if len(w) >= 2]
    fin = Counter(w[-1] for w in ws)
    hf, hfa = H(Counter(w[-1] for w in w2)), cond([(w[-2], w[-1]) for w in w2])
    st = defaultdict(list)
    for w in w2:
        if len(w) >= 3:
            st[w[:-1]].append(w[-1])
    ok = {s: v for s, v in st.items() if len(v) >= 5}
    tot = sum(map(len, ok.values()))
    # Miller-Madow (la muestra por raíz es pequeña)
    hfs = sum(len(v) * (H(Counter(v)) + (len(set(v)) - 1) / (2 * len(v) * np.log(2))) for v in ok.values()) / tot
    dom = sum(max(Counter(v).values()) for v in ok.values()) / tot
    top4 = sum(c for _, c in fin.most_common(4)) / len(ws)
    return (f"| {name} | {np.mean([len(w) for w in ws]):.2f} | {h1:.2f} | {h2:.2f} | {hw:.2f} | {top4:.0%} | {hf:.2f} | "
            f"{hfa:.2f} | **{hfa / hf:.2f}** | {hfs:.2f} | {dom:.0%} |")


V = {s: vwords(s) for s in "AB"}
out = ["# ¿Son abreviaturas los finales?", "", "## 1. Posición de los signos candidatos", "",
       "| glifo | sección | inicial | medio | final | solo |", "|---|---|---|---|---|---|"]
for g in "yrslmn":
    for s in "AB":
        c = Counter()
        for w in V[s]:
            for i, x in enumerate(w):
                if x == g:
                    c["solo" if len(w) == 1 else "ini" if i == 0 else "fin" if i == len(w) - 1 else "med"] += 1
        t = sum(c.values())
        out.append(f"| {g} | {s} | {c['ini']/t:.0%} | {c['med']/t:.0%} | {c['fin']/t:.0%} | {c['solo']/t:.0%} |")

out += ["", "## 2. % de palabras con el final (o inicio) que el escriba abreviaría", "",
        "| lengua | -us | con-/com-/cum | -us, -is, -os, -as, -es | vocal+m/n |", "|---|---|---|---|---|"]
for l in ("la", "la_rit", "osp_xv", "ca", "oc", "fr", "it"):
    ws = lwords(l)
    f = lambda p: sum(bool(re.search(p, w)) for w in ws) / len(ws)  # noqa: E731
    out.append(f"| {l} | {f('us$'):.1%} | {f('^(con|com|cum)'):.1%} | {f('[aeiou]s$'):.1%} | {f('[aeiou][mn]$'):.1%} |")

out += ["", "## 3-4. Entropía y combinación raíz + final", "",
        "`H(fin|ant)/H(fin)` = cuánta incertidumbre del final queda al saber el signo anterior (1 = libre, 0 = dictado). "
        "`H(fin|raíz)`, `dominante` = raíces vistas ≥ 5 veces: entropía de su final y % que usa el final más corriente.", "",
        "| texto | long | h1 | h2 | h2 dentro | 4 finales top | H(fin) | H(fin\\|ant) | H(fin\\|ant)/H(fin) | H(fin\\|raíz) | dominante |",
        "|---|---|---|---|---|---|---|---|---|---|---|"]
for s in "AB":
    out.append(fila(f"**Voynich {s}**", V[s]))
for l in ("la", "la_rit", "osp_xv", "ca", "oc", "it"):
    out.append(fila(l, lwords(l)))
for l in ("la", "la_rit", "osp_xv", "oc"):
    out.append(fila(f"{l}, abreviado suave", [suave(w) for w in lwords(l)]))
    out.append(fila(f"{l}, suspensión total", [suspension(w) for w in lwords(l)]))
open("results/abreviaturas.md", "w").write("\n".join(out) + "\n")
print("\n".join(out))
