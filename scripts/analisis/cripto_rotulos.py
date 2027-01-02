"""E129b · Solucionador de CRIPTOGRAMAS (fuerza bruta con poda) para los esquemas de anillos de E129 sobre colecciones pequeñas de rótulos.

E129 (recocido) falló su control positivo: con 20 rótulos y ~30 símbolos el recocido no encuentra la clave verdadera (12 de 20 con la verdad a
20/20). Aquí, como un criptograma de periódico: se eligen palabras del DICCIONARIO rótulo a rótulo (el más largo primero), solo si son coherentes
con lo ya fijado, conservando los K mejores estados (haz). Objetivo = nº de rótulos que son palabra EXACTA del léxico (cuenta ≥ 2 en el corpus);
desempate por frecuencia. Homófonos permitidos (dos glifos pueden ser la misma letra); sin glifos nulos.

Esquemas (HORARIOS de anillos_rotulos): símbolo = (glifo, anillo). "libre": cada (glifo, anillo) es un símbolo propio. "facil": el anillo r
gira el alfabeto ORDENADO s_r pasos → la letra pide B[glifo] = letra − s_r; los giros van por FUERZA BRUTA (24 con dos anillos, 24² con tres).
TERMINACIÓN: el último glifo puede valer una de las 24 terminaciones de 2-3 letras más frecuentes de la lengua (símbolo ("T", glifo)).
Nulo: colecciones markov1 de rótulos con los mismos largos y variantes, resueltas IGUAL (misma libertad) → p. Control positivo: palabras del léxico
cifradas con el esquema.
"""
import itertools
import json
import os
import sys
import time
from collections import Counter, defaultdict
from multiprocessing import Pool
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/analisis"))
import anillos_rotulos as A  # noqa: E402
import okodar_primero as O  # noqa: E402

AL = A.AL
IDX = {c: i for i, c in enumerate(AL)}
K = int(os.environ.get("HAZ", "300"))
NNUL = int(os.environ.get("NNUL", "20"))


class Lengua:
    def __init__(self, lang):
        cnt = Counter((ROOT / f"data/lang/{lang}/corpus.txt").read_text().split())
        self.freq = {w: c for w, c in cnt.items() if c >= 2 and 2 <= len(w) <= 14 and all(ch in IDX for ch in w) and not A.ROMANO.match(w)}
        self.por_largo = defaultdict(list)
        for w in self.freq:
            self.por_largo[len(w)].append(w)
        fin = Counter()
        for w, c in cnt.items():
            for k in (2, 3):
                if len(w) > k + 1:
                    fin[w[-k:]] += c
        self.term = [x for x, _ in fin.most_common(24)]
        self.lf = {w: np.log(c) for w, c in self.freq.items()}


def candidatos(v, hf, w_i, libre, term, s, lg):
    """Palabras posibles para una variante de rótulo v (tupla de glifos) con giros s: lista de (palabra, asignación {símbolo: valor})."""
    n = len(v)
    out = []
    modos = [(False, n)] + ([(True, n - 1)] if term and n >= 2 else [])
    for con_t, m in modos:
        terms = lg.term if con_t else [""]
        for tt in terms:
            for w in lg.por_largo.get(m + len(tt), ()):
                if tt and not w.endswith(tt):
                    continue
                asg = {}
                ok = True
                for j in range(m):
                    g, r = v[j], hf(j, n, w_i)
                    if libre:
                        sym, val = (g, r), w[j]
                    else:
                        sym, val = g, (IDX[w[j]] - s[r]) % 24
                    if asg.setdefault(sym, val) != val:
                        ok = False
                        break
                if not ok:
                    continue
                if term:
                    ts = ("T", v[-1])
                    if asg.setdefault(ts, tt if con_t else "L") != (tt if con_t else "L"):
                        continue
                out.append((w, asg))
    return out


