"""E130b · ¿Los rótulos de la rueda de f67r2 son PASOS DE UNA RECETA (verbos en imperativo)? (usuario 2027-01-02: "si fueran pasos de una receta o de
un ritual… tendrían que leerse en orden y por eso ponerse así"; "Adelante").

Cada rótulo se empareja con un verbo de receta DISTINTO de la lengua (uno a uno; con repeticiones colapsaba), con UNA clave común glifo → letra o nulo
y letras saltadas (alineamiento de E126b, `rotulos.alinea`), EM duro. Estadístico = coste final. Nulo: 100 vocabularios AL AZAR del corpus de la misma
lengua con los MISMOS largos que la lista de verbos (palabras con cuenta ≥ 5) → p = fracción que encaja igual o mejor: ¿encajan los VERBOS mejor que
palabras cualesquiera de su largo? El orden (desde s.air) se informa aparte: qué verbo sale en el 1.º rótulo (una receta empieza por "toma").
Anillos: interior (8, desde s.air; con la s suelta dentro o fuera: la s podría ser ℞ / artículo) y caras (12). Con y sin letra alta; glyph y eva.
Control positivo: 8/12 verbos al azar cifrados con clave verbosa (`rotulos.cifra`). Calibración: colecciones markov de rótulos (deberían dar p uniforme).
Uso: nice -n 10 .venv/bin/python scripts/analisis/receta_rueda.py cp | calib | real   -> results/receta_rueda*.md
"""
import json
import os
import sys
import time
import zlib
from collections import Counter, defaultdict
from math import log
from multiprocessing import Pool
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/analisis"))
import anillos_rotulos as A  # noqa: E402
import punto_rueda as PR  # noqa: E402
import rotulos as R  # noqa: E402
import rueda as RU  # noqa: E402
from voynich.langmodel import normalize_words  # noqa: E402

NNUL = int(os.environ.get("NNUL", "100"))
NPROC = int(os.environ.get("NPROC", "3"))

# Imperativos de recetario (médicas, de cocina, alquímicas) en grafía de la época. TOMA va primero en cada lengua (una receta empieza por "toma").
VERBOS = {
    "la": "recipe accipe sume tolle tere contere pista misce commisce coque decoque bulli cola exprime pone impone adde infunde funde laua ablue sicca "
          "destilla distilla sublima calcina solue dissolue congela fige serua reconde da bibe unge fac pulueriza cribra incide frange tunde macera "
          "digere putrefac fermenta claude sigilla accende proice",
    "it": "togli piglia prendi metti poni fa lascia bolli cuoci pesta trita mescola mischia distilla cola aggiungi laua secca tieni serba guarda macina "
          "scalda spremi infondi uersa taglia bagna ungi beui da friggi lessa stempera colla",
    "osp_xv": "toma tomad pon echa faz cueze muele mezcla buelue cuela laua seca guarda destila hierue dexa saca pica corta unta beue da calienta "
              "amassa esprime cierra tiene dexalo ponlo majalo cuezelo",
    "ca": "pren met posa fes cou bull pica mescla cola renta leua asseca guarda destilla trau lexa talla unta beu dona escalfa premsa",
    "fr": "pren prenez met mettez fay faites cuis boulir broye mesle coule laue seche garde distille oste laisse taille oing boy donne chauffe",
    "enm": "take tak do put lete seeth boile grynde bray medle streyne wassche drye kepe distille cast hewe smere drynke yeue hete presse",
    "gmh": "nim nimm tuo leg mache siude stoz mische sihe wasch derre behalt distillier giuz la snit salbe trinc gip wirm",
}
VERBOS = {k: list(dict.fromkeys(normalize_words(v))) for k, v in VERBOS.items()}


def _lp(cnt, alfa=0.3, nl=25):
    if cnt is None:
        return lambda g, x: -log(nl)
    tot = {g: sum(c.values()) for g, c in cnt.items()}
    return lambda g, x: log((cnt.get(g, {}).get(x, 0) + alfa) / (tot.get(g, 0) + alfa * nl))


