"""¿Hay un glifo que funcione como ESPACIO?

Se ignoran los espacios del manuscrito, se toma un glifo candidato como separador y se
miden las "palabras" resultantes, comparándolas con las palabras reales de las 9 lenguas:

  len_media     longitud media (en glifos / letras)
  corta%        % de palabras de 1-3 símbolos (conjunciones, preposiciones, artículos)
  larga%        % de palabras de >= 10 símbolos (en lengua real son raras)
  rep%          % de palabras IGUALES a la anterior ("et et": casi nunca en lengua real)
  casi_rep%     % que difieren de la anterior en un solo símbolo (típico del Voynich)
  ttr           tipos/ocurrencias sobre las primeras 3000 palabras (variedad de vocabulario)
  top10%        % de ocurrencias que acaparan las 10 palabras más frecuentes
  dist_len      distancia (Jensen-Shannon) entre su distribución de longitudes y la media
                de las lenguas reales (0 = idéntica)

Opción: el separador puede ser un glifo "absorbido" (desaparece) o "visible" (también es
letra, como una vocal final) — aquí se prueba absorbido, que es la hipótesis del espacio.
"""
from __future__ import annotations

from collections import Counter
from pathlib import Path

import numpy as np

from .tokenize import tokenize

ROOT = Path(__file__).resolve().parent.parent
MAXL = 20


def _near(a, b) -> bool:
    if a == b or abs(len(a) - len(b)) > 1:
        return False
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b)) == 1
    s, l = (a, b) if len(a) < len(b) else (b, a)
    return any(l[:i] + l[i + 1:] == s for i in range(len(l)))


def word_stats(words: list) -> dict:
    words = [w for w in words if len(w) > 0]
    n = len(words)
    L = np.array([min(len(w), MAXL) for w in words])
    hist = np.bincount(L, minlength=MAXL + 1)[1:] / n
    rep = sum(1 for a, b in zip(words, words[1:]) if a == b) / max(1, n - 1)
    near = sum(1 for a, b in zip(words, words[1:]) if _near(a, b)) / max(1, n - 1)
    c = Counter(words)
    first = words[:3000]
    return {"n": n, "len_media": float(L.mean()), "corta": float((L <= 3).mean()),
            "larga": float((L >= 10).mean()), "rep": rep, "casi_rep": near,
            "ttr": len(set(first)) / max(1, len(first)),
            "top10": sum(v for _, v in c.most_common(10)) / n,
            "hist": hist, "top": [("".join(w) if not isinstance(w, str) else w, v)
                                  for w, v in c.most_common(12)]}


def _js(p, q) -> float:
    m = (p + q) / 2
    def kl(a, b):
        nz = a > 0
        return float((a[nz] * np.log2(a[nz] / b[nz])).sum())
    return 0.5 * kl(p, m) + 0.5 * kl(q, m)


def run(scheme: str = "glyph", section: str | None = None, min_freq: float = 0.01) -> str:
    import yaml
    from .search import pages
    P = pages()
    sel = [p for p in P.values() if section is None or p.currier == section]
    # texto continuo por página (los espacios originales se descartan)
    tok_pages, orig_words = [], []
    for p in sel:
        ws = [w.replace("?", "") for w in p.text_spaced.split()]
        ws = [w for w in ws if w]
        orig_words += [tuple(tokenize(w, scheme)) for w in ws]
        tok_pages.append(tokenize("".join(ws), scheme))
    allt = [t for tp in tok_pages for t in tp]
    freq = Counter(allt)
    N = len(allt)

    # referencia: lenguas reales (palabras con sus espacios de verdad)
    langs = list(yaml.safe_load((ROOT / "config" / "languages.yaml").read_text()))
    ref = {}
    for l in langs:
        f = ROOT / "data" / "lang" / l / "corpus.txt"
        if f.exists():
            ws = f.read_text().split()
            mid = len(ws) // 2
            ref[l] = word_stats(ws[mid:mid + 40000])
    ref_hist = np.mean([r["hist"] for r in ref.values()], axis=0)

    rows = []
    o = word_stats(orig_words)
    o["dist_len"] = _js(o["hist"], ref_hist)
    rows.append(("(espacios originales)", None, o))
    for g, c in freq.most_common():
        if c / N < min_freq:
            break
        segs = []
        for tp in tok_pages:
            cur = []
            for t in tp:
                if t == g:
                    if cur:
                        segs.append(tuple(cur))
                    cur = []
                else:
                    cur.append(t)
            if cur:
                segs.append(tuple(cur))
        st = word_stats(segs)
        st["dist_len"] = _js(st["hist"], ref_hist)
        rows.append((g, c / N, st))

    def fmt(name, f, s):
        fr = f"{f*100:4.1f}%" if f is not None else "   - "
        return (f"| {name:22} | {fr} | {s['len_media']:4.1f} | {s['corta']*100:5.1f} | "
                f"{s['larga']*100:5.1f} | {s['rep']*100:5.2f} | {s['casi_rep']*100:5.1f} | "
                f"{s['ttr']:.2f} | {s['top10']*100:5.1f} | {s['dist_len']:.3f} |")

    head = ("| separador | frec | len_media | corta% | larga% | rep% | casi_rep% | ttr | top10% | dist_len |\n"
            "|---|---|---|---|---|---|---|---|---|---|")
    out = [f"# ¿Qué glifo funciona como espacio? (tokenización `{scheme}`"
           f"{', Currier ' + section if section else ''}, {N} símbolos)", "",
           "## Lenguas reales (referencia, palabras con espacios de verdad)", "", head]
    for l, s in ref.items():
        s["dist_len"] = _js(s["hist"], ref_hist)
        out.append(fmt(l, None, s))
    out += ["", "## Voynich: cada glifo frecuente usado como separador (espacios originales ignorados)",
            "", head]
    for name, f, s in sorted(rows, key=lambda r: r[2]["dist_len"]):
        out.append(fmt(name, f, s))
    out += ["", "## Palabras más frecuentes con los mejores separadores", ""]
    for name, f, s in sorted(rows, key=lambda r: r[2]["dist_len"])[:6]:
        out.append(f"- **{name}**: " + ", ".join(f"{w}({v})" for w, v in s["top"]))
    return "\n".join(out) + "\n"


