"""E128l · ¿La clave de «okodar = W» CRECE mejor que la de un señuelo? (usuario 2026-12-30: no descartar una pista solo porque se apoye
en pocas palabras muy repetidas; las mejores candidatas de E128k pasan a una prueba con TODO el texto).

Para cada candidata (lengua, palabra, familia, sentido) de E128k: la clave de okodar que mejor lee el manuscrito (okodar_primero.puntua) se
CONGELA en el solver homofónico de E70 (voynich/frase.py: crece) y este completa el resto de glifos sobre el texto entero (troceo glifo a
glifo; los glifos que la clave manda a nulo se quitan del texto). Ganancia = puntuación con la clave congelada − puntuación del solver libre
sobre el mismo texto. Se compara con NDEC señuelos: palabras de la misma lengua y longitud que también encajan en okodar con esa familia y
que leen el manuscrito IGUAL O MEJOR que la candidata (las de más tokens leídos entre 200 al azar), crecidas igual. Así no cuenta la
repetición de or/ar/dar (ya la tienen los señuelos): cuenta si el RESTO de la clave sale mejor. p = (1 + señuelos con ganancia ≥) / (NDEC + 1).

Solo sustitución y abreviada (clave glifo → letra o nulo, lo que admite el solver). Verbosa/posicional (un glifo → 2 letras, clave por
posición) no caben en este solver: quedan fuera y se dice.

Uso:  nice -n 10 .venv/bin/python -u scripts/analisis/okodar_crece.py cp      # control positivo (italiano/latín cifrados, cuna conocida)
      nice -n 10 .venv/bin/python -u scripts/analisis/okodar_crece.py          # candidatas reales, con y sin letra alta
"""
import json
import os
import sys
import time
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/analisis"))
import okodar_primero as O  # noqa: E402
from voynich import frase as F, langmodel, pareja as p  # noqa: E402
from voynich.tokenize import tokenize  # noqa: E402

ITERS = int(os.environ.get("ITERS", 300_000))
NDEC = int(os.environ.get("NDEC", 20))
REST, THR = 4, 4
SEC = os.environ.get("SEC", "T")          # T = todo el manuscrito

# (lengua, palabra, familia, sentido): lo mejor de E128k en las familias que caben en el solver (p ≤ 0,05 en algún caso).
CANDS = [("it", "inicio", "sustitucion", "fwd"), ("vec", "inicio", "sustitucion", "fwd"), ("it", "inizio", "sustitucion", "fwd"),
         ("ca", "inici", "sustitucion", "rev"), ("osp_xv", "llaue", "sustitucion", "fwd"), ("osp_med", "llaue", "sustitucion", "fwd"),
         ("enm", "oon", "sustitucion", "fwd"), ("nl_xv", "een", "sustitucion", "fwd"), ("dum", "een", "sustitucion", "fwd"),
         ("gmh", "ein", "sustitucion", "fwd"), ("osp_xv", "uno", "sustitucion", "fwd"), ("osp_xv", "uno", "sustitucion", "rev"),
         ("it", "uno", "sustitucion", "rev"), ("gml", "ende", "sustitucion", "fwd"), ("nl_xv", "ende", "sustitucion", "rev"),
         ("enm", "last", "sustitucion", "rev"),
         ("la_rit", "initio", "abreviada", "rev"), ("la_rit", "initia", "abreviada", "rev"), ("la", "initium", "abreviada", "fwd"),
         ("la", "initio", "abreviada", "fwd"), ("la_rit", "initia", "abreviada", "fwd")]


def guard():
    return O.guard()


def lee(seq_words, key, n=30):
    """Primeras n palabras (listas de símbolos; -1 ilegible) leídas con la clave."""
    return " ".join("".join("?" if s < 0 else langmodel.ALPHABET[key[s]] for s in w) for w in seq_words[:n] if len(w))


def crecer(seq, cls, lm, fija, cache, ck, seed):
    if ck not in cache:
        cache[ck] = F.crece(seq, cls, lm, None, ITERS, REST, THR, seed)[0]
    sc, key = F.crece(seq, cls, lm, fija, ITERS, REST, THR, seed)
    return sc, sc - cache[ck], key


