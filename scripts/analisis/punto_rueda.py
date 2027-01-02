"""E130a · La LÍNEA DE PUNTOS marca dónde EMPEZAR a leer la rueda de f67r2 (usuario 2027-01-02: "los puntos esos no creo que sean el horizonte. Creo
que marcan por dónde hay que empezar a leer… encima de eso empiezas y vas siguiendo el círculo hasta el final… la ruleta será una serie de algo").

En la foto (Voynich-New-121.jpg) la línea de puntos sale de la estrella hacia la izquierda, pasa ENTRE s.air (1.º del centro en ZL) y oran (último) y
acaba en la cara de OKODAR (último rótulo de las caras en ZL). Si es el arranque, una serie de 12 (caras) empieza en okodar y una de 8 (centro) en s.air
(o en oran si se lee en el otro sentido). E126b-E128 probaban las 24 (o 16) rotaciones y se quedaban con la mejor; aquí el arranque queda FIJO (solo
2 sentidos), lo que da mucha más potencia si la idea es buena.

Medidas (mismo alineamiento de E126b, `rotulos.ajusta`: una clave común glifo → letra o nulo, letras saltadas):
  p_perm  = fracción de 400 órdenes al azar de la MISMA lista (también con arranque fijo, mejor de 2 sentidos) que la igualan o mejoran.
  rango   = puesto de la orientación "desde el punto" entre las 24 (16) rotaciones de la lista real (1 = la mejor; por azar 2 de 24 son "del punto").
Calibración (decisión 15 y E127d: con listas de nombres parecidos entre sí la p no es nominal): la misma prueba con 12 juegos FALSOS de rótulos
astronómicos de otras páginas con vecinos igual de parecidos (`rotulos_caras_control.juego`), arranque en su rótulo 12.
Control positivo: la lista cifrada con clave verbosa al azar (`rotulos.cifra`) y colocada empezando en el punto.
Con y sin la letra alta inicial (decisión 16); esquemas glyph y eva.
Uso: nice -n 10 .venv/bin/python scripts/analisis/punto_rueda.py cp | real | calib   -> results/punto_rueda_*.md
"""
import json
import os
import sys
import time
import zlib
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/analisis"))
import rotulos as R  # noqa: E402
import rueda as RU  # noqa: E402
from voynich.gpu.safety import CpuGuard  # noqa: E402
from voynich.langmodel import normalize_words  # noqa: E402

ALTA = {"p", "t", "k", "f", "cph", "cth", "ckh", "cfh"}
NPERM = int(os.environ.get("NPERM", "400"))
NPROC = int(os.environ.get("NPROC", "3"))

DOCE = dict(RU.DOCE); DOCE.update(RU.DOCE2); DOCE.update(RU.DOCE3)
# el año medieval empezaba a menudo en MARZO (estilo de la Encarnación / año astrológico desde Aries)
for l in ("la", "it", "ca", "osp", "fr", "gmh_lat", "enm"):
    w = R.MESES[l].split()
    DOCE[f"meses_marzo_{l}"] = " ".join(w[2:] + w[:2])
DOCE.update({
    "numeros12_osp": "uno dos tres quatro cinco seys siete ocho nueue diez onze doze",
    "numeros12_ca": "un dos tres quatre cinc sis set uyt nou deu onze dotze",
    "ordinales12_it": "primo secondo terzo quarto quinto sesto settimo ottauo nono decimo undecimo duodecimo",
    "ordinales12_osp": "primero segundo tercero quarto quinto sexto septimo octauo noueno dezeno onzeno dozeno",
})
# Heptameron (Pietro d'Abano, s. XIV; esotericarchives.com, ed. Peterson; usuario 2027-01-02: "pasos de una receta o de un ritual"): los círculos de
# magia ritual llevan ANILLOS DE NOMBRES que se recorren en orden. Grafías leídas de un resumen de la página (hay variantes: se prueban las dos).
DOCE.update({
    "hept_horas_dia_a": "yayn ianor nasnia salla sadedali thamur ourer thanir neron iayon abai natalon",
    "hept_horas_dia_b": "yayn ianor nasnia salla sadedali thamur ourer tamic neron iayon abay natalon",
    "hept_horas_noche_a": "beron barol thanu athir mathon rana netos tafrac sassur aglo calerna salam",
    "hept_horas_noche_b": "beron barol thami athar mathon rana netos tafrac saffur aglo caleruа salam".replace("а", "a"),
})
# 2.º círculo (12 nombres) en PRIMAVERA: 3 ángeles del día + estación (Talui) + 4 ángeles de la estación + cabeza del signo + tierra, sol, luna
_VER = "talui caracasa core amatiel commissoros spugliguel amaday abraym agusita"
for _dia, _ang in (("domingo", "michael dardiel huratapel"), ("lunes", "gabriel michael samael"), ("martes", "samael satael amabiel"),
                   ("miercoles", "raphael miel seraphiel"), ("jueves", "sachiel castiel asasiel"), ("viernes", "anael rachiel sachiel"),
                   ("sabado", "cassiel machatan uriel")):
    DOCE[f"hept_circulo_ver_{_dia}"] = f"{_ang} {_VER}"