def ajusta_libre(G, V, rng, iters=5, salto=4.0, reinicios=int(os.environ.get("REINICIOS", "4"))):
    """EM duro con emparejamiento UNO A UNO (húngaro): cada rótulo un verbo distinto (con repeticiones libres colapsaba en la palabra más corta:
    "sume sume sume…", y el control positivo fallaba). Arranque = emparejamiento al azar; mejor de varios reinicios. -> (coste, palabras)."""
    from scipy.optimize import linear_sum_assignment
    best = (1e18, None)
    for _ in range(reinicios):
        asig = list(rng.choice(len(V), len(G), replace=False))
        cnt = None
        for it in range(iters):
            nuevo = defaultdict(lambda: defaultdict(float))
            for g, k in zip(G, asig):
                for a, b in R.alinea(g, V[k], _lp(cnt), salto)[1]:
                    nuevo[a][b] += 1
            cnt = {g: dict(c) for g, c in nuevo.items()}
            lp = _lp(cnt)
            C = np.array([[R.alinea(g, w, lp, salto)[0] for w in V] for g in G])
            fil, col = linear_sum_assignment(C)
            nueva = [int(c) for _, c in sorted(zip(fil, col))]
            total = float(C[fil, col].sum())
            if nueva == asig:
                break
            asig = nueva
        coste = total + 2.0 * sum(len(c) for c in cnt.values())
        if coste < best[0]:
            best = (coste, [V[k] for k in asig])
    return best


_POR = {}
def porlargo(lang):
    if lang not in _POR:
        c = Counter((ROOT / f"data/lang/{lang}/corpus.txt").read_text().split()[:600000])
        d = defaultdict(list)
        for w, k in c.items():
            if k >= 5 and w.isalpha():
                d[len(w)].append(w)
        _POR[lang] = d
    return _POR[lang]


def vocab_azar(V, lang, rng):
    d = porlargo(lang)
    out = []
    for w in V:
        L = len(w)
        while not d.get(L):
            L -= 1
        out.append(d[L][rng.integers(len(d[L]))])
    return out


def prueba(G, lang, rng, guard=None):
    V = VERBOS[lang]
    c, eleg = ajusta_libre(G, V, rng)
    nul = []
    for _ in range(NNUL):
        t = time.time()
        nul.append(ajusta_libre(G, vocab_azar(V, lang, rng), rng)[0])
        if guard:
            guard.after_launch(time.time() - t, lambda: False)
    nul = np.array(nul)
    return dict(coste=round(float(c), 1), nulo=round(float(nul.mean()), 1), desv=round(float(nul.std()), 1),
                p=round(float((1 + (nul <= c).sum()) / (len(nul) + 1)), 4), verbos=eleg, primero_toma=eleg[0] in V[:2])


def t_real(arg):
    lang, anillo, esq, quita, sin_s = arg
    guard = PR.GUARD()
    caras, centro = RU.rueda()
    lbls = centro if anillo == "interior" else caras
    rng = np.random.default_rng(zlib.crc32(f"{lang}{anillo}{esq}{quita}{sin_s}".encode()))
    r = prueba(PR.G_de(lbls, esq, quita, sin_s), lang, rng, guard)
    r.update(lang=lang, anillo=anillo, esq=esq, quita=quita, sin_s=sin_s, rotulos=lbls)
    return r


def t_cp(arg):
    lang, n, sd = arg
    guard = PR.GUARD()
    rng = np.random.default_rng(500 + sd)
    V = VERBOS[lang]
    pal = [V[i] for i in rng.choice(len(V), n, replace=False)]
    G = R.cifra(" ".join(pal), rng, salta=float(os.environ.get("SALTA", "0.10")))
    r = prueba(G, lang, rng, guard)
    bien = sum(a == b for a, b in zip(pal, r["verbos"]))
    return f"CP {lang} {n} rótulos semilla {sd}: p {r['p']:.4f} (coste {r['coste']} nulos {r['nulo']} ± {r['desv']}) · {bien}/{n} verbos verdaderos"


def t_calib(arg):
    lang, n, sd = arg
    guard = PR.GUARD()
    caras, centro = RU.rueda()
    molde = [[x] for x in (centro if n == 8 else caras)]
    col = A.Markov().coleccion(A.a_glifos(molde, False, False), np.random.default_rng(900 + sd))
    G = [r[0] for r in col]
    return lang, n, sd, prueba(G, lang, np.random.default_rng(sd), guard)["p"]


# ------------------------------------------------------------------ E130b bis: criptograma (E129b) con el diccionario reducido a los VERBOS
# El emparejamiento libre con alineamiento verboso NO pasó su control (0/8 verbos verdaderos, p 0,2-0,8: con 8 rótulos y ~40 verbos no hay potencia).
# Aquí, sustitución con homófonos (glifo = letra, sin nulos; `cripto_rotulos.mejor`, haz 300): nº de rótulos que leen un verbo EXACTO, frente a
# colecciones markov1 con los mismos largos resueltas igual.
class LenguaVerbos:
    def __init__(self, lang):
        self.freq = {w: 1 for w in VERBOS[lang] if all(ch in A.AL for ch in w)}
        self.por_largo = defaultdict(list)
        for w in self.freq:
            self.por_largo[len(w)].append(w)
        self.term = []
        self.lf = {w: 0.0 for w in self.freq}


