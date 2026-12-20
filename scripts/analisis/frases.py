"""E86 (usuario, 2026-12-20): combinaciones de 2, 3 y 4 palabras que se repiten en el manuscrito, y ¿hay estribillos como en cantigas y letanías?
-> results/combinaciones_repetidas.html y results/frases.md
Una combinación no cruza párrafos (sí líneas del mismo párrafo). Apariciones sin solaparse. Palabras con signo ilegible cortan. Espacio dudoso (,) =
espacio. Azar: palabras barajadas dentro de su página (conserva el vocabulario de cada página; nada depende del orden del libro)."""
import html
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT))
from voynich import ivtff  # noqa: E402
from voynich.limpia import RAW  # noqa: E402
rng = np.random.default_rng(0); NSH = 100
def bloques():
    P = ivtff.parse(RAW); B = []
    for raw in open(RAW, encoding="latin-1"):
        m = ivtff.LINE_RE.match(raw.rstrip("\n"))
        if not m: continue
        fo, n, code = m.group(1), int(m.group(2)), m.group(3); ws = [(w, fo, n) for w in re.split("[.,]", ivtff.clean_line(m.group(4))) if w]
        parr = len(code) > 1 and code[1] == "P"
        if not (parr and B and B[-1][0] == (fo, "P") and "<%>" not in m.group(4)): B.append([(fo, "P" if parr else "otro"), []])
        B[-1][1].extend(ws)
    return B, P
def combos(B, n):
    """B = [(página, [palabra...])] -> {combinación: [(página, bloque, posición)]} sin solapes."""
    R = defaultdict(list); u = {}
    for k, (pg, w) in enumerate(B):
        for i in range(len(w) - n + 1):
            c = tuple(w[i:i + n])
            if any("?" in x for x in c): continue
            if u.get(c, (-1, 0))[0] == k and i < u[c][1] + n: continue
            u[c] = (k, i); R[c].append((pg, k, i))
    return R
def medida(B, n):
    """nº de combinaciones que salen 2+ y 3+ veces; nº que se repite 3+ veces DENTRO de una misma página (estribillo); máximo en una página."""
    R = combos(B, n); g = [max(Counter(x[0] for x in v).values()) for v in R.values() if len(v) > 1]
    return np.array([sum(len(v) > 1 for v in R.values()), sum(len(v) > 2 for v in R.values()), sum(x > 2 for x in g), max(g, default=1)])
def baraja(B):
    pg = defaultdict(list)
    for p, w in B: pg[p] += w
    pg = {p: iter([w[i] for i in rng.permutation(len(w))]) for p, w in pg.items()}
    return [(p, [next(pg[p]) for _ in w]) for p, w in B]
def cantigas():
    """Una cantiga = una página. El estribillo, que la edición abrevia con «...», se escribe entero."""
    t = (ROOT / "data/raw/corpus/gp/cantigas.txt").read_text(errors="replace"); out = []
    for c in re.split(r"obra=Cantigas de Santa Maria", t)[1:]:
        L = [x.strip() for x in c.split("\n")]; i = next((k for k, x in enumerate(L) if x.startswith("|notas")), 0); L = [x for x in L[i + 1:] if not re.match(r"^\w\w:|^\||^=|^obra", x)]
        es = [e.split("\n") for e in re.split(r"\n\s*\n+", "\n".join(L)) if e.strip()]; es = [[x for x in e if x] for e in es]
        ref = next((e for e in es[:4] if 2 <= len(e) <= 8 and not any(x.endswith("...") for x in e)), []); v = []
        for e in es:
            for x in e: v += ref if re.search(r"(\.\.\.|…)\W*$", x) and ref else [x]
        w = re.findall(r"[^\W\d_]+", " ".join(v).lower())
        if len(w) > 40: out.append(w)
    return out
def trocea(w, n): return [w[i:i + n] for i in range(0, len(w), n)]
def muestra(P, n):
    o, k = [], 0
    for i, p in enumerate(P):
        if k >= n: break
        o.append((i, p[:n - k])); k += len(p)
    return o
