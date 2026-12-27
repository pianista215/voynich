"""E114: ¿por qué no salen palabras LARGAS en los descifrados? (pregunta del usuario 2026-12-27)

Para cada texto descifrado guardado en la DB (pruebas reales y sus controles markov1/wshuf), palabras DISTINTAS del vocabulario completo de la
lengua (corpus de entrenamiento, ≥ 2 apariciones) de 6, 7 y 8+ letras que aparecen como subcadena, por cada 1000 letras.
Referencias de la misma longitud: texto real no visto de la lengua (sin espacios) y galimatías de orden 3 (cadena de Markov de letras con
las probabilidades de 4-gramas de la lengua: lo mejor que puede fabricar un optimizador que solo mira cuadrigramas).
Uso: .venv/bin/python scripts/analisis/palabras_largas.py → results/palabras_largas.json
"""
import json, sqlite3, sys
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ))
LANGS = ["la", "it", "osp_xv", "ca", "fr", "gmh", "enm", "la_rit"]
rng = np.random.default_rng(114)

def lexico(lang):
    w = (RAIZ / f"data/lang/{lang}/corpus.txt").read_text().split()
    n = int(len(w) * 0.9)
    c = Counter(w[:n])
    lex = {L: {x for x, k in c.items() if k >= 2 and len(x) == L} for L in range(6, 13)}
    return lex, "".join(w[n:])

def cuenta(t, lex):
    out = {}
    for L in range(6, 13):
        s = lex[L]
        out[L] = len({t[i:i + L] for i in range(len(t) - L + 1)} & s)
    return out

def markov3(texto, n):
    nxt = defaultdict(Counter)
    for i in range(len(texto) - 3):
        nxt[texto[i:i + 3]][texto[i + 3]] += 1
    i = rng.integers(len(texto) - 3); s = list(texto[i:i + 3])
    while len(s) < n:
        c = nxt.get("".join(s[-3:]))
        if not c:
            j = rng.integers(len(texto) - 3); s += list(texto[j:j + 3]); continue
        ks, vs = zip(*c.items()); vs = np.array(vs, float)
        s.append(ks[rng.choice(len(ks), p=vs / vs.sum())])
    return "".join(s[:n])

c = sqlite3.connect("file:state/search.db?mode=ro", uri=True)
res = {}
for lang in LANGS:
    lex, test = lexico(lang)
    filas = c.execute("""select j.control, r.plaintext from results r join jobs j on j.id = r.job_id
                         where j.lang = ? and r.plaintext is not null and length(r.plaintext) >= 1000""", (lang,)).fetchall()
    por = defaultdict(list)
    for ctl, pt in filas:
        g = "real" if ctl == "real" else ("markov" if ctl.startswith("markov") else ("wshuf" if ctl.startswith("wshuf") else ctl))
        por[g].append(pt)
    r = {}
    for g, pts in por.items():
        if len(pts) > 3000:
            pts = [pts[i] for i in rng.choice(len(pts), 3000, replace=False)]
        tot = defaultdict(float); letras = 0
        for pt in pts:
            pt = "".join(ch for ch in pt if ch.isalpha())
            k = cuenta(pt, lex)
            for L, v in k.items(): tot[L] += v
            letras += len(pt)
        r[g] = dict(textos=len(pts), por_1000={L: round(1000 * v / letras, 3) for L, v in tot.items()},
                    ge7=round(1000 * sum(v for L, v in tot.items() if L >= 7) / letras, 3))
    # referencias: trozos de 2000 letras
    for nom, gen in (("lengua_real", lambda: (lambda i: test[i:i + 2000])(rng.integers(len(test) - 2000))),
                     ("galimatias_4gramas", lambda: markov3(test, 2000))):
        tot = defaultdict(float)
        for _ in range(60):
            for L, v in cuenta(gen(), lex).items(): tot[L] += v
        r[nom] = dict(textos=60, por_1000={L: round(1000 * v / (60 * 2000), 3) for L, v in tot.items()},
                      ge7=round(1000 * sum(v for L, v in tot.items() if L >= 7) / (60 * 2000), 3))
    res[lang] = r
    print(lang, " | ".join(f"{g}: 6→{v['por_1000'][6]:.2f} 7+→{v['ge7']:.2f} (n={v['textos']})" for g, v in r.items()), flush=True)
(RAIZ / "results/palabras_largas.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