def molde(anillo, sin_s):
    caras, centro = RU.rueda()
    lbls = centro if anillo == "interior" else caras
    return [[x[2:] if sin_s and x.startswith("s.") else x] for x in lbls]


def t_cripto(arg):
    import cripto_rotulos as C
    lang, anillo, quita, rev, sin_s = arg
    PR.GUARD()
    lg = LenguaVerbos(lang)
    rot = A.a_glifos(molde(anillo, sin_s), quita, rev)
    hits, _, lec, _ = C.mejor(rot, "uno", "facil", False, lg)
    mk = A.MK()
    nul = np.array([C.mejor(mk.coleccion(rot, np.random.default_rng(zlib.crc32(f"{lang}{anillo}{i}".encode()))), "uno", "facil", False, lg)[0]
                    for i in range(NNUL)])
    p = (1 + (nul >= hits).sum()) / (len(nul) + 1)
    return dict(lang=lang, anillo=anillo, quita=quita, se="rev" if rev else "fwd", sin_s=sin_s, exactas=hits, n=len(rot), lecturas=lec,
                nulo=round(float(nul.mean()), 2), nmax=int(nul.max()), p=round(float(p), 4))


def t_cripto_cp(arg):
    import cripto_rotulos as C
    lang, n, sd = arg
    PR.GUARD()
    rng = np.random.default_rng(700 + sd)
    lg = LenguaVerbos(lang)
    V = list(lg.freq)
    pal = [V[i] for i in rng.choice(len(V), n, replace=False)]
    simb = {}
    def glifo(L):
        if L not in simb:
            simb[L] = [f"g{len(simb)}_{j}" for j in range(1 + (rng.random() < 0.3))]
        return simb[L][rng.integers(len(simb[L]))]
    rot = [[tuple(glifo(L) for L in w)] for w in pal]
    hits, _, lec, _ = C.mejor(rot, "uno", "facil", False, lg)
    mk = A.MK()
    nul = np.array([C.mejor(mk.coleccion(rot, np.random.default_rng(sd * 1000 + i)), "uno", "facil", False, lg)[0] for i in range(NNUL)])
    p = (1 + (nul >= hits).sum()) / (len(nul) + 1)
    bien = sum(a == b for a, b in zip(pal, lec))
    return f"CP cripto {lang} {n} semilla {sd}: {hits}/{n} exactas, {bien} verdaderas, nulos {nul.mean():.2f} (máx {nul.max()}) p {p:.3f} | {' '.join(pal)} -> {' '.join(x or '·' for x in lec)}"