# ------------------------------------------------------------------ prueba real
def texto(d, quita):
    if quita:
        os.environ["VMS_SIN_MAYUS"] = "1"
    else:
        os.environ.pop("VMS_SIN_MAYUS", None)
    return p.build(p.voynich_lines(SEC), "esq:glyph", d)


def a_fija(Kt, idx):
    """Clave de okodar_primero (((glifo,), clase), letras) -> (fija {símbolo: letra}, símbolos nulos)."""
    fija, nul = {}, set()
    for (u, _c), s in Kt:
        sy = idx.get((0, u[0]))
        if sy is None:
            continue
        if s:
            fija[sy] = int(langmodel.to_ids(s)[0])
        else:
            nul.add(sy)
    return fija, frozenset(nul)


def quita_nulos(seq, ws, nul):
    if not nul:
        return seq, ws
    m = ~np.isin(seq, list(nul))
    return np.ascontiguousarray(seq[m]), [w[~np.isin(w, list(nul))] for w in ws]


def real():
    g = guard()
    out = ROOT / "results/okodar_crece.jsonl"
    hechos = {json.loads(x)["id"] for x in out.read_text().splitlines()} if out.exists() else set()
    lxs, lms = {}, {}
    for quita in (True, False):
        voc0 = O.vocab_voynich(quita)
        for d in ("fwd", "rev"):
            seq0, cls, vocab, ws0 = texto(d, quita)
            idx = {t: i for i, t in enumerate(vocab)}
            g0 = tuple(tokenize("okodar", "glyph"))
            gg = g0[::-1] if d == "rev" else g0
            vv = Counter({(v[::-1] if d == "rev" else v): c for v, c in voc0.items()})
            vv = Counter({v: c for v, c in vv.items() if set(v) <= set(gg)})
            cache = {}
            for lang, w, fam, se in CANDS:
                if se != d:
                    continue
                cid = f"{lang}/{w}/{fam}/{se}/{'quitada' if quita else 'puesta'}/{SEC}"
                if cid in hechos:
                    continue
                t = time.time()
                lx = lxs.setdefault(lang, O.lexico(lang)); lm = lms.setdefault(lang, p.lang_model(lang))
                tok, tip, Kt, ej = O.puntua(gg, w, fam, vv, lx)
                # señuelos: de 200 al azar que encajan, los NDEC que más tokens leen
                nl = [x for x in O.nulos_de(lx.pool, len(w), 7 + len(w), gg, fam) if x != w]
                sc_n = sorted(((O.puntua(gg, x, fam, vv, lx), x) for x in nl), key=lambda r: -r[0][0])[:NDEC]
                fila = []
                for nombre, (tk, _tp, K, _e) in [(w, (tok, tip, Kt, ej))] + [(x, r) for r, x in sc_n]:
                    fija, nul = a_fija(K, idx)
                    sq, wss = quita_nulos(seq0, ws0, nul)
                    sc, gan, key = crecer(sq, cls, lm, fija, cache, (lang, nul), 11)
                    fila.append(dict(w=nombre, tok=tk, sc=round(sc, 4), gan=round(gan, 4), leg=round(p.leg(sq, key, lm), 3),
                                     texto=lee(wss, key)))
                    g.after_launch(1.0, lambda: False)
                c, dec = fila[0], fila[1:]
                pv = (1 + sum(x["gan"] >= c["gan"] for x in dec)) / (len(dec) + 1)
                rec = dict(id=cid, lang=lang, w=w, fam=fam, se=se, quita=quita, tok=tok, p=round(pv, 3), cand=c, senuelos=dec,
                           tok_senuelos=[x["tok"] for x in dec], seg=round(time.time() - t))
                with out.open("a") as fh:
                    fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
                print(f"{cid:42s} tok {tok} (señ. {min(rec['tok_senuelos'])}-{max(rec['tok_senuelos'])}) gan {c['gan']:+.4f} "
                      f"(señ. mediana {np.median([x['gan'] for x in dec]):+.4f}, máx {max(x['gan'] for x in dec):+.4f}) p {pv:.3f} "
                      f"{rec['seg']}s | {c['texto'][:90]}", flush=True)