def resuelve(rot, horario, anillo, term, lg, s):
    """Haz sobre los rótulos. -> (nº exactas, lecturas, suma log-frecuencia)."""
    nr, hf = A.HORARIOS[horario]
    libre = anillo == "libre"
    cands = []
    for w_i, r in enumerate(rot):
        c = []
        for v in r:
            c += candidatos(v, hf, w_i, libre, term, s, lg)
        idx = defaultdict(set)
        for ci, (w, asg) in enumerate(c):
            for it in asg.items():
                idx[it].add(ci)
        syms = set.intersection(*[set(asg) for _, asg in c]) if c else set()      # símbolos que usan TODOS los candidatos
        cands.append((c, idx, syms))
    orden = sorted(range(len(rot)), key=lambda k: (len(cands[k][0]) == 0, len(cands[k][0])) if os.environ.get("ORDEN", "cand") == "cand" else (-max(len(v) for v in rot[k]), len(cands[k][0])))
    haz = [(0, 0.0, {}, {})]     # (aciertos, logfrec, clave, lecturas)
    for k in orden:
        c, idx, syms = cands[k]
        nuevo = []
        for hits, lfq, key, lec in haz:
            nuevo.append((hits, lfq, key, lec))                       # este rótulo no es palabra
            fijos = [(sym, key[sym]) for sym in syms if sym in key]
            if fijos:
                sets = sorted((idx.get(it, set()) for it in fijos), key=len)
                posibles = set(sets[0])
                for st in sets[1:]:
                    posibles &= st
                    if not posibles:
                        break
            else:
                posibles = range(len(c))
            for ci in posibles:
                w, asg = c[ci]
                if all(key.get(sy, vl) == vl for sy, vl in asg.items()):
                    k2 = dict(key); k2.update(asg)
                    l2 = dict(lec); l2[k] = w
                    nuevo.append((hits + 1, lfq + lg.lf[w], k2, l2))
        nuevo.sort(key=lambda x: (-x[0], -x[1]))
        vistos, haz = set(), []
        for x in nuevo:                                                # sin duplicados de lecturas
            h = tuple(sorted(x[3].items()))
            if h in vistos:
                continue
            vistos.add(h); haz.append(x)
            if len(haz) >= K:
                break
    hits, lfq, key, lec = haz[0]
    return hits, [lec.get(k, "") for k in range(len(rot))], lfq


def mejor(rot, horario, anillo, term, lg):
    nr, _ = A.HORARIOS[horario]
    if anillo == "libre" or nr == 1:
        giros = [(0,) * nr]
    else:
        giros = [(0, *c) for c in itertools.product(range(24), repeat=nr - 1)]
    best = (-1, None, None, None)
    for s in giros:
        h, lec, lfq = resuelve(rot, horario, anillo, term, lg, s)
        if (h, lfq) > (best[0], best[3] or -1):
            best = (h, list(s), lec, lfq)
    return best


_C = {}
def LG(lang):
    if lang not in _C:
        _C[lang] = Lengua(lang)
    return _C[lang]


def t_real(arg):
    lang, colname, quita, rev, (h, a, term), seed = arg
    O.guard()
    if h == "palabra_par" and not colname.startswith(("f67r2", "f7")):
        return None
    lg = LG(lang)
    rot = A.a_glifos(A.COLS()[colname], quita, rev)
    t0 = time.time()
    hits, s, lec, _ = mejor(rot, h, a, term, lg)
    mk = A.MK()
    nul = np.array([mejor(mk.coleccion(rot, np.random.default_rng(seed * 1000 + i)), h, a, term, lg)[0] for i in range(NNUL)])
    p = (1 + (nul >= hits).sum()) / (len(nul) + 1)
    return dict(lang=lang, col=colname, quita=quita, se="rev" if rev else "fwd", horario=h, anillo=a, term=term, exactas=hits, giros=s,
                lecturas=lec, nulo=round(float(nul.mean()), 2), desv=round(float(nul.std()), 2), nmax=int(nul.max()), p=round(float(p), 3),
                n=len(rot), seg=round(time.time() - t0))