if __name__ == "__main__":
    import salmos
    B0, P = bloques(); B = [(p[0], [x[0] for x in w]) for p, w in B0]; o = ["# E86 · Combinaciones de palabras que se repiten", ""]
    sh = {n: [] for n in (2, 3, 4)}; ex = {n: Counter() for n in (2, 3, 4)}
    for _ in range(NSH):
        S = baraja(B)
        for n in sh:
            sh[n].append(medida(S, n)); ex[n].update({c: len(v) for c, v in combos(S, n).items()})
    o += ["## Todo el manuscrito frente al azar (palabras barajadas dentro de la página)", "", "| palabras | salen 2+ veces | azar | p | salen 3+ veces | azar | p | 3+ veces en una misma página | azar |", "|---|---|---|---|---|---|---|---|---|"]
    M = {}
    for n in sh:
        r = medida(B, n); a = np.array(sh[n]); M[n] = (r, a); p = [(1 + (a[:, k] >= r[k]).sum()) / (NSH + 1) for k in range(3)]
        o.append(f"| {n} | {r[0]} | {a[:,0].mean():.0f} ± {a[:,0].std():.0f} | {p[0]:.2f} | {r[1]} | {a[:,1].mean():.1f} ± {a[:,1].std():.1f} | {p[1]:.2f} | {r[2]} | {a[:,2].mean():.1f} |")
    o += ["", "## Comparación con cantos y con prosa (11.000 palabras de cada uno)", "", "| texto | 3 palabras, 2+ veces | azar | 3 palabras, 3+ veces | 3 palabras, 3+ veces en la misma página/canto | 4 palabras, 2+ veces | azar | 4 palabras, 3+ en la misma página/canto |", "|---|---|---|---|---|---|---|---|"]
    txt = {}
    for s in "AB": txt[f"Voynich {s}"] = [(p[0], [x[0] for x in w]) for p, w in B0 if p[1] == "P" and P[p[0]].currier == s]
    rd = lambda l: (ROOT / "data/lang" / l / "corpus.txt").read_text().split()  # noqa: E731
    can = cantigas(); sal = [[w for v in p for w in v] for p in salmos.salterio()]; print(len(can), "cantigas", sum(map(len, can)), can[0][:60])
    txt |= {"Cantigas de Santa María": muestra(can, 11000), "Salmos": muestra(sal, 11000), "Letanías y ritual": muestra(trocea(rd("la_rit"), 200), 11000), "Trovadores y crónica (occitano)": muestra(trocea(rd("oc"), 200), 11000),
            "Prosa y poesía italiana": muestra(trocea(rd("it"), 200), 11000), "Recetario francés y crónicas": muestra(trocea(rd("fr"), 200), 11000)}
    for k, b in txt.items():
        if k == "Voynich B":   # mismo tamaño: páginas al azar hasta 11.000 palabras
            ps = list(dict.fromkeys(p for p, _ in b)); rng.shuffle(ps); q, c = set(), 0
            for p in ps:
                if c >= 11000: break
                q.add(p); c += sum(len(w) for x, w in b if x == p)
            b = [x for x in b if x[0] in q]
        r3, r4 = medida(b, 3), medida(b, 4); a = [baraja(b) for _ in range(20)]; a3 = np.mean([medida(x, 3) for x in a], 0); a4 = np.mean([medida(x, 4) for x in a], 0)
        o.append(f"| {k} ({sum(len(w) for _, w in b)}) | {r3[0]} | {a3[0]:.1f} | {r3[1]} | {r3[2]} | {r4[0]} | {a4[0]:.1f} | {r4[2]} |")
    e = html.escape; sec = []; mil = lambda n: f"{n:,}".replace(",", ".")  # noqa: E731
    for n in (3, 2, 4):
        R = {c: v for c, v in combos(B, n).items() if len(v) > 1}; tot = len(R); mn = 3 if n == 2 else 2; R = {c: v for c, v in R.items() if len(v) >= mn}
        orden = sorted(R, key=lambda c: (-len(R[c]), -max(Counter(x[0] for x in R[c]).values()), c)); f = []
        for c in orden:
            d = defaultdict(list)
            for pg, k, i in R[c]: d[pg].append(B0[k][1][i][2])
            li = "".join(f'<li{" class=r" if len(l) > 1 else ""}><b>{pg}</b> <span>{"línea" if len(l) == 1 else "líneas"} {", ".join(map(str, l))}</span></li>' for pg, l in d.items())
            f.append(f'<tr data-w="{e(" ".join(c))}"><td class="w">{e(" ".join(c))}</td><td class="n">{len(R[c])}</td><td class="n">{ex[n][c]/NSH:.1f}</td><td class="n">{len(d)}</td><td><ul>{li}</ul></td></tr>'.replace(f'{ex[n][c]/NSH:.1f}', f'{ex[n][c]/NSH:.1f}'.replace(".", ",")))
        r, a = M[n]; sec.append(f'<h2 id="c{n}">Combinaciones de {n} palabras</h2><p>{mil(tot)} combinaciones salen dos veces o más. Con las palabras barajadas dentro de cada página saldrían unas {mil(round(a[:,0].mean()))}.'
              + (f" La tabla lista las {mil(len(R))} que salen tres veces o más." if mn == 3 else "") + f'</p><div class="x"><table class="r"><thead><tr><th>Combinación</th><th class="n">Veces</th><th class="n">Por azar</th><th class="n">Páginas</th><th>Dónde</th></tr></thead><tbody>{"".join(f)}</tbody></table></div>')
        print(n, tot, len(R), [(" ".join(c), len(R[c]), ex[n][c] / NSH, len({x[0] for x in R[c]})) for c in orden[:15]])
        if n > 2: print("  misma página:", [(" ".join(c), k) for c in orden for k in [Counter(x[0] for x in R[c]).most_common(1)[0]] if k[1] > 1][:20])
    css = re.search(r"<style>\n(.*?)</style>", (ROOT / "results/palabras_repetidas.html").read_text(), re.S).group(1)
    (ROOT / "results/combinaciones_repetidas.html").write_text(f"""<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Combinaciones repetidas del Voynich</title><style>
{css}a{{color:var(--a)}}td.w{{min-width:11rem}}li.r{{outline:2px solid var(--a)}}</style></head><body><main><h1>Combinaciones de palabras que se repiten en el Voynich</h1>
<p>Las palabras están en EVA, el alfabeto que transcribe los signos a letras: no es una lectura ni una traducción. «f58r» es la hoja 58, cara delantera (r); «v» es la cara de atrás.</p>
<p>«Por azar» es cuántas veces saldría de media cada combinación si se barajan las palabras dentro de su página. Las páginas con borde contienen la combinación más de una vez.</p>
<p><a href="#c3">3 palabras</a> · <a href="#c2">2 palabras</a> · <a href="#c4">4 palabras</a></p><input id="q" type="search" placeholder="Buscar palabra o página (f58r)" aria-label="Buscar palabra o página">
{"".join(sec)}<p>Fuente: transcripción ZL de Zandbergen y Landini, versión 3b. Los espacios dudosos cuentan como espacio. Una combinación puede pasar de línea, pero no de párrafo. No se cuentan las que tienen algún signo ilegible ni las que se solapan.</p></main>
<script>q.oninput=()=>{{const s=q.value.trim().toLowerCase();document.querySelectorAll('.r tbody tr').forEach(t=>{{t.hidden=!!s&&!t.dataset.w.includes(s)&&![...t.querySelectorAll('li b')].some(b=>b.textContent.startsWith(s))}})}}</script></body></html>""")
    (ROOT / "results/frases.md").write_text("\n".join(o) + "\n"); print("\n".join(o))