OCHO = dict(RU.OCHO); OCHO.update(RU.OCHO2); OCHO.update(RU.OCHO3)
OCHO["hept_angeles7_mas_dios"] = "michael gabriel samael raphael sachiel anael cassiel adonay"   # 7 ángeles de los días + un nombre divino (8)
OCHO.update({
    "numeros8_it": "uno due tre quattro cinque sei sette otto",
    "ordinales8_la": "primus secundus tertius quartus quintus sextus septimus octauus",
})
DOCE = {k: " ".join(normalize_words(v)) for k, v in DOCE.items() if len(normalize_words(v)) == 12}
OCHO = {k: " ".join(normalize_words(v)) for k, v in OCHO.items() if len(normalize_words(v)) == 8}


def G_de(lbls, esq, quita, sin_s=False):
    out = []
    for x in lbls:
        if sin_s and x.startswith("s."):        # usuario: "¿posible 'el X'?": la s suelta = artículo, fuera de la serie
            x = x[2:]
        g = list(R.glifos(x, esq))
        if quita and len(g) > 1 and g[0] in ALTA:
            g = g[1:]
        out.append(tuple(g))
    return out


def orden_punto(W, ini, d):
    """Lista W colocada sobre los rótulos (en orden ZL) con W[0] en el rótulo `ini` y avanzando en el sentido d (+1 = el de ZL)."""
    n = len(W)
    return [W[((i - ini) * d) % n] for i in range(n)]


# Arranques (usuario 2027-01-02: "ojo que la primera palabra no sería okodar"): la línea de puntos acaba en okodar (ZL 11). Modos de las caras:
#   okodar_ultimo: la serie empieza en la cara de AL LADO de okodar y okodar es el 12.º ((ini, sentido) = (0, +1) o (10, −1));
#   okodar_fuera:  okodar es solo la MARCA; la serie son las otras 11 caras (los 11 primeros nombres de la lista), desde la de al lado;
#   okodar_primero: okodar = 1.º (como referencia).
# Centro: la línea pasa ENTRE s.air (ZL 0) y oran (ZL 7): (0, +1) o (7, −1).
ARRANQUES = {"okodar_ultimo": ((0, 1), (10, -1)), "okodar_fuera": ((0, 1), (10, -1)), "okodar_primero": ((11, 1), (11, -1)),
             "centro": ((0, 1), (7, -1)),
             # usuario 2027-01-02: el anillo MÁS INTERNO empieza en s.air ("la que empieza como una interrogación y espacio otra palabra") y sigue
             # alejándose de oran: s.air, soear, cpheey, okodar, oepchod, s.acthhy, osar, oran → UNA sola orientación
             "centro_sair": ((0, 1),)}


def coste_punto(G, W, oris):
    return min((R.ajusta(G, orden_punto(W, ini, d)), (ini, d)) for ini, d in oris)