def t_cp(arg):
    lang, (h, a, term), seed = arg
    O.guard()
    rng = np.random.default_rng(seed)
    lg = LG(lang)
    molde = A.a_glifos(A.COLS()["f67r2_rueda"], False, False)
    nr, hf = A.HORARIOS[h]
    pool = [w for w, c in lg.freq.items() if c >= 5 and len(w) >= 3]
    pal = []
    for r in molde:
        cc = [w for w in pool if len(w) == len(r[0])] or pool
        pal.append(str(cc[rng.integers(len(cc))]))
    simb = {}

    def glifo(key):
        if key not in simb:
            simb[key] = [f"g{len(simb)}_{j}" for j in range(1 + (rng.random() < 0.3))]
        return simb[key][rng.integers(len(simb[key]))]
    s = [0] + [int(x) for x in rng.integers(1, 24, nr - 1)]
    rot = []
    for w_i, w in enumerate(pal):
        ws, tfin = w, None
        if term:
            for x in lg.term:
                if ws.endswith(x) and len(ws) > len(x) + 1:
                    tfin, ws = x, ws[:-len(x)]
                    break
        n = len(ws) + (1 if tfin else 0)
        g = [glifo((hf(j, n, w_i), L) if a == "libre" else (0, AL[(IDX[L] - s[hf(j, n, w_i)]) % 24])) for j, L in enumerate(ws)]
        if tfin:
            g.append(glifo(("T", tfin)))
        rot.append([tuple(g)])
    t0 = time.time()
    hits, s2, lec, _ = mejor(rot, h, a, term, lg)
    mk = A.MK()
    nul = np.array([mejor(mk.coleccion(molde, np.random.default_rng(seed * 1000 + i)), h, a, term, lg)[0] for i in range(NNUL)])
    p = (1 + (nul >= hits).sum()) / (len(nul) + 1)
    bien = sum(x == y for x, y in zip(pal, lec))
    return f"CP {lang} {h}/{a}{'+term' if term else ''} semilla {seed}: {hits} de {len(rot)} exactas, {bien} las verdaderas (nulos {nul.mean():.1f} ± " \
           f"{nul.std():.1f}, máx {nul.max()}) p {p:.3f} {'RECUPERADO' if p <= 0.05 else 'no'} · giros {s} → {s2} · {time.time() - t0:.0f}s | " \
           f"{' '.join(pal[:6])} -> {' '.join(lec[:6])}"