# ------------------------------------------------------------------ control positivo
def cp():
    """Texto real de la lengua (20 % final del corpus) cifrado con homófonos (F.cifra, NSYM símbolos), palabras con sus cortes. La cuna es
    la palabra cifrada de 5-6 símbolos más frecuente (como okodar); su clave verdadera se congela y se crece, frente a NDEC señuelos de la
    misma longitud que encajan en el patrón de la cuna y leen el texto cifrado igual o mejor. Recuperada si p ≤ 0,05."""
    g = guard()
    for lang in ("it", "la"):
        lx = O.lexico(lang); lm = p.lang_model(lang)
        wds = (ROOT / f"data/lang/{lang}/corpus.txt").read_text().split()
        for seed in (1, 2, 3):
            rng = np.random.default_rng(seed)
            i0 = int(len(wds) * .8) + int(rng.integers(0, 20000))
            pal = [x for x in wds[i0:i0 + 9000] if x]
            ids = [langmodel.to_ids(x) for x in pal]
            x = np.concatenate(ids).astype(int)
            seq, verdad = F.cifra(x, 32, rng)
            cuts = np.cumsum([0] + [len(c) for c in ids])
            ws = [seq[cuts[i]:cuts[i + 1]] for i in range(len(ids))]
            voc = Counter(tuple(int(s) for s in w) for w in ws)
            cls = np.zeros(32, np.int32)
            cuna = max((v for v in voc if 5 <= len(v) <= 6), key=lambda v: voc[v])
            plano = "".join(langmodel.ALPHABET[verdad[s]] for s in cuna)

            def lectura(key):
                return sum(c for v, c in voc.items() if v != cuna and set(v) <= set(key)
                           and "".join(langmodel.ALPHABET[key[s]] for s in v) in lx.lex)

            def encaja(wd):
                if len(wd) != len(cuna):
                    return None
                K = {}
                for s, l in zip(cuna, wd):
                    if K.setdefault(s, l) != l:
                        return None
                return {s: int(langmodel.to_ids(l)[0]) for s, l in K.items()}
            pool = [wd for wd in lx.pool if wd != plano and set(wd) <= set(langmodel.ALPHABET)]
            rng.shuffle(pool)
            nl = [(wd, encaja(wd)) for wd in pool]
            nl = [(wd, K) for wd, K in nl if K][:200]
            Kv = {s: int(verdad[s]) for s in cuna}
            tv = lectura(Kv)
            dec = sorted(((lectura(K), wd, K) for wd, K in nl), key=lambda r: -r[0])[:NDEC]
            cache = {}
            res = []
            for nombre, tk, K in [(plano, tv, Kv)] + [(wd, tk, K) for tk, wd, K in dec]:
                sc, gan, key = crecer(np.ascontiguousarray(seq, np.int32), cls, lm, K, cache, 0, 11)
                acierto = float((key[seq] == verdad[seq]).mean())
                res.append((nombre, tk, gan, acierto))
                g.after_launch(1.0, lambda: False)
            pv = (1 + sum(r[2] >= res[0][2] for r in res[1:])) / len(res)
            print(f"CP {lang} semilla {seed}: cuna {plano} ({voc[cuna]}×) lee {tv} tokens (señuelos {dec[-1][0]}-{dec[0][0]}) "
                  f"gan {res[0][2]:+.4f} acierto {res[0][3]:.2f} | señuelos gan mediana {np.median([r[2] for r in res[1:]]):+.4f} "
                  f"máx {max(r[2] for r in res[1:]):+.4f} | p {pv:.3f} {'RECUPERADA' if pv <= 0.05 else 'no'}", flush=True)


if __name__ == "__main__":
    cp() if sys.argv[1:] == ["cp"] else real()