# ---------------------------------------------------------------- espacios que FALTAN
def _split_extra(words, g, mode):
    """mode 'sep': g parte la palabra y desaparece. 'clitic': g inicial/final se separa
    como palabra propia (conjunción pegada tipo 'e'/'y'/'et' abreviado)."""
    out = []
    for w in words:
        if mode == "sep":
            cur = []
            for t in w:
                if t == g:
                    if cur:
                        out.append(tuple(cur))
                    cur = []
                else:
                    cur.append(t)
            if cur:
                out.append(tuple(cur))
        else:
            w = list(w)
            pre, post = [], []
            if len(w) > 1 and w[0] == g:
                pre = [(g,)]; w = w[1:]
            if len(w) > 1 and w[-1] == g:
                post = [(g,)]; w = w[:-1]
            out += pre + [tuple(w)] + post
    return out


def _next_diversity(words, target) -> float:
    """Variedad de la palabra siguiente a `target` (tipos distintos / apariciones)."""
    nxt = [b for a, b in zip(words, words[1:]) if a == target]
    return len(set(nxt)) / max(1, len(nxt))


def run_extra(scheme: str = "glyph", min_freq: float = 0.01) -> str:
    import yaml
    from .search import pages
    words = []
    for p in pages().values():
        for w in p.text_spaced.split():
            w = w.replace("?", "")
            if w:
                words.append(tuple(tokenize(w, scheme)))
    N = sum(len(w) for w in words)
    freq = Counter(t for w in words for t in w)
    langs = list(yaml.safe_load((ROOT / "config" / "languages.yaml").read_text()))
    ref, fw = {}, {}
    for l in langs:
        f = ROOT / "data" / "lang" / l / "corpus.txt"
        if f.exists():
            ws = f.read_text().split()
            ws = ws[len(ws) // 2: len(ws) // 2 + 40000]
            ref[l] = word_stats(ws)
            c = Counter(ws)
            top1 = [(w, v) for w, v in c.most_common(40) if len(w) <= 2][:3]
            fw[l] = [(w, v / len(ws), _next_diversity(ws, w)) for w, v in top1]
    ref_hist = np.mean([r["hist"] for r in ref.values()], axis=0)
    base = word_stats(words)
    base["dist_len"] = _js(base["hist"], ref_hist)
    rows = []
    for g, c in freq.most_common():
        if c / N < min_freq:
            break
        for mode in ("sep", "clitic"):
            ws = _split_extra(words, g, mode)
            st = word_stats(ws)
            st["dist_len"] = _js(st["hist"], ref_hist)
            cnt = Counter(ws)
            st["solo"] = cnt[(g,)] / len(ws)
            st["div"] = _next_diversity(ws, (g,))
            rows.append((g, mode, c / N, st))

    def fmt(name, s, extra=""):
        return (f"| {name:28} | {s['len_media']:4.1f} | {s['corta']*100:5.1f} | {s['rep']*100:5.2f} | "
                f"{s['dist_len']:.3f} | {extra}")

    out = [f"# ¿Faltan espacios? Espacios originales + un glifo como separador extra (`{scheme}`)", "",
           "**sep**: el glifo parte palabras y desaparece. **clitic**: si va al principio o al final",
           "de una palabra se separa como palabra propia (conjunción pegada tipo 'e', 'y', 'et').", "",
           "| texto / variante | len_media | corta% | rep% | dist_len | palabra de 1 glifo: frec · variedad del siguiente |",
           "|---|---|---|---|---|---|"]
    for l, s in ref.items():
        s["dist_len"] = _js(s["hist"], ref_hist)
        fws = ", ".join(f"'{w}' {f*100:.1f}% · {d:.2f}" for w, f, d in fw[l])
        out.append(fmt(l, s, fws + " |"))
    out.append(fmt("Voynich (espacios originales)", base, " |"))
    for g, mode, f, s in sorted(rows, key=lambda r: r[3]["dist_len"]):
        sol = f"`{g}` {s['solo']*100:.1f}% · {s['div']:.2f} |" if mode == "clitic" else " |"
        out.append(fmt(f"+ `{g}` {mode} ({f*100:.1f}%)", s, sol))
    return "\n".join(out) + "\n"