def resumen():
    JL = ROOT / f"results/cripto_rotulos{os.environ.get('TAG', '')}.jsonl"
    res = [json.loads(x) for x in open(JL)]
    res.sort(key=lambda r: (r["p"], -r["exactas"]))
    o = ["# E129 · Anillos por pares/impares y por posición: criptograma sobre rótulos (ideas del usuario 2027-01-01)", "",
         "Solucionador de criptogramas con poda (haz de 300, el rótulo con menos candidatos primero): nº de rótulos que son palabra EXACTA del léxico, "
         "frente a colecciones markov1 con los mismos largos resueltas igual. Control positivo (f67r2, la): sustitución simple y anillos fáciles "
         "recuperan 17-20/20; anillos libres a medias; con TERMINACIÓN inventa lecturas (13-15 'palabras', 0-2 verdaderas): ahí no cuenta como señal.", "",
         f"{len(res)} pruebas; p ≤ 0,05 en {sum(r['p'] <= 0.05 for r in res)} (por azar ≈ {0.05 * len(res):.1f}); p ≤ 0,01 en "
         f"{sum(r['p'] <= 0.01 for r in res)} (≈ {0.01 * len(res):.1f}).", "",
         "| colección | lengua | letra alta | sentido | horario | anillo | term. | exactas | nulos | máx nulo | p | giros | lecturas |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in res:
        o.append(f"| {r['col']} | {r['lang']} | {'quitada' if r['quita'] else 'puesta'} | {r['se']} | {r['horario']} | {r['anillo']} | {'sí' if r['term'] else ''} | "
                 f"{r['exactas']}/{r['n']} | {r['nulo']} ± {r['desv']} | {r['nmax']} | {r['p']:.3f} | {r['giros']} | {' '.join(x or '·' for x in r['lecturas'])} |")
    (ROOT / f"results/cripto_rotulos{os.environ.get('TAG', '')}.md").write_text("\n".join(o) + "\n")


def main():
    modo = sys.argv[1] if len(sys.argv) > 1 else "real"
    if modo == "resumen":
        return resumen()
    langs = os.environ.get("LANGS", "la,la_rit,it,osp_xv,vec,ca,osp_med").split(",")
    npr = int(os.environ.get("NPROC", "2"))
    sel = os.environ.get("ESQ")
    esq = [e for e in A.esquemas() if not sel or f"{e[0]}/{e[1]}/{int(e[2])}" in sel.split(",")]
    if modo == "cp":
        tareas = [(l, e, s) for l in langs for e in esq for s in range(1, 1 + int(os.environ.get("SEM", "2")))]
        with Pool(npr) as pool:
            for r in pool.imap_unordered(t_cp, tareas):
                print(r, flush=True)
        return
    cols = os.environ.get("COLS", "f67r2_rueda").split(",")
    JL = ROOT / f"results/cripto_rotulos{os.environ.get('TAG', '')}.jsonl"
    hechos = set()
    if JL.exists():
        for x in open(JL):
            r = json.loads(x)
            hechos.add((r["lang"], r["col"], r["quita"], r["se"], r["horario"], r["anillo"], r["term"]))
    tareas = [(l, c, q, rv, e, 7 + i) for i, (l, c, q, rv, e) in enumerate(
        (l, c, q, rv, e) for c in cols for l in langs for q in (False, True) for rv in (False, True) for e in esq)
        if (l, c, q, "rev" if rv else "fwd", *e) not in hechos]
    # más cortos primero (usuario): sin terminación antes que con ella; sustitución simple y "libre" antes que los giros por fuerza bruta
    tareas.sort(key=lambda t: (t[4][2], t[4][1] == "facil" and A.HORARIOS[t[4][0]][0] > 1))
    print(f"{len(hechos)} hechos, {len(tareas)} por hacer", flush=True)
    with Pool(npr) as pool:
        for r in pool.imap_unordered(t_real, tareas):
            if not r:
                continue
            with open(JL, "a") as f:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
            resumen()
            print(f"{r['lang']:7s} {r['col']:12s} {'sin' if r['quita'] else 'con'} {r['se']} {r['horario']:11s} {r['anillo']:5s} {'term' if r['term'] else '    '}: "
                  f"{r['exactas']}/{r['n']} (nulos {r['nulo']} ± {r['desv']}, máx {r['nmax']}) p {r['p']:.3f} giros {r['giros']} {r['seg']}s | "
                  f"{' '.join(x or '·' for x in r['lecturas'])}", flush=True)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "uno":       # uno <lang> <horario> <anillo> <term 0/1> [cp]
        lg = Lengua(sys.argv[2])
        rot = A.a_glifos(A.colecciones()["f67r2_rueda"], False, False)
        t0 = time.time()
        print(mejor(rot, sys.argv[3], sys.argv[4], sys.argv[5] == "1", lg)[:3], f"{time.time() - t0:.1f}s")
        t0 = time.time()
        print(mejor(A.Markov().coleccion(rot, np.random.default_rng(5)), sys.argv[3], sys.argv[4], sys.argv[5] == "1", lg)[:3], f"nulo {time.time() - t0:.1f}s")
        if len(sys.argv) > 6:
            print(t_cp((sys.argv[2], (sys.argv[3], sys.argv[4], sys.argv[5] == "1"), 1)))
    else:
        main()
