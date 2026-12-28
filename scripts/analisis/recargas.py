"""E118 · ¿DÓNDE se para el escriba? Recargas de pluma frente a las palabras (usuario 2026-12-28: "Prepáralo todo y ponlo a la cola").

Idea: E104 encontró recargas (la tinta sube de golpe y se aclara durante ~9 palabras). Si el escriba CIFRABA SOBRE LA MARCHA desde un texto
claro, tendería a parar (y mojar) al acabar una palabra del texto claro: las recargas se acumularían detrás de ciertas palabras del Voynich
(p. ej. las que acaban en -y si una palabra latina = 2-3 palabras Voynich). Si COPIABA un texto ya cifrado, la recarga no dependería de la
palabra. Además: ¿hay recargas DENTRO de las palabras y en qué fronteras internas?

Pruebas (las 9 páginas de alta resolución de E99/E100; sin descargas nuevas):
  T1  ¿la recarga depende del FINAL de la palabra anterior? (clases de rima: dy, y, n, l, r, m, s, otro)
  T1b ¿depende del PRINCIPIO de la palabra siguiente? (qo, ch, sh, o, d, k/t, p/f, y, a, s, otro)
  T1c ¿depende del largo de la palabra anterior?
      Oscuridad de cada palabra = núcleo del trazo (pluma.py) MENOS la esperada por sus glifos (media de cada tipo de glifo en la página):
      quita que unas palabras sean más oscuras por su forma. Recarga = subida > 2,5 × mediana |dif| (como E104). Nulo: permutar las
      clases DENTRO de estratos (página × posición en la línea × tinta gastada desde la última recarga), 2000 veces → z y p.
  T2  Nivel de glifo: subidas grandes (recarga) menos bajadas grandes (ruido simétrico) en fronteras ENTRE palabras y DENTRO; dentro, por
      tipo de frontera interna (tras qo, tras ch/sh, antes de -dy…).
Controles positivos SINTÉTICOS (el manuscrito latino de control no tiene diente de sierra medible, E104): sobre las secuencias REALES se
añade un diente de sierra con recargas SOLO tras palabras de una clase (o, para el falso positivo, tras palabras al azar), con la
amplitud y el ritmo medidos en el Voynich; ¿lo detecta T1 con p < 0,01? Igual a nivel de glifo para T2.
Decisión 16: todo CON y SIN la primera palabra de párrafo (letra alta). Decisión 17: clases anchas (un glifo mal leído casi nunca cambia la clase).

Uso: nice -n 5 .venv/bin/python -W ignore scripts/analisis/recargas.py [--datos] [--perm 2000]
  -> results/imagenes/recargas_datos.json (oscuridad por palabra y glifo; caro, se reutiliza) y results/imagenes/recargas.json, .md
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import yaml

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ)); sys.path.insert(0, str(RAIZ / "scripts/analisis"))
from voynich.gpu.safety import CpuGuard  # noqa: E402

OUT = RAIZ / "results/imagenes"
SUF = "_ampliado" if "--ampliado" in sys.argv else ""      # E118b: 56 páginas (scripts/analisis/ampliado.py)
DATOS = OUT / f"recargas{SUF}_datos.json"

FINALES = [("dy", r"dy$"), ("y", r"y$"), ("n", r"(i+n|n)$"), ("l", r"l$"), ("r", r"r$"), ("m", r"m$"), ("s", r"s$")]
PRINCIPIOS = [("qo", r"^qo"), ("ch", r"^c[th]?h"), ("sh", r"^sh"), ("o", r"^o"), ("d", r"^d"), ("kt", r"^[kt]"), ("pf", r"^[pf]"),
              ("y", r"^y"), ("a", r"^a"), ("s", r"^s")]


def clase(w: str, tabla) -> str:
    for c, rx in tabla:
        if re.search(rx, w):
            return c
    return "otro"


# ------------------------------------------------------------------ datos (caro: perfiles de tinta de las 9 páginas)
def extrae(guard) -> dict:
    import pluma as P
    from voynich.limpia import primeras
    pal = json.load(open(OUT / f"palabras{SUF}.json"))["paginas"]
    gl = defaultdict(list)
    for g in json.load(open(OUT / f"glifos{SUF}.json"))["glifos"]:
        gl[(g["folio"], g["linea"])].append(g)
    prim = primeras()
    datos = {}
    if SUF:
        import ampliado
        rutas = [RAIZ / f"data/raw/imagenes/ia_fhd/{f}.jpg" for f in ampliado.FOLIOS if f in pal]
    else:
        rutas = P.VMS
    for ruta in rutas:
        f = ruta.stem; t = time.time()
        perf, hcu = P.perfiles(ruta)

        def osc(li, x0, x1):
            p = perf[li - 1]
            a, b = max(0, x0 - p["xs"][0]), max(0, x1 - p["xs"][0])
            v = p["osc"][a:b]
            return float(np.nanmean(v)) if b > a and np.isfinite(v).any() else None
        ws = []
        for w in pal[f]["palabras"]:
            if w["linea_img"] - 1 >= len(perf):
                continue
            gs = []
            for g in sorted(gl.get((f, w["linea_zl"]), []), key=lambda g: g["x0"]):
                if g["palabra"] == w["palabra"] and g["x0"] >= w["x0"] - 5 and g["x1"] <= w["x1"] + 5:
                    gs.append({"t": g["transcrito"], "k": g["k"], "x0": g["x0"], "x1": g["x1"], "v": osc(w["linea_img"], g["x0"], g["x1"])})
            ws.append({"zl": w["linea_zl"], "img": w["linea_img"], "n": w["n"], "w": w["palabra"], "x0": w["x0"], "x1": w["x1"],
                       "ok": 0.75 <= w["ancho_rel"] <= 1.33, "v": osc(w["linea_img"], w["x0"], w["x1"]),
                       "parr": (w["linea_zl"] - 1) in prim.get(f, set()) and w["n"] == 1, "glifos": gs})
        datos[f] = {"hcu": float(hcu), "palabras": ws}
        print(f"{f}: {len(ws)} palabras, {sum(len(w['glifos']) for w in ws)} glifos ({time.time() - t:.0f} s)", flush=True)
        guard.after_launch(time.time() - t, lambda: False)
    DATOS.write_text(json.dumps(datos))
    return datos


# ------------------------------------------------------------------ residuos: oscuridad menos la esperada por los glifos
def residuos(datos: dict) -> dict:
    """Por página: media de oscuridad de cada tipo de glifo; esperada de la palabra = media de sus glifos ponderada por su ancho.
    r = v − esperada. Los glifos también reciben su residuo (v − media de su tipo)."""
    for f, D in datos.items():
        tipo = defaultdict(list)
        for w in D["palabras"]:
            for g in w["glifos"]:
                if g["v"] is not None and np.isfinite(g["v"]):
                    tipo[g["t"]].append(g["v"])
        glob = float(np.mean([v for l in tipo.values() for v in l]))
        med = {t: (float(np.mean(l)) if len(l) >= 5 else glob) for t, l in tipo.items()}
        for w in D["palabras"]:
            for g in w["glifos"]:
                g["r"] = (g["v"] - med.get(g["t"], glob)) if g["v"] is not None else None
            if w["v"] is None:
                w["r"] = None; continue
            if w["glifos"]:
                an = np.array([g["x1"] - g["x0"] for g in w["glifos"]], float)
                esp = float((an * np.array([med.get(g["t"], glob) for g in w["glifos"]])).sum() / max(an.sum(), 1))
            else:
                esp = glob
            w["r"] = w["v"] - esp
    # ruido de medida según el ANCHO de la palabra (una palabra corta se mide con menos píxeles y salta más: sin esto las palabras cortas
    # o raras "recargaban" más por puro ruido, visto con 56 páginas): sd robusta del residuo (frente a la mediana de su línea) por decil de ancho
    todas = [w for D in datos.values() for w in D["palabras"] if w.get("r") is not None]
    for D in datos.values():
        lin = defaultdict(list)
        for w in D["palabras"]:
            if w.get("r") is not None:
                lin[w["img"]].append(w["r"])
        med = {k: float(np.median(v)) for k, v in lin.items()}
        for w in D["palabras"]:
            if w.get("r") is not None:
                w["dev"] = w["r"] - med[w["img"]]
    an = np.array([w["x1"] - w["x0"] for w in todas], float)
    cortes = np.quantile(an, np.linspace(0, 1, 11)[1:-1])
    b = np.searchsorted(cortes, an)
    sd = {k: 1.4826 * float(np.median(np.abs([todas[i]["dev"] for i in np.where(b == k)[0]]))) for k in range(10)}
    for w, k in zip(todas, b):
        w["s"] = sd[int(k)]
    return datos


# ------------------------------------------------------------------ pares de palabras seguidas y recargas
def pares(datos: dict, sin_parr=False, campo="r", estandar=True) -> list[dict]:
    """Pares (palabra i, palabra i+1) SEGUIDAS en la misma línea de la imagen, las dos bien colocadas (ok). Con la tinta gastada desde
    la última recarga detectada (glifos) para estratificar."""
    out = []
    for f, D in datos.items():
        lin = defaultdict(list)
        for w in D["palabras"]:
            lin[w["img"]].append(w)
        dif_pag = []
        cand = []
        for li in sorted(lin):
            ws = sorted(lin[li], key=lambda w: w["n"])
            for a, b in zip(ws[:-1], ws[1:]):
                if b["n"] != a["n"] + 1 or not (a["ok"] and b["ok"]) or a[campo] is None or b[campo] is None:
                    continue
                if sin_parr and (a["parr"] or b["parr"]):
                    continue
                d = (b[campo] - a[campo]) / (np.hypot(a["s"], b["s"]) if estandar else 1.0)
                dif_pag.append(d)
                pos = "2a" if a["n"] == 1 else ("ult" if b["n"] == len(ws) else "medio")
                cand.append(dict(f=f, li=li, d=d, pos=pos, fin=clase(a["w"], FINALES), ini=clase(b["w"], PRINCIPIOS),
                                 largo=len(a["glifos"]) or len(a["w"]), wa=a["w"], wb=b["w"]))
        if not dif_pag:
            continue
        thr = 2.5 * float(np.median(np.abs(dif_pag)))
        gasto = 0
        for c in cand:
            c["J"] = c["d"] > thr
            c["gasto"] = gasto
            gasto = 0 if c["J"] else gasto + c["largo"]
            c["thr"] = thr
        out += cand
    for c in out:                                         # tercil de tinta gastada (glifos desde la última recarga) por página
        c["g3"] = 0
    for f in {c["f"] for c in out}:
        xs = [c for c in out if c["f"] == f]
        q = np.quantile([c["gasto"] for c in xs], [1 / 3, 2 / 3])
        for c in xs:
            c["g3"] = int(np.searchsorted(q, c["gasto"], side="right"))
    return out


def pares_salto(datos: dict, sin_parr=False) -> tuple[list[dict], list[dict]]:
    """Prueba SIN contaminación por la palabra clasificada: para el FINAL de a se mide la subida de a-1 a b (a no entra en la resta); para el
    PRINCIPIO de b, de a a b+1 (b no entra). Una recarga justo tras a cae dentro de las dos ventanas; la forma de la palabra clasificada no
    puede crear saltos falsos."""
    fin, ini = [], []
    for f, D in datos.items():
        lin = defaultdict(list)
        for w in D["palabras"]:
            lin[w["img"]].append(w)
        cf, ci = [], []
        for li in sorted(lin):
            ws = sorted(lin[li], key=lambda w: w["n"])
            ok = lambda w: w["ok"] and w.get("r") is not None and not (sin_parr and w["parr"])  # noqa: E731
            for k in range(len(ws) - 1):
                a, b = ws[k], ws[k + 1]
                if b["n"] != a["n"] + 1 or not (ok(a) and ok(b)):
                    continue
                pos = "2a" if a["n"] == 1 else ("ult" if b["n"] == len(ws) else "medio")
                if k >= 1 and ws[k - 1]["n"] == a["n"] - 1 and ok(ws[k - 1]):
                    z = ws[k - 1]
                    cf.append(dict(f=f, pos=pos, d=(b["r"] - z["r"]) / np.hypot(b["s"], z["s"]), fin=clase(a["w"], FINALES), largo=len(a["glifos"]) or len(a["w"])))
                if k + 2 < len(ws) and ws[k + 2]["n"] == b["n"] + 1 and ok(ws[k + 2]):
                    c = ws[k + 2]
                    ci.append(dict(f=f, pos=pos, d=(c["r"] - a["r"]) / np.hypot(c["s"], a["s"]), ini=clase(b["w"], PRINCIPIOS), largo=len(a["glifos"]) or len(a["w"])))
        for cand, out in ((cf, fin), (ci, ini)):
            if not cand:
                continue
            thr = 2.5 * float(np.median(np.abs([c["d"] for c in cand])))
            gasto = 0
            for c in cand:
                c["J"] = c["d"] > thr; c["gasto"] = gasto
                gasto = 0 if c["J"] else gasto + c["largo"]
            q = np.quantile([c["gasto"] for c in cand], [1 / 3, 2 / 3])
            for c in cand:
                c["g3"] = int(np.searchsorted(q, c["gasto"], side="right"))
            out += cand
    return fin, ini


def chi2(J, lab):
    J = np.asarray(J, float); n = len(J); p = J.mean()
    s = 0.0
    for c in set(lab):
        m = lab == c; k = m.sum()
        e = k * p
        if e > 0 and k * (1 - p) > 0:
            s += (J[m].sum() - e) ** 2 / e + ((1 - J[m]).sum() - k * (1 - p)) ** 2 / (k * (1 - p))
    return s


def prueba(P: list[dict], campo: str, nperm=2000, seed=0) -> dict:
    """chi² de recarga × clase, nulo por permutación dentro de estratos (página × posición × tercil de tinta gastada)."""
    if not P:
        return {}
    rng = np.random.default_rng(seed)
    J = np.array([c["J"] for c in P]); lab = np.array([str(c[campo]) for c in P])
    estr = np.array([f"{c['f']}|{c['pos']}|{c['g3']}" for c in P])
    grupos = [np.where(estr == e)[0] for e in set(estr)]
    obs = chi2(J, lab); nul = []
    for _ in range(nperm):
        l2 = lab.copy()
        for g in grupos:
            l2[g] = lab[rng.permutation(g)]
        nul.append(chi2(J, l2))
    nul = np.array(nul)
    tasa = {c: [int(J[lab == c].sum()), int((lab == c).sum())] for c in sorted(set(lab), key=lambda c: -(lab == c).sum())}
    return {"n": int(len(J)), "recargas": int(J.sum()), "chi2": round(float(obs), 2), "nulo": round(float(nul.mean()), 2),
            "nulo_sd": round(float(nul.std()), 2), "z": round(float((obs - nul.mean()) / max(nul.std(), 1e-9)), 2),
            "p": round(float((1 + (nul >= obs).sum()) / (1 + nperm)), 4), "por_clase": tasa}


# ------------------------------------------------------------------ nivel de glifo
FRONT_INT = [("tras_qo", lambda a, b, w, k: w.startswith("qo") and k == 1),
             ("antes_dy", lambda a, b, w, k: b == "d" and w.endswith("dy") and k == len(w) - 2),
             ("tras_chsh", lambda a, b, w, k: a in ("ch", "sh", "cth", "ckh", "cph", "cfh")),
             ("tras_gallow", lambda a, b, w, k: a in ("k", "t", "p", "f")),
             ("e_e", lambda a, b, w, k: a == "e" and b == "e"),
             ("antes_iin", lambda a, b, w, k: a not in ("i",) and b == "i")]


def glifos_saltos(datos: dict, sin_parr=False):
    """Diferencias de residuo entre glifos seguidos de la misma línea: tipo de frontera 'dentro' (y subtipo) o 'entre'."""
    out = []
    for f, D in datos.items():
        lin = defaultdict(list)
        for w in D["palabras"]:
            if w["ok"] and not (sin_parr and w["parr"]):
                lin[w["img"]].append(w)
        for li, ws in lin.items():
            ws = sorted(ws, key=lambda w: w["n"])
            seq = []
            for w in ws:
                gs = sorted(w["glifos"], key=lambda g: g["k"])
                for j, g in enumerate(gs):
                    seq.append((w["n"], j, g, w, gs))
            for (n1, j1, g1, w1, gs1), (n2, j2, g2, w2, _) in zip(seq[:-1], seq[1:]):
                if g1["r"] is None or g2["r"] is None:
                    continue
                if n1 == n2:
                    sub = "dentro_otra"
                    for nom, fn in FRONT_INT:
                        if fn(g1["t"], g2["t"], w1["w"], j2):
                            sub = nom; break
                    tipo = "dentro"
                elif n2 == n1 + 1:
                    tipo, sub = "entre", "entre"
                else:
                    continue
                out.append(dict(f=f, d=g2["r"] - g1["r"], tipo=tipo, sub=sub))
    return out


def asim_saltos(S: list[dict], clave: str, nboot=1000, seed=0) -> dict:
    """Por clase: (subidas grandes − bajadas grandes)/(todas las grandes). 'Grande' = |d| > 2,5 × mediana |d| de la página.
    El ruido es simétrico; la recarga solo sube. IC por bootstrap."""
    rng = np.random.default_rng(seed)
    thr = {f: 2.5 * float(np.median([abs(s["d"]) for s in S if s["f"] == f])) for f in {s["f"] for s in S}}
    res = {}
    for c in sorted({s[clave] for s in S}):
        x = np.array([np.sign(s["d"]) for s in S if s[clave] == c and abs(s["d"]) > thr[s["f"]]])
        n = sum(1 for s in S if s[clave] == c)
        if len(x) < 5:
            res[c] = {"n": n, "grandes": int(len(x))}; continue
        b = [rng.choice(x, len(x)).mean() for _ in range(nboot)]
        res[c] = {"n": n, "grandes": int(len(x)), "tasa_grandes": round(len(x) / n, 4), "asim": round(float(x.mean()), 3),
                  "ic95": [round(float(np.percentile(b, 2.5)), 3), round(float(np.percentile(b, 97.5)), 3)]}
    return res


# ------------------------------------------------------------------ controles positivos sintéticos
def inyecta(datos: dict, rng, A: float, cada: float, criterio) -> dict:
    """Copia de los datos con un diente de sierra añadido a glifos y palabras. Tras cada glifo se pregunta criterio(w, j, ng, rng)
    (j = índice del glifo en la palabra w de ng glifos; j == ng-1 = frontera ENTRE palabras): si ha pasado lo bastante desde la última
    recarga (~cada·U(0,5-1,5) palabras) y dice que sí, la tinta salta +A y decae linealmente hasta 0 en ~1,5·cada palabras."""
    import copy
    D2 = copy.deepcopy(datos)
    for f, D in D2.items():
        ws = [w for w in sorted(D["palabras"], key=lambda w: (w["img"], w["n"]))]
        nivel, desde, espera = 0.0, 0.0, cada * rng.uniform(0.5, 1.5)
        for w in ws:
            if w["r"] is None:
                continue
            gs = sorted(w["glifos"], key=lambda g: g["k"]); ng = max(len(gs), 1)
            add = []
            for j, g in enumerate(gs):
                add.append(nivel)
                if g["r"] is not None:
                    g["r"] += nivel
                nivel = max(0.0, nivel - A / (1.5 * cada * ng)); desde += 1 / ng
                if desde >= espera and criterio(w, j, ng, rng):
                    nivel, desde, espera = A, 0.0, cada * rng.uniform(0.5, 1.5)
            w["r"] += float(np.mean(add)) if add else nivel
            if not gs:
                desde += 1
    return D2


def residuos_s(D2: dict) -> dict:
    """Tras inyectar: recalcula la sd de ruido por ancho (igual que residuos, sin tocar r)."""
    todas = [w for D in D2.values() for w in D["palabras"] if w.get("r") is not None]
    for D in D2.values():
        lin = defaultdict(list)
        for w in D["palabras"]:
            if w.get("r") is not None:
                lin[w["img"]].append(w["r"])
        med = {k: float(np.median(v)) for k, v in lin.items()}
        for w in D["palabras"]:
            if w.get("r") is not None:
                w["dev"] = w["r"] - med[w["img"]]
    an = np.array([w["x1"] - w["x0"] for w in todas], float)
    b = np.searchsorted(np.quantile(an, np.linspace(0, 1, 11)[1:-1]), an)
    sd = {k: 1.4826 * float(np.median(np.abs([todas[i]["dev"] for i in np.where(b == k)[0]]))) for k in range(10)}
    for w, k in zip(todas, b):
        w["s"] = sd[int(k)]
    return D2


def controles(datos: dict, nperm: int, reps=6) -> dict:
    base = pares(datos, estandar=False)              # amplitud en unidades de oscuridad (la inyección se suma a r)
    med = float(np.median([abs(c["d"]) for c in base]))
    out = {"mediana_dif": round(med, 2)}
    fin = lambda j, ng: j == ng - 1  # noqa: E731
    for nom, crit in (("tras_y_dy", lambda w, j, ng, r: fin(j, ng) and clase(w["w"], FINALES) in ("y", "dy")),
                      ("tras_n", lambda w, j, ng, r: fin(j, ng) and clase(w["w"], FINALES) == "n"),
                      ("azar", lambda w, j, ng, r: fin(j, ng) and r.random() < 0.4)):
        for k in (1.5, 3.0, 4.5):
            ps, pss = [], []
            for rep in range(reps):
                rng = np.random.default_rng([rep, int(k * 10)])
                D2 = residuos_s(inyecta(datos, rng, k * med, 9.0, crit))
                ps.append(prueba(pares(D2), "fin", nperm=nperm // 4, seed=rep)["p"])
                pss.append(prueba(pares_salto(D2)[0], "fin", nperm=nperm // 4, seed=rep)["p"])
            out[f"{nom}/A{k}"] = {"p": ps, "detecta_p01": round(float(np.mean(np.array(ps) < 0.01)), 2),
                                  "p_salto": pss, "detecta_salto_p01": round(float(np.mean(np.array(pss) < 0.01)), 2)}
            print(f"  control {nom} A={k}×mediana: p {ps} | sin contaminación {pss}", flush=True)
    return out


def calibra(datos: dict, med: float, reps=20, nperm=200) -> dict:
    """Control NEGATIVO de T1: oscuridades barajadas dentro de cada línea (sin recargas reales ordenadas), sin inyectar y con diente de
    sierra tras palabras al azar: la fracción de p < 0,05 debe rondar 0,05."""
    import copy
    ps0, ps = [], []
    for rep in range(reps):
        rng = np.random.default_rng(100 + rep); D = copy.deepcopy(datos)
        for P in D.values():
            lin = defaultdict(list)
            for w in P["palabras"]:
                lin[w["img"]].append(w)
            for ws in lin.values():
                ws = [w for w in ws if w.get("r") is not None]
                orden = rng.permutation(len(ws))
                rs = [(ws[i]["r"], ws[i]["s"]) for i in orden]
                for w, (r, sd) in zip(ws, rs):
                    w["r"], w["s"] = r, sd
        ps0.append(prueba(pares(D), "fin", nperm=nperm, seed=rep)["p"])
        D2 = inyecta(D, rng, 3 * med, 9.0, lambda w, j, ng, r: j == ng - 1 and r.random() < 0.4)
        ps.append(prueba(pares(D2), "fin", nperm=nperm, seed=rep)["p"])
    return {"barajado_p05": round(float(np.mean(np.array(ps0) < 0.05)), 2), "barajado_sierra_azar_p05": round(float(np.mean(np.array(ps) < 0.05)), 2)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datos", action="store_true", help="recalcula la oscuridad (caro)")
    ap.add_argument("--perm", type=int, default=2000)
    ap.add_argument("--ampliado", action="store_true", help="E118b: las 56 páginas de scripts/analisis/ampliado.py")
    a = ap.parse_args()
    cfg = yaml.safe_load((RAIZ / "config/search.yaml").read_text())
    guard = CpuGuard(cfg.get("cpu_safety"), aux=True)
    datos = extrae(guard) if a.datos or not DATOS.exists() else json.loads(DATOS.read_text())
    datos = residuos(datos)
    res = {"paginas": len(datos), "folios": list(datos)}
    # comprobación: las primeras palabras de párrafo empiezan por letra alta
    pp = [w["w"] for D in datos.values() for w in D["palabras"] if w["parr"]]
    res["primeras_parrafo"] = {"n": len(pp), "con_letra_alta": round(sum(w[:1] in "ptkf" for w in pp) / max(len(pp), 1), 2)}
    print("primeras de párrafo:", res["primeras_parrafo"], flush=True)
    t = time.time()
    for sin in (False, True):
        P = pares(datos, sin_parr=sin)
        k = "sin_letra_alta" if sin else "con_letra_alta"
        Pb = pares(datos, sin_parr=sin, estandar=False)
        res[k] = {"T1_final_bruto": prueba(Pb, "fin", a.perm, seed=5), "T1c_largo_bruto": prueba([dict(c, L=min(c["largo"], 7) // 2) for c in Pb], "L", a.perm, seed=6),
                  "T1_final": prueba(P, "fin", a.perm), "T1b_principio": prueba(P, "ini", a.perm, seed=1),
                  "T1c_largo": prueba([dict(c, L=min(c["largo"], 7) // 2) for c in P], "L", a.perm, seed=2),
                  "T1d_posicion": {p: [int(sum(c["J"] for c in P if c["pos"] == p)), sum(1 for c in P if c["pos"] == p)] for p in ("2a", "medio", "ult")}}
        Fs, Is = pares_salto(datos, sin_parr=sin)
        res[k]["T1s_final_salto"] = prueba(Fs, "fin", a.perm, seed=3); res[k]["T1s_principio_salto"] = prueba(Is, "ini", a.perm, seed=4)
        for tn in ("T1s_final_salto", "T1s_principio_salto"):
            r = res[k][tn]
            print(f"{k} {tn}: n {r['n']} recargas {r['recargas']} chi² {r['chi2']} (nulo {r['nulo']} ± {r['nulo_sd']}) z {r['z']} p {r['p']}", flush=True)
        S = glifos_saltos(datos, sin_parr=sin)
        res[k]["T2_tipo"] = asim_saltos(S, "tipo"); res[k]["T2_sub"] = asim_saltos(S, "sub")
        for tn in ("T1_final_bruto", "T1c_largo_bruto", "T1_final", "T1b_principio", "T1c_largo"):
            r = res[k][tn]
            print(f"{k} {tn}: n {r['n']} recargas {r['recargas']} chi² {r['chi2']} (nulo {r['nulo']} ± {r['nulo_sd']}) z {r['z']} p {r['p']}", flush=True)
        print(f"{k} T2: {res[k]['T2_tipo']}", flush=True)
        guard.after_launch(time.time() - t, lambda: False); t = time.time()
    res["controles_T1"] = controles(datos, a.perm)
    # control positivo de T2: recargas solo ENTRE palabras (el inyector las pone tras una palabra): 'entre' debe salir con asimetría > 'dentro'
    rng = np.random.default_rng(7); med = res["controles_T1"]["mediana_dif"]
    res["control_T2_entre"] = asim_saltos(glifos_saltos(inyecta(datos, rng, 3.0 * med, 9.0, lambda w, j, ng, r: j == ng - 1)), "tipo")
    print("control T2 (recargas solo entre palabras, A=3×):", res["control_T2_entre"], flush=True)
    # y al revés: recargas también DENTRO de las palabras (en cualquier frontera interna, y solo tras qo): ¿lo ve T2?
    for nom, crit in (("dentro_cualquiera", lambda w, j, ng, r: r.random() < 0.5),
                      ("dentro_tras_qo", lambda w, j, ng, r: w["w"].startswith("qo") and j == 0)):
        for k in (1.5, 3.0):
            res[f"control_T2_{nom}_A{k}"] = {t: asim_saltos(glifos_saltos(inyecta(datos, np.random.default_rng(8), k * med, 9.0, crit)), t)
                                             for t in ("tipo", "sub")}
            print(f"control T2 ({nom}, A={k}×):", res[f"control_T2_{nom}_A{k}"]["tipo"],
                  {x: v.get("asim") for x, v in res[f"control_T2_{nom}_A{k}"]["sub"].items()}, flush=True)
    res["control_negativo_T1"] = calibra(datos, med)
    print("control negativo T1 (fracción p < 0,05; debe ser ~0,05):", res["control_negativo_T1"], flush=True)
    (OUT / f"recargas{SUF}.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    escribe_md(res)


def escribe_md(res: dict):
    L = ["# E118 · ¿Dónde se para el escriba? Recargas de pluma frente a las palabras", "",
         f"Generado por `scripts/analisis/recargas.py` ({res.get('paginas', 9)} páginas de alta resolución). Recarga = subida de oscuridad entre palabras seguidas",
         "> 2,5 × mediana (oscuridad corregida por la forma de los glifos). p por permutación dentro de página × posición × tinta gastada.", ""]
    for k in ("con_letra_alta", "sin_letra_alta"):
        L.append(f"## {k.replace('_', ' ')}")
        for tn, tit in (("T1_final_bruto", "SIN corregir el ruido por ancho: final"), ("T1c_largo_bruto", "SIN corregir: largo"), ("T1_final", "final de la palabra anterior"), ("T1b_principio", "principio de la siguiente"), ("T1c_largo", "largo de la anterior (glifos//2)"),
                        ("T1s_final_salto", "final, SIN contar la propia palabra (a-1 → b)"), ("T1s_principio_salto", "principio, SIN contar la propia palabra (a → b+1)")):
            r = res[k][tn]
            L.append(f"- **{tit}**: {r['recargas']}/{r['n']} recargas · χ² {r['chi2']} (nulo {r['nulo']} ± {r['nulo_sd']}) · z {r['z']} · p {r['p']}")
            L.append("  - " + " · ".join(f"{c} {a}/{b} ({a / max(b, 1):.0%})" for c, (a, b) in r["por_clase"].items()))
        L.append(f"- posición: {res[k]['T1d_posicion']}")
        L.append(f"- **glifos** (asimetría de saltos grandes; recarga = +): {json.dumps(res[k]['T2_tipo'], ensure_ascii=False)}")
        L.append(f"  - fronteras internas: {json.dumps(res[k]['T2_sub'], ensure_ascii=False)}")
        L.append("")
    L.append("## Controles positivos sintéticos (T1, 6 réplicas; detecta = fracción con p < 0,01)")
    for c, v in res["controles_T1"].items():
        if c != "mediana_dif":
            L.append(f"- {c}: detecta {v['detecta_p01']} · p {v['p']} | sin contaminación: detecta {v['detecta_salto_p01']} · p {v['p_salto']}")
    L.append(f"- Control NEGATIVO de T1 (fracción con p < 0,05, debe ser ~0,05): {res['control_negativo_T1']}")
    L.append(f"- T2 con recargas solo entre palabras: {json.dumps(res['control_T2_entre'], ensure_ascii=False)}")
    for c, v in res.items():
        if c.startswith("control_T2_") and c != "control_T2_entre":
            L.append(f"- {c}: {json.dumps(v['tipo'], ensure_ascii=False)}; internas: "
                     + " · ".join(f"{x} {y.get('asim')}" for x, y in v["sub"].items()))
    (OUT / f"recargas{SUF}.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
