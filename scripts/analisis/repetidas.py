"""Página con las 30 palabras más frecuentes del manuscrito y las que aparecen repetidas seguidas (y dónde) -> results/palabras_repetidas.html
Los espacios dudosos (,) cuentan como espacio. Una racha puede pasar de una línea a la siguiente solo dentro del mismo párrafo; en etiquetas y
textos circulares, solo dentro del mismo elemento. Una palabra con un signo ilegible (?) no se cuenta y corta la racha."""
import html
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT))
from voynich import ivtff  # noqa: E402
from voynich.limpia import RAW  # noqa: E402

bloques, folios = [], []                       # bloque = [(palabra, folio, línea)]
for raw in open(RAW, encoding="latin-1"):
    m = ivtff.LINE_RE.match(raw.rstrip("\n"))
    if not m:
        continue
    fo, n, code = m.group(1), m.group(2), m.group(3)
    if fo not in folios:
        folios.append(fo)
    ws = [(w, fo, int(n)) for w in re.split("[.,]", ivtff.clean_line(m.group(4))) if w]
    parr = len(code) > 1 and code[1] == "P"
    sigue = parr and bloques and bloques[-1][0] == (fo, "P") and "<%>" not in m.group(4)
    if not sigue:
        bloques.append([(fo, "P" if parr else "otro"), []])
    bloques[-1][1].extend(ws)
C = Counter(w for _, b in bloques for w, _, _ in b if "?" not in w); total = sum(C.values())
pag = defaultdict(set); R = defaultdict(list)
for _, b in bloques:
    i = 0
    for w, f, _ in b:
        if "?" not in w: pag[w].add(f)
    while i < len(b):
        j = i
        while j + 1 < len(b) and b[j + 1][0] == b[i][0]: j += 1
        if j > i and "?" not in b[i][0]:
            R[b[i][0]].append((b[i][1], b[i][2], b[j][2], j - i + 1))
        i = j + 1
pal = sorted(R, key=lambda w: (-len(R[w]), -max(x[3] for x in R[w]), -C[w], w)); top = C.most_common(30); rachas = [x for v in R.values() for x in v]
mil = lambda n: f"{n:,}".replace(",", ".")  # noqa: E731
e = html.escape
t1 = "".join(f'<tr><td class="n">{i}</td><td class="w">{e(w)}</td><td class="n">{mil(c)}</td><td class="n">{100*c/total:.1f} %'.replace(".", ",") .replace(f"{mil(c)}".replace(".", ","), mil(c))
             + f'</td><td class="n">{len(pag[w])}</td><td class="b"><i style="width:{100*c/top[0][1]:.0f}%"></i></td></tr>' for i, (w, c) in enumerate(top, 1))
def sitio(f, a, b, n):
    return f'<li class="r{min(n, 4)}"><b>{f}</b> <span>{"línea " + str(a) if a == b else f"líneas {a}-{b}"}</span> <strong>{n} veces</strong></li>'
t2 = "".join(f'<tr data-w="{e(w)}"><td class="w">{e(w)}</td><td class="n">{len(R[w])}</td><td class="n">{max(x[3] for x in R[w])}</td><td><ul>{"".join(sitio(*x) for x in R[w])}</ul></td></tr>' for w in pal)
H = f"""<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Palabras repetidas del Voynich</title><style>
:root{{color-scheme:light dark;--f:#fbfaf7;--t:#23211d;--s:#6b665c;--l:#ddd8cc;--a:#2f6b5e;--c:#eeebe2}}
@media(prefers-color-scheme:dark){{:root{{--f:#1b1a18;--t:#ece8df;--s:#a49e91;--l:#3a3832;--a:#7cc0af;--c:#282622}}}}
body{{margin:0;background:var(--f);color:var(--t);font:16px/1.5 system-ui,sans-serif}}main{{max-width:1000px;margin:auto;padding:2rem 1rem 4rem}}
h1{{font-size:1.8rem;margin:0 0 .5rem}}h2{{margin:2.5rem 0 .5rem;font-size:1.3rem}}p{{color:var(--s);max-width:70ch;margin:.4rem 0}}
table{{border-collapse:collapse;width:100%;margin-top:1rem}}th{{text-align:left;font-size:.85rem;color:var(--s);font-weight:600}}th,td{{padding:.4rem .6rem;border-bottom:1px solid var(--l);vertical-align:top}}
.n{{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}}.w{{font-family:ui-monospace,monospace;font-weight:600}}.b{{width:30%}}.b i{{display:block;height:.7rem;margin-top:.45rem;background:var(--a);border-radius:2px}}
ul{{list-style:none;margin:0;padding:0;display:flex;flex-wrap:wrap;gap:.35rem}}li{{background:var(--c);border-radius:4px;padding:.1rem .5rem;font-size:.88rem}}li span{{color:var(--s)}}.r3,.r4{{outline:2px solid var(--a)}}
input{{font:inherit;padding:.45rem .7rem;border:1px solid var(--l);border-radius:4px;background:var(--c);color:var(--t);width:min(100%,22rem);margin-top:.8rem;box-sizing:border-box}}.x{{overflow-x:auto}}
</style></head><body><main><h1>Palabras repetidas del manuscrito Voynich</h1>
<p>{mil(total)} palabras legibles, {mil(len(C))} distintas, en {len(folios)} páginas. Están escritas en EVA, el alfabeto que transcribe los signos a letras: no es una lectura ni una traducción.</p>
<p>«f58r» es la hoja 58, cara delantera (r); «v» es la cara de atrás.</p>
<h2>Las 30 palabras más frecuentes</h2><div class="x"><table><thead><tr><th class="n">N.º</th><th>Palabra</th><th class="n">Veces</th><th class="n">Del total</th><th class="n">Páginas</th><th></th></tr></thead><tbody>{t1}</tbody></table></div>
<h2>Palabras repetidas seguidas</h2><p>{len(pal)} palabras distintas aparecen dos o más veces seguidas, en {len(rachas)} sitios. Los sitios con 3 o más repeticiones llevan borde.</p>
<input id="q" type="search" placeholder="Buscar palabra o página (f58r)" aria-label="Buscar palabra o página"><div class="x"><table id="r"><thead><tr><th>Palabra</th><th class="n">Sitios</th><th class="n">Máximo seguidas</th><th>Dónde y cuántas veces</th></tr></thead><tbody>{t2}</tbody></table></div>
<p>Fuente: transcripción ZL de Zandbergen y Landini, versión 3b. Los espacios dudosos cuentan como espacio. Una repetición puede pasar de una línea a la siguiente solo dentro del mismo párrafo. Las palabras con algún signo ilegible no se cuentan.</p></main>
<script>q.oninput=()=>{{const s=q.value.trim().toLowerCase();document.querySelectorAll('#r tbody tr').forEach(t=>{{t.hidden=!!s&&!t.dataset.w.includes(s)&&![...t.querySelectorAll('li b')].some(b=>b.textContent.startsWith(s))}})}}</script></body></html>"""
(ROOT / "results/palabras_repetidas.html").write_text(H)
print(total, len(C), len(folios)); print(top); print(len(pal), "palabras,", len(rachas), "sitios", Counter(x[3] for x in rachas), "cruzan línea", sum(x[1] != x[2] for x in rachas))
for w in pal[:6]: print(w, R[w][:6])
print([(w, x) for w in pal for x in R[w] if x[3] > 2])