def prueba(G, W, oris, rng, nperm=NPERM, guard=None, corta=None):
    """corta = k: solo los k primeros nombres (okodar_fuera: 11 caras); el nulo baraja la lista ENTERA y corta después."""
    Wc = W[:corta] if corta else W
    c, d = coste_punto(G, Wc, oris)
    n = len(Wc)
    todas = sorted(R.ajusta(G, orden_punto(Wc, r, dd)) for r in range(n) for dd in (1, -1))
    rango = int(1 + sum(x < c for x in todas))
    nul = []
    for _ in range(nperm):
        t = time.time()
        q = list(rng.permutation(W))
        nul.append(coste_punto(G, q[:corta] if corta else q, oris)[0])
        if guard:
            guard.after_launch(time.time() - t, lambda: False)
    nul = np.array(nul)
    return dict(coste=round(c, 1), sentido=d, rango=rango, de=len(todas), nulo=round(float(nul.mean()), 1), desv=round(float(nul.std()), 1),
                p=round(float((1 + (nul <= c).sum()) / (len(nul) + 1)), 4))


def GUARD():
    return CpuGuard(yaml.safe_load((ROOT / "config/search.yaml").read_text()).get("cpu_safety"), aux=True)


def t_real(arg):
    anillo, lista, esq, quita, sin_s = arg
    guard = GUARD()
    caras, centro = RU.rueda()
    corta = None
    if anillo.startswith("centro"):
        lbls, D = centro, OCHO
    elif anillo == "okodar_fuera":
        lbls, D, corta = caras[:11], DOCE, 11
    else:
        lbls, D = caras, DOCE
    W = D[lista].split()
    rng = np.random.default_rng(zlib.crc32(f"{anillo}{lista}{esq}{quita}{sin_s}".encode()))
    r = prueba(G_de(lbls, esq, quita, sin_s), W, ARRANQUES[anillo], rng, guard=guard, corta=corta)
    Wc = W[:corta] if corta else W
    r.update(anillo=anillo, lista=lista, esq=esq, quita=quita, sin_s=sin_s,
             lectura=" ".join(f"{a}={w}" for a, w in zip(lbls, orden_punto(Wc, *r["sentido"]))))
    return r


def t_cp(arg):
    anillo, lista, sd = arg
    guard = GUARD()
    rng = np.random.default_rng(1000 + sd)
    D = OCHO if anillo.startswith("centro") else DOCE
    W = D[lista].split()
    oris = ARRANQUES[anillo]
    ini, d = oris[sd % len(oris)]
    G = R.cifra(" ".join(orden_punto(W, ini, d)), rng, salta=float(os.environ.get("SALTA", "0.10")))
    r = prueba(G, W, oris, rng, nperm=200, guard=guard)
    return f"CP {anillo} {lista} semilla {sd} (sentido {d}): p {r['p']:.4f} rango {r['rango']}/{r['de']} sentido hallado {r['sentido']} " \
           f"coste {r['coste']} nulos {r['nulo']} ± {r['desv']}"


def t_calib(arg):
    s, lbls, lista = arg
    guard = GUARD()
    rng = np.random.default_rng(zlib.crc32(f"calib{s}{lista}".encode()))
    W = DOCE[lista].split()
    r = prueba(G_de(lbls, "glyph", False), W, ARRANQUES["okodar_ultimo"], rng, nperm=200, guard=guard)
    return s, lista, r["p"], r["rango"]


