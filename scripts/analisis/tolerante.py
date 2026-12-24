"""Recuento TOLERANTE de palabras sobre todos los resultados guardados (decisión 17, usuario 2026-12-24: la transcripción puede tener errores;
"podemos estar leyendo homlre en lugar de hombre"). Para cada descifrado de results.plaintext cuenta las palabras DISTINTAS de un diccionario
de la lengua (5-9 letras) que aparecen exactas o a UNA sustitución (Hamming 1), y compara cada configuración real con sus controles
(mismo jkey salvo el campo de control). Un glifo mal leído da una letra cambiada en el descifrado: el recuento exacto lo perdería.

Diccionario: palabras del 90 % inicial del corpus (sin el 10 % de prueba) con frecuencia >= 2, las 4000 más frecuentes por longitud 5-9,
más las palabras clave de languages.yaml de >= 5 letras. Calibración: 2000 letras de texto real no visto (10 % final) y su sustituto markov1
de letras, por lengua. Vectorizado: cada palabra -> claves enteras en base 25 con un comodín (24) en cada posición.
-> results/tolerante.md, results/tolerante.csv.   Uso: .venv/bin/python scripts/analisis/tolerante.py [--limite N]"""
import argparse
import csv
import sqlite3
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT))
from voynich import langmodel, scoring  # noqa: E402

LMIN, LMAX, WILD = 5, 9, 24
POW = 25 ** np.arange(LMAX, dtype=np.int64)
ap = argparse.ArgumentParser(); ap.add_argument("--limite", type=int, default=0); ap.add_argument("--db", default=str(ROOT / "state/search.db"))


def ids_de(s: str) -> np.ndarray:
    """Letras -> 0..23; cualquier otro carácter (espacio, nulo ·, '?') -> 24 = corte: ninguna ventana lo cruza."""
    return np.fromiter((langmodel.A2I.get(c, WILD) for c in s), dtype=np.int64, count=len(s))


class Dic:
    def __init__(self, lang: str):
        corpus = (ROOT / "data/lang" / lang / "corpus.txt").read_text().split()
        train = corpus[: int(len(corpus) * 0.9)]
        ok = lambda w: LMIN <= len(w) <= LMAX and all(c in langmodel.A2I for c in w)  # noqa: E731
        C = Counter(w for w in train if ok(w))
        words = set()
        for L in range(LMIN, LMAX + 1):
            words |= {w for w, c in sorted(((w, c) for w, c in C.items() if len(w) == L and c >= 2), key=lambda x: -x[1])[:4000]}
        words |= {w for w in scoring.load_words(lang) if ok(w)}
        self.words = sorted(words); self.n = len(self.words)
        self.ex, self.wi = {}, {}
        for L in range(LMIN, LMAX + 1):
            W = [(i, w) for i, w in enumerate(self.words) if len(w) == L]
            if not W:
                continue
            M = np.array([[langmodel.A2I[c] for c in w] for _, w in W], np.int64); I = np.array([i for i, _ in W])
            k = M @ POW[:L]; o = np.argsort(k, kind="stable"); self.ex[L] = (k[o], I[o])
            kw = np.concatenate([k + (WILD - M[:, j]) * POW[j] for j in range(L)]); Iw = np.tile(I, L)
            o = np.argsort(kw, kind="stable"); self.wi[L] = (kw[o], Iw[o])

    @staticmethod
    def _busca(keys, tabla):
        """Todas las palabras cuya clave coincide (un patrón con comodín puede encajar con varias palabras)."""
        K, I = tabla; lo = np.searchsorted(K, keys, "left"); n = np.searchsorted(K, keys, "right") - lo
        lo, n = lo[n > 0], n[n > 0]
        if not len(n):
            return I[:0]
        return I[np.repeat(lo, n) + np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n)]

    def cuenta(self, s: str):
        """-> (exactas >= 5, tolerantes >= 5, tolerantes >= 6): palabras distintas del diccionario."""
        x = ids_de(s); ex, tol5, tol6 = set(), set(), set()
        for L in range(LMIN, LMAX + 1):
            if L not in self.ex or len(x) < L:
                continue
            V = np.lib.stride_tricks.sliding_window_view(x, L); V = V[(V < WILD).all(1)]
            if not len(V):
                continue
            k = V @ POW[:L]; e = set(self._busca(k, self.ex[L]).tolist()); ex |= e; t = set(e)
            for j in range(L):
                t |= set(self._busca(k + (WILD - V[:, j]) * POW[j], self.wi[L]).tolist())
            tol5 |= t
            if L >= 6:
                tol6 |= t
        return len(ex), len(tol5), len(tol6)


