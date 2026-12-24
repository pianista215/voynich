"""¿Cuánto "baila" la transcripción? (decisión 17, usuario 2026-12-24)

Compara línea a línea ZL3b (la que usamos) con IT2a (Takahashi), dos lecturas independientes del mismo manuscrito,
y cuenta las dudas que ZL declara ella misma ([a:b]). Alineación por glifo EVA (difflib) en las líneas con el mismo
locus. Mide: % de glifos distintos (sin contar espacios), parejas confundidas, glifos perdidos/sobrantes, y
diferencias de espacios (palabras partidas o pegadas).
Ojo: una discrepancia indica que AL MENOS uno de los dos se equivoca (o que el glifo es ambiguo); la tasa real de
error de ZL es ≲ la discrepancia. Es una cota práctica para el control con ruido (ruido_control.py).
Uso: .venv/bin/python scripts/analisis/transcripciones.py → results/transcripciones.md
"""
from __future__ import annotations

import difflib
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from voynich.ivtff import LINE_RE, clean_line  # noqa: E402

ZL = ROOT / "data/raw/voynich/ZL3b-n.txt"
IT = ROOT / "data/raw/voynich/IT2a-n.txt"


def lineas(path, alt=0):
    out = {}
    for raw in open(path, encoding="latin-1"):
        m = LINE_RE.match(raw.rstrip("\n"))
        if m:
            out[(m.group(1), int(m.group(2)))] = (m.group(3), m.group(4), clean_line(m.group(4), alt))
    return out


def main():
    zl, it = lineas(ZL), lineas(IT)
    zl1 = lineas(ZL, 1)
    comunes = sorted(set(zl) & set(it), key=lambda k: (k[0], k[1]))
    tot = dif = ilegibles = 0
    sust, borr, ins = Counter(), Counter(), Counter()
    pegadas = partidas = 0
    lin_dif = 0
    pal_tot = pal_dif = 0
    por_glifo = Counter(); glifo_tot = Counter()
    for k in comunes:
        a = zl[k][2]; b = it[k][2]
        # espacios: ',' (dudoso) y '.' cuentan igual; se comparan las fronteras de palabra aparte
        wa = re.split(r"[.,]", a); wb = re.split(r"[.,]", b)
        ca = a.replace(".", "").replace(",", ""); cb = b.replace(".", "").replace(",", "")
        if "?" in ca or "?" in cb:
            ilegibles += 1
        tot += len(ca)
        for g in ca:
            glifo_tot[g] += 1
        sm = difflib.SequenceMatcher(None, ca, cb, autojunk=False)
        d_lin = 0
        for op, i1, i2, j1, j2 in sm.get_opcodes():
            if op == "equal":
                continue
            x, y = ca[i1:i2], cb[j1:j2]
            if "?" in x or "?" in y:
                continue
            d_lin += max(len(x), len(y))
            if op == "replace" and len(x) == len(y):
                for p, q in zip(x, y):
                    sust[(p, q)] += 1; por_glifo[p] += 1
            elif op == "replace":
                sust[(x, y)] += 1
                for p in x:
                    por_glifo[p] += 1
            elif op == "delete":
                borr[x] += 1
                for p in x:
                    por_glifo[p] += 1
            else:
                ins[y] += 1
        dif += d_lin
        lin_dif += d_lin > 0
        # palabras: misma cadena sin espacios → comparar fronteras
        if ca == cb:
            fa = {sum(len(w) for w in wa[:i + 1]) for i in range(len(wa) - 1)}
            fb = {sum(len(w) for w in wb[:i + 1]) for i in range(len(wb) - 1)}
            pegadas += len(fa - fb)      # ZL separa, IT junta
            partidas += len(fb - fa)     # IT separa, ZL junta
        pal_tot += len(wa)
        pal_dif += sum(1 for w in wa if w not in wb)
    alts = sum(1 for k in zl if zl[k][2] != zl1[k][2])
    nalt = sum(len(re.findall(r"\[[^\]]*:[^\]]*\]", v[1])) for v in zl.values())
    o = ["# ¿Cuánto baila la transcripción? ZL3b frente a Takahashi (IT2a)", "",
         f"- Líneas con el mismo locus en las dos: **{len(comunes)}** (ZL {len(zl)}, IT {len(it)}); con algún '?': {ilegibles}.",
         f"- Glifos EVA comparados (sin espacios): **{tot}**; distintos (sin contar '?'): **{dif} = {dif/tot:.2%}**.",
         f"- Líneas con alguna diferencia de glifo: **{lin_dif} = {lin_dif/len(comunes):.1%}**.",
         f"- Palabras de ZL que no aparecen igual en la línea de IT: {pal_dif} de {pal_tot} = {pal_dif/pal_tot:.1%}.",
         f"- Espacios en líneas con los mismos glifos: ZL separa e IT junta {pegadas} veces; IT separa y ZL junta {partidas}.",
         f"- Dudas declaradas por la propia ZL (`[a:b]`): {nalt} en {alts} líneas.", "",
         "Una discrepancia significa que al menos uno de los dos lee mal (o que el glifo es ambiguo): la tasa de error de ZL es, "
         "a ojo, del orden de la mitad de la discrepancia o menos. Sirve como cota para el control con ruido.", "",
         "## Parejas confundidas más frecuentes (ZL → IT)", "", "| ZL | IT | veces |", "|---|---|---|"]
    for (p, q), n in sust.most_common(30):
        o.append(f"| `{p}` | `{q}` | {n} |")
    o += ["", "## Glifos que ZL tiene y IT no (perdidos/sobrantes)", "", "| ZL de más | veces | | IT de más | veces |", "|---|---|---|---|---|"]
    B, I = borr.most_common(15), ins.most_common(15)
    for i in range(max(len(B), len(I))):
        b = B[i] if i < len(B) else ("", "")
        c = I[i] if i < len(I) else ("", "")
        o.append(f"| `{b[0]}` | {b[1]} | | `{c[0]}` | {c[1]} |")
    o += ["", "## Glifos con más discrepancia (sobre sus apariciones en ZL)", "", "| glifo | apariciones | con discrepancia | % |", "|---|---|---|---|"]
    for g, n in sorted(glifo_tot.items(), key=lambda x: -por_glifo[x[0]] / max(1, x[1])):
        if n >= 200:
            o.append(f"| `{g}` | {n} | {por_glifo[g]} | {por_glifo[g]/n:.1%} |")
    (ROOT / "results/transcripciones.md").write_text("\n".join(o) + "\n")
    print("\n".join(o[:9]))


if __name__ == "__main__":
    main()