def main():
    modo = sys.argv[1] if len(sys.argv) > 1 else "real"
    if modo == "cp":
        tareas = [(a, l, sd) for a, l in (("okodar_ultimo", "meses_la"), ("okodar_ultimo", "signos_it"), ("okodar_ultimo", "numeros12_la"), ("centro_sair", "vientos8_la"),
                                          ("centro_sair", "horas_canonicas"), ("centro", "planetas8_la")) for sd in range(1, 5)]
        with Pool(NPROC) as p:
            for r in p.imap_unordered(t_cp, tareas):
                print(r, flush=True)
        return
    if modo == "calib":
        import rotulos_caras_control as RC
        ref = RC.pool_ref()
        rng = np.random.default_rng(7)
        juegos = [RC.juego(ref, rng, True)[0] for _ in range(12)]
        tareas = [(s, j, l) for s, j in enumerate(juegos) for l in DOCE]
        with Pool(NPROC) as p:
            res = p.map(t_calib, tareas)
        json.dump(res, open(ROOT / "results/punto_rueda_calib.json", "w"))
        o = ["# E130a · Calibración: juegos falsos de 12 rótulos (vecinos parecidos), arranque fijo junto a su rótulo 12 (como okodar_ultimo), glyph, 200 órdenes", "",
             f"{len(DOCE)} listas de 12 × 12 juegos = {len(res)} pruebas; p ≤ 0,05 en {sum(r[2] <= 0.05 for r in res)} "
             f"({100 * np.mean([r[2] <= 0.05 for r in res]):.1f} %); rango 1 (el punto es la mejor de 24) en {sum(r[3] == 1 for r in res)}.", "",
             "Listas con p ≤ 0,05 por juego: " + ", ".join(str(sum(r[2] <= 0.05 for r in res if r[0] == s)) for s in range(12))]
        (ROOT / "results/punto_rueda_calib.md").write_text("\n".join(o) + "\n")
        print("\n".join(o))
        return
    JL = ROOT / "results/punto_rueda.jsonl"
    hechos = set()
    if JL.exists():
        hechos = {(r["anillo"], r["lista"], r["esq"], r["quita"], r["sin_s"]) for r in map(json.loads, open(JL))}
    tareas = [(a, l, e, q, ss) for a, D in (("centro_sair", OCHO), ("centro", OCHO), ("okodar_ultimo", DOCE), ("okodar_fuera", DOCE), ("okodar_primero", DOCE))
              for l in D for e in ("glyph", "eva") for q in (False, True) for ss in ((False, True) if a.startswith("centro") else (False,))
              if (a, l, e, q, ss) not in hechos]
    print(f"{len(hechos)} hechas, {len(tareas)} por hacer", flush=True)
    with Pool(NPROC) as p:
        for r in p.imap_unordered(t_real, tareas):
            with open(JL, "a") as f:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
            print(f"{r['anillo']} {r['lista']:22s} {r['esq']:5s} {'sin' if r['quita'] else 'con'}{' sin_s' if r['sin_s'] else ''}: p {r['p']:.4f} rango {r['rango']}/{r['de']} "
                  f"sentido {r['sentido']}", flush=True)
    resumen()


def resumen():
    res = [json.loads(x) for x in open(ROOT / "results/punto_rueda.jsonl")]
    res.sort(key=lambda r: (r["p"], r["rango"]))
    n = len(res)
    o = ["# E130a · La línea de puntos marca el ARRANQUE: series de 12 (caras, desde la cara de al lado de okodar; okodar último, fuera o primero) y de 8 (anillo más interno: centro_sair = desde s.air alejándose de oran, 1 orientación; centro = los 2 sentidos)", "",
         "Arranque fijo en el rótulo que señala la línea de puntos, 2 sentidos. p = frente a 400 órdenes al azar de la misma lista (arranque fijo "
         "también); rango = puesto de la orientación del punto entre todas las rotaciones de la lista real (por azar, rango 1 en 1 de cada 12 pruebas).", "",
         f"{n} pruebas; p ≤ 0,05 en {sum(r['p'] <= 0.05 for r in res)} (por azar ≈ {0.05 * n:.1f}); p ≤ 0,01 en {sum(r['p'] <= 0.01 for r in res)} "
         f"(≈ {0.01 * n:.1f}); rango 1 en {sum(r['rango'] == 1 for r in res)} (≈ {n / 12:.1f}). Calibración con juegos falsos: `results/punto_rueda_calib.md`.", "",
         "| anillo | lista | esquema | letra alta | s suelta | p | rango | sentido | coste | nulos | lectura (rótulo = nombre) |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in res:
        o.append(f"| {r['anillo']} | {r['lista']} | {r['esq']} | {'quitada' if r['quita'] else 'puesta'} | {'fuera' if r.get('sin_s') else ''} | {r['p']:.4f} | {r['rango']}/{r['de']} | "
                 f"{'ZL' if r['sentido'][1] == 1 else 'contrario'} | {r['coste']} | {r['nulo']} ± {r['desv']} | {r['lectura']} |")
    (ROOT / "results/punto_rueda.md").write_text("\n".join(o) + "\n")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "resumen":
        resumen()
    else:
        main()