def markov_letras(x: np.ndarray, rng) -> np.ndarray:
    nxt = defaultdict(list)
    for p, q in zip(x[:-1], x[1:]):
        nxt[p].append(q)
    out = [x[0]]
    for _ in range(len(x) - 1):
        o = nxt.get(out[-1]) or [x[0]]; out.append(o[rng.integers(len(o))])
    return np.array(out)


def calibra(lang: str, D: Dic, n=5):
    """Texto real no visto (2000 letras) frente a su sustituto markov1 de letras: lo que da una solución verdadera vs galimatías local."""
    corpus = (ROOT / "data/lang" / lang / "corpus.txt").read_text().split(); hold = "".join(w for w in corpus[int(len(corpus) * 0.9):] if all(c in langmodel.A2I for c in w))
    rng = np.random.default_rng(7); R, M = [], []
    for _ in range(n):
        st = int(rng.integers(0, max(1, len(hold) - 2000))); t = hold[st:st + 2000]; R.append(D.cuenta(t))
        mk = markov_letras(np.array([langmodel.A2I[c] for c in t]), rng); M.append(D.cuenta("".join(langmodel.ALPHABET[i] for i in mk)))
    return np.mean(R, 0), np.mean(M, 0)


def main():
    a = ap.parse_args()
    t0 = time.time()
    con = sqlite3.connect(f"file:{a.db}?mode=ro", uri=True, timeout=120)
    rows = con.execute("select j.id, j.jkey, j.campaign, j.lang, j.control, r.legibility, r.word_z, r.plaintext from jobs j join results r on r.job_id=j.id "
                       "where r.plaintext is not null" + (f" limit {a.limite}" if a.limite else "")).fetchall()
    con.close()
    print(f"{len(rows)} resultados leídos en {time.time()-t0:.0f}s", flush=True)
    dics, cal, M = {}, {}, {}
    for n_, (jid, jkey, camp, lang, ctrl, leg, wz, pt) in enumerate(rows):
        if lang not in dics:
            if not (ROOT / "data/lang" / lang / "corpus.txt").exists():
                continue
            dics[lang] = Dic(lang); cal[lang] = calibra(lang, dics[lang])
        M[jid] = (jkey, camp, lang, ctrl, leg, wz, *dics[lang].cuenta(pt))
        if n_ % 10000 == 0:
            print(f"  {n_} ({time.time()-t0:.0f}s)", flush=True)

    G = defaultdict(lambda: {"real": None, "ctrl": []})
    for jid, (jkey, camp, lang, ctrl, leg, wz, ex, t5, t6) in M.items():
        f = jkey.split("|"); g = "|".join(f[:8] + ["*"] + f[9:]) if len(f) > 8 else jkey
        rec = (jid, leg or 0.0, wz or 0.0, ex, t5, t6)
        if ctrl == "real":
            G[g]["real"] = rec
        else:
            G[g]["ctrl"].append(rec)
    F = []
    for g, d in G.items():
        if not d["real"] or not d["ctrl"]:
            continue
        r, C = d["real"], d["ctrl"]; camp, lang = g.split("|")[0], g.split("|")[5]
        mx = lambda i: max(c[i] for c in C)  # noqa: E731
        F.append(dict(grupo=g, campana=camp, lang=lang, job=r[0], leg=round(r[1], 3), dleg=round(r[1] - mx(1), 3), word_z=round(r[2], 2),
                      ex5=r[3], ex5_ctrl=mx(3), tol5=r[4], tol5_ctrl=mx(4), tol6=r[5], tol6_ctrl=mx(5),
                      dex5=r[3] - mx(3), dtol5=r[4] - mx(4), dtol6=r[5] - mx(5),
                      frac=round((r[5] - mx(5)) / max(1.0, cal[lang][0][2] - cal[lang][1][2]), 3)))  # fracción del salto texto real − markov
    with (ROOT / "results/tolerante.csv").open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(F[0])); w.writeheader(); w.writerows(sorted(F, key=lambda x: -x["dtol6"]))

    o = ["# Recuento tolerante de palabras (decisión 17: un glifo mal leído = una letra cambiada)", "",
         f"- Resultados repuntuados: **{len(M)}**; configuraciones con real y controles: **{len(F)}**. Tiempo {time.time()-t0:.0f} s.",
         "- `exactas` = palabras distintas del diccionario (5-9 letras) presentes tal cual; `tol5`/`tol6` = exactas o a UNA letra de distancia (≥ 5 / ≥ 6 letras).",
         "- Margen = real − el MEJOR de sus controles. Los resultados KL2 en repetición no están (se repuntúan al acabar).", "",
         "## Calibración: 2000 letras de texto real no visto frente a su sustituto markov1 de letras", "",
         "| lengua | palabras dicc. | real ex5 | real tol5 | real tol6 | markov ex5 | markov tol5 | markov tol6 |", "|---|---|---|---|---|---|---|---|"]
    for lang, (R, Mk) in sorted(cal.items()):
        o.append(f"| {lang} | {dics[lang].n} | {R[0]:.0f} | {R[1]:.0f} | {R[2]:.0f} | {Mk[0]:.0f} | {Mk[1]:.0f} | {Mk[2]:.0f} |")
    o += ["", "## Mejores márgenes tolerantes (≥ 6 letras), por fracción del salto texto real − markov de su lengua (1 = como un texto real)", "",
          "| job | campaña | lengua | grupo | leg | Δleg | ex5 (ctrl) | tol6 (ctrl) | Δtol6 | fracción | Δex5 |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for x in sorted(F, key=lambda x: -x["frac"])[:30]:
        o.append(f"| {x['job']} | {x['campana']} | {x['lang']} | `{'|'.join(x['grupo'].split('|')[1:5])}` | {x['leg']} | {x['dleg']:+} | {x['ex5']} ({x['ex5_ctrl']}) | {x['tol6']} ({x['tol6_ctrl']}) | {x['dtol6']:+} | {x['frac']:.2f} | {x['dex5']:+} |")
    o += ["", "## Rescatados por la tolerancia (margen exacto ≤ 0 pero tolerante ≥ 6 letras > 0), los 20 mayores", "",
          "| job | campaña | lengua | grupo | Δleg | Δex5 | Δtol6 |", "|---|---|---|---|---|---|---|"]
    for x in sorted((x for x in F if x["dex5"] <= 0 and x["dtol6"] > 0), key=lambda x: -x["dtol6"])[:20]:
        o.append(f"| {x['job']} | {x['campana']} | {x['lang']} | `{'|'.join(x['grupo'].split('|')[1:5])}` | {x['dleg']:+} | {x['dex5']:+} | {x['dtol6']:+} |")
    o += ["", "## Por campaña: márgenes tolerantes (≥ 6 letras)", "", "| campaña | configs | Δtol6 medio | Δtol6 máx | fracción máx | % con Δtol6 > 0 |", "|---|---|---|---|---|---|"]
    for camp in sorted({x["campana"] for x in F}):
        v = np.array([x["dtol6"] for x in F if x["campana"] == camp])
        o.append(f"| {camp} | {len(v)} | {v.mean():+.2f} | {v.max():+d} | {max(x['frac'] for x in F if x['campana'] == camp):.2f} | {100*(v>0).mean():.0f} % |")
    (ROOT / "results/tolerante.md").write_text("\n".join(o) + "\n")
    print("\n".join(o[:40]))


if __name__ == "__main__":
    main()