def main():
    modo = sys.argv[1] if len(sys.argv) > 1 else "real"
    if modo == "cp":
        T = [(l, n, sd) for l in ("la", "it", "osp_xv") for n in (8, 12) for sd in (1, 2)]
        with Pool(NPROC) as p:
            for r in p.imap_unordered(t_cp, T):
                print(r, flush=True)
        return
    if modo == "cripto_cp":
        T = [(l, n, sd) for l in ("la", "it", "osp_xv", "ca") for n in (8, 12) for sd in (1, 2)]
        with Pool(NPROC) as p:
            for r in p.imap_unordered(t_cripto_cp, T):
                print(r, flush=True)
        return
    if modo == "cripto":
        JL = ROOT / "results/receta_rueda_cripto.jsonl"
        T = [(l, a, q, rv, ss) for a in ("interior", "caras") for l in VERBOS for q in (False, True) for rv in (False, True)
             for ss in ((False, True) if a == "interior" else (False,))]
        res = []
        with Pool(NPROC) as p:
            for r in p.imap_unordered(t_cripto, T):
                res.append(r)
                with open(JL, "a") as f:
                    f.write(json.dumps(r, ensure_ascii=False) + "\n")
                print(f"{r['lang']:7s} {r['anillo']:8s} {'sin' if r['quita'] else 'con'} {r['se']}{' sin_s' if r['sin_s'] else ''}: {r['exactas']}/{r['n']} "
                      f"(nulos {r['nulo']}, máx {r['nmax']}) p {r['p']:.3f} | {' '.join(x or '·' for x in r['lecturas'])}", flush=True)
        res.sort(key=lambda r: r["p"])
        o = ["# E130b bis · Rótulos de la rueda como VERBOS DE RECETA: criptograma (sustitución con homófonos) con el diccionario de verbos", "",
             f"{len(res)} pruebas; p ≤ 0,05 en {sum(r['p'] <= 0.05 for r in res)} (≈ {0.05 * len(res):.1f}). Control positivo en `results/receta_rueda_cp.md`.", "",
             "| lengua | anillo | letra alta | sentido | s suelta | verbos exactos | nulos | máx | p | lectura |", "|---|---|---|---|---|---|---|---|---|---|"]
        for r in res:
            o.append(f"| {r['lang']} | {r['anillo']} | {'quitada' if r['quita'] else 'puesta'} | {r['se']} | {'fuera' if r['sin_s'] else ''} | {r['exactas']}/{r['n']} | "
                     f"{r['nulo']} | {r['nmax']} | {r['p']:.3f} | {' '.join(x or '·' for x in r['lecturas'])} |")
        (ROOT / "results/receta_rueda_cripto.md").write_text("\n".join(o) + "\n")
        return
    if modo == "calib":
        T = [(l, n, sd) for l in ("la", "it", "osp_xv") for n in (8, 12) for sd in range(1, 7)]
        with Pool(NPROC) as p:
            res = p.map(t_calib, T)
        o = ["# E130b · Calibración: colecciones markov de rótulos con los largos de la rueda (deberían dar p uniforme)", "",
             f"{len(res)} pruebas; p ≤ 0,05 en {sum(r[3] <= 0.05 for r in res)} (≈ {0.05 * len(res):.1f}); p ≤ 0,2 en {sum(r[3] <= 0.2 for r in res)} "
             f"(≈ {0.2 * len(res):.1f}).", ""] + [f"- {l} {n} semilla {sd}: p {p:.3f}" for l, n, sd, p in res]
        (ROOT / "results/receta_rueda_calib.md").write_text("\n".join(o) + "\n")
        print("\n".join(o))
        return
    JL = ROOT / "results/receta_rueda.jsonl"
    hechos = set()
    if JL.exists():
        hechos = {(r["lang"], r["anillo"], r["esq"], r["quita"], r["sin_s"]) for r in map(json.loads, open(JL))}
    T = [(l, a, e, q, ss) for a in ("interior", "caras") for l in VERBOS for e in ("glyph", "eva") for q in (False, True)
         for ss in ((False, True) if a == "interior" else (False,)) if (l, a, e, q, ss) not in hechos]
    print(f"{len(hechos)} hechas, {len(T)} por hacer", flush=True)
    with Pool(NPROC) as p:
        for r in p.imap_unordered(t_real, T):
            with open(JL, "a") as f:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
            print(f"{r['lang']:7s} {r['anillo']:8s} {r['esq']:5s} {'sin' if r['quita'] else 'con'}{' sin_s' if r['sin_s'] else ''}: p {r['p']:.4f} "
                  f"| {' '.join(r['verbos'])}", flush=True)
    resumen()


def resumen():
    res = sorted(map(json.loads, open(ROOT / "results/receta_rueda.jsonl")), key=lambda r: r["p"])
    n = len(res)
    o = ["# E130b · ¿Los rótulos de la rueda de f67r2 son pasos de una receta (verbos en imperativo)?", "",
         "Emparejamiento libre rótulo → verbo con una clave común (letras saltadas, nulos); p frente a 100 vocabularios al azar de la misma lengua y "
         "los mismos largos. Interior desde s.air; ‘s fuera’ = la s suelta de s.air y s.acthhy no cuenta (℞ / artículo).", "",
         f"{n} pruebas; p ≤ 0,05 en {sum(r['p'] <= 0.05 for r in res)} (≈ {0.05 * n:.1f}); p ≤ 0,01 en {sum(r['p'] <= 0.01 for r in res)} "
         f"(≈ {0.01 * n:.1f}). Control positivo `results/receta_rueda_cp.md`, calibración `results/receta_rueda_calib.md`.", "",
         "| lengua | anillo | esquema | letra alta | s suelta | p | coste | nulos | 1.º = toma | lectura |", "|---|---|---|---|---|---|---|---|---|---|"]
    for r in res:
        o.append(f"| {r['lang']} | {r['anillo']} | {r['esq']} | {'quitada' if r['quita'] else 'puesta'} | {'fuera' if r['sin_s'] else ''} | {r['p']:.4f} | "
                 f"{r['coste']} | {r['nulo']} ± {r['desv']} | {'sí' if r['primero_toma'] else ''} | "
                 f"{' '.join(f'{a}={b}' for a, b in zip(r['rotulos'], r['verbos']))} |")
    (ROOT / "results/receta_rueda.md").write_text("\n".join(o) + "\n")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "resumen":
        resumen()
    else:
        main()
