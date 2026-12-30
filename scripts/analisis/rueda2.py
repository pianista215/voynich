"""E128h · Rueda de f67r2, tandas nuevas con caché (usuario 2026-12-30):
  - "hermes": "aunque no encaje porque son 15 prueba subconjuntos" → las 15 estrellas de Hermes (Agrippa I.32, "the doctrine of Hermes, and Thebit"),
    sus 15 piedras y sus 15 hierbas, en orden; se prueban TODAS las ventanas de 12 (caras) o de 8 (centro) nombres SEGUIDOS (lista circular de 15).
    Subconjuntos sueltos no: C(15,12) = 455 y C(15,8) = 6435 posibilidades encajan con cualquier cosa.
  - "lenguas": "prueba en otros idiomas… checo, francés, occitano, alemán del sur…" → meses, signos y números 1-12 frente a números 1-8, vientos,
    rueda de elementos, planetas, días y metales, SIEMPRE de la misma lengua (fr, oc, ca, osp, cs_old, alemán del sur, it, enm, dum).
Mismo método que `rueda.py` (top 3 orientaciones por lista, ajuste conjunto de las 9 combinaciones, estadístico = coste de compartir la clave), pero las mejores
orientaciones de cada lista (real o barajada con la semilla s) se calculan UNA vez y se reutilizan en todas sus parejas. Nulo: NN barajadas por lista.
Listas de 7 → una palabra del centro libre (8 huecos); de 15 → ventanas. El nulo hace lo mismo.
  - "dia" (E128j, usuario: "fases del día (amanecer, atardecer, noche…)" y "grados de sabiduría (ignorante…)"): las 17 partes del día de Censorino
    (De die natali 24, círculo de medianoche a medianoche) en ventanas de 12 y de 8; las 3 del día + 7 de la noche de Isidoro (Etym. V.30-31, 10 en
    círculo → ventanas de 8) y las 7 de la noche solas; grados: clero de Isidoro (VII.12, 9 → ventanas de 8), las 7 órdenes, edades (XI.2, 6 + senium),
    los 7 grados del alma de Agustín (De quantitate animae 33) y la escala de Llull (De ascensu et descensu intellectus, 8), de memoria; los 9 coros
    angélicos (Dionisio). Las nuevas de 8/7/ventana contra TODAS las de 12; Censorino@12 contra todas las de 8.
  - "alquimia": las parejas de E128g (listas nuevas de alquimia, elementos y de 7), aquí por ser mucho más rápido que `rueda.py nulo`.
Uso: TANDA=alquimia|hermes|lenguas|dia NN=50 nice -n 10 .venv/bin/python scripts/analisis/rueda2.py -> results/rueda2_<tanda>.md/.json
"""
import itertools
import json
import os
import sys
import time
import zlib
from multiprocessing import Pool
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/analisis"))
os.environ.setdefault("LISTAS", "alquimia")   # para tener en RU.DOCE/RU.OCHO todas las listas latinas e italianas
import rotulos as R  # noqa: E402
import rueda as RU  # noqa: E402
from voynich.langmodel import normalize_words  # noqa: E402

TANDA = os.environ.get("TANDA", "hermes")
NN = int(os.environ.get("NN", "50"))
TOP = 3

HERMES = {   # Agrippa, De occulta philosophia I.32 (esotericarchives.com, trad. 1651), en su orden
    "estrellas15": "algol pleiades aldebaran capella sirius procyon regulus alkaid algorab spica arcturus alphecca antares uega algedi",
    "piedras15": "adamas crystallus carbunculus sapphirus beryllus achates granatus magnes onyx smaragdus iaspis topazius sardonyx chrysolithus chalcedonius",
    "hierbas15": "elleborus feniculum carduus marrubium sauina calendula chelidonia cichorium lappa saluia plantago rosmarinus aristolochia cichorium maiorana",
}

DIA = {   # E128j (fuentes: data/raw/censorinus, data/raw/isidoro_luna (V no; III), data/raw/isidoro_7, data/raw/isidoro_11; thelatinlibrary.com)
    "censorino17": "medianox demedianocte gallicinium conticinium antelucem diluculum mane admeridiem meridies demeridie suprema uespera crepusculum "
                   "primaface concubium intempesta admediamnoctem",
    "dianoche10_isidoro": "mane meridies suprema uesper crepusculum conticinium intempestum gallicinium matutinum diluculum",
    "noche7_isidoro": "uesper crepusculum conticinium intempestum gallicinium matutinum diluculum",
    "clero9_isidoro": "ostiarius psalmista lector exorcista acolythus subdiaconus diaconus presbyter episcopus",
    "ordenes7": "ostiarius lector exorcista acolythus subdiaconus diaconus presbyter",
    "edades7_isidoro": "infantia pueritia adolescentia iuuentus grauitas senectus senium",
    "grados_alma7": "animatio sensus ars uirtus tranquillitas ingressio contemplatio",
    "escala_llull8": "lapis flamma planta brutum homo caelum angelus deus",
    "coros9": "seraphim cherubim throni dominationes uirtutes potestates principatus archangeli angeli",
}

# Por lengua: 12 (caras) y 8/7 (centro). Grafías de la época en lo posible; checo con dígrafos de h. 1400 como su corpus (č→cz ř→rz š→ss ž→z v→w).
L12 = {
    "fr": {"meses": R.MESES["fr"], "signos": R.SIGNOS["fr"], "numeros": "un deux trois quatre cinq six sept huit neuf dix onze douze"},
    "oc": {"meses": R.MESES["oc_zodiaco"], "numeros": "un dos tres quatre cinc sieis set ueit nou detz onze dotze"},
    "ca": {"meses": R.MESES["ca"], "signos": R.SIGNOS["ca"], "numeros": "u dos tres quatre cinc sis set uuyt nou deu onze dotze"},
    "osp": {"meses": R.MESES["osp"], "signos": R.SIGNOS["osp"], "numeros": "uno dos tres quatro cinco seys siete ocho nueue diez onze doze"},
    "cs_old": {"meses": R.MESES["cs_old"], "signos": "beran byk blizenci rak lew panna wahy sstir strzelec kozoroh wodnarz ryby",
               "numeros": "jeden dwa trzi cztyrzi pyet ssest sedm osm dewiet desset jedenadcte dwanadcte"},
    "sur": {"meses": R.MESES["gmh"], "signos": R.SIGNOS["gmh"], "numeros": "ains zway drew vier funff sechs siben acht newn zehen ainlif zwelf"},
    "it": {"meses": R.MESES["it"], "signos": R.SIGNOS["it"], "numeros": "uno due tre quattro cinque sei sette otto noue dieci undici dodici"},
    "enm": {"meses": R.MESES["enm"], "signos": R.SIGNOS["enm"], "numeros": "oon two thre foure fyue sixe seuen eighte nyne ten eleuen twelue"},
    "dum": {"meses": R.MESES["dum"], "numeros": "een twee drie uier uijf ses seuen acht neghen tien elf twaelf"},
}
L8 = {
    "fr": {"planetas7": "saturne iupiter mars soleil uenus mercure lune", "dias7": "diemenche lundi mardi mercredi ieudi uendredi samedi",
           "metales7": "plomb estain fer or cuiure uifargent argent", "elementos8": "feu chaut air moiste eaue froit terre sec"},
    "oc": {"planetas7": "saturn iupiter mars solelh uenus mercuri luna", "dias7": "dimenge diluns dimars dimecres dijous diuendres dissapte",
           "metales7": "plom estanh fer aur coure argentuiu argent", "elementos8": "foc caut aire umit aiga freg terra sec",
           "vientos8": RU.OCHO["vientos8_oc"]},
    "ca": {"planetas7": "saturn iupiter mars sol uenus mercuri lluna", "dias7": "diumenge dilluns dimarts dimecres dijous diuendres dissabte",
           "metales7": "plom estany ferro or coure argentuiu argent", "elementos8": "foc calt ayre humit aygua fret terra sec",
           "vientos8": RU.OCHO["vientos8_ca"]},
    "osp": {"planetas7": "saturno iupiter mars sol uenus mercurio luna", "dias7": "domingo lunes martes miercoles iueues uiernes sabado",
            "metales7": "plomo estanno fierro oro cobre azogue plata", "elementos8": "fuego caliente ayre humido agua frio tierra seco"},
    "cs_old": {"planetas7": "saturn jupiter mars slunce wenus merkur miesiec", "dias7": "nediele pondielie uterek strzieda cztwrtek patek sobota",
               "metales7": "olowo cyn zelezo zlato med rtut strzibro", "elementos8": "ohen teply wzduch wlhky woda studeny zemie suchy"},
    "sur": {"planetas7": "saturnus iupiter mars sunne uenus mercurius mon", "dias7": "suntag mentag erichtag mittwoch pfinztag freitag samstag",
            "metales7": "pley zin eysen gold kupfer quecksilber silber", "elementos8": "fewr hais luft feucht wasser kalt erd trucken"},
    "it": {"planetas7": RU.SIETE["planetas7_it"], "dias7": RU.SIETE["dias7_it"], "metales7": "piombo stagno ferro oro rame argentouiuo argento",
           "elementos8": RU.OCHO3["elementos_cualidades_it"], "vientos8": RU.OCHO["vientos8_it"]},
    "enm": {"planetas7": "saturne iupiter mars sonne uenus mercurie mone", "dias7": "sonday monday tewesday wednesday thursday friday saterday",
            "metales7": "leed tyn iren gold coper quyksiluer siluer", "elementos8": "fyr hoot eyr moyst water cold erthe drye"},
    "dum": {"planetas7": "saturnus iupiter mars sonne uenus mercurius mane", "dias7": "sonnendach maendach dinxendach woensdach donderdach uridach saterdach",
            "metales7": "loot tin yser gout coper quicsiluer siluer", "elementos8": "uier heet lucht vochte water cout eerde droghe"},
}


def listas_y_parejas():
    """Devuelve ({id: (palabras, huecos)}, [(id caras, id centro)])."""
    L, P = {}, []
    if TANDA == "hermes":
        for k, v in HERMES.items():
            L[k + "@12"] = (normalize_words(v), 12); L[k + "@8"] = (normalize_words(v), 8)
        for k, v in RU.DOCE.items():
            L[k + "@12"] = (normalize_words(v), 12)
        for k, v in RU.OCHO.items():
            L[k + "@8"] = (normalize_words(v), 8)
        for a in [x for x in L if x.endswith("@12")]:
            for b in [x for x in L if x.endswith("@8")]:
                if a.split("@")[0] in HERMES or b.split("@")[0] in HERMES:
                    P.append((a, b))
    elif TANDA == "dia":
        for k, v in RU.DOCE.items():
            L[k + "@12"] = (normalize_words(v), 12)
        for k, v in RU.OCHO.items():
            L[k + "@8"] = (normalize_words(v), 8)
        L["censorino17@12"] = (normalize_words(DIA["censorino17"]), 12)
        nuevas8 = []
        for k, v in DIA.items():
            L[k + "@8"] = (normalize_words(v), 8); nuevas8.append(k + "@8")
        P = [(a, b) for a in L if a.endswith("@12") for b in nuevas8]
        P += [("censorino17@12", b) for b in L if b.endswith("@8") and b not in nuevas8]
    elif TANDA == "alquimia":   # E128g: solo las parejas con alguna lista nueva (alquimia, elementos, listas de 7)
        for k, v in RU.DOCE.items():
            L[k + "@12"] = (normalize_words(v), 12)
        for k, v in RU.OCHO.items():
            L[k + "@8"] = (normalize_words(v), 8)
        P = [(a + "@12", b + "@8") for a in RU.DOCE for b in RU.OCHO if a in RU.NUEVAS or b in RU.NUEVAS]
    else:
        for lg in L12:
            for k, v in L12[lg].items():
                L[f"{k}_{lg}@12"] = (normalize_words(v), 12)
            for k, v in L8[lg].items():
                L[f"{k}_{lg}@8"] = (normalize_words(v), 8)
            P += [(f"{a}_{lg}@12", f"{b}_{lg}@8") for a in L12[lg] for b in L8[lg]]
    for k, (w, n) in L.items():
        assert len(w) in (n, n - 1) or len(w) > n, (k, len(w), n)
    return L, P


def orient(W, n):
    """Ordenaciones candidatas para n huecos: rotaciones y sentidos; 7 nombres → hueco libre; 15 → ventanas de n seguidos."""
    m = len(W)
    out = []
    if m == n:
        return [((d, r), [W[(r + d * k) % n] for k in range(n)]) for d in (1, -1) for r in range(n)]
    if m == n - 1:
        for d in (1, -1):
            for r in range(m):
                base = [W[(r + d * k) % m] for k in range(m)]
                for h in range(n):
                    out.append(((d, r, "hueco", h), base[:h] + [None] + base[h:]))
        return out
    for s in range(m):          # ventana de n nombres seguidos desde s (lista circular), colocada con rotación r y sentido d
        win = [W[(s + k) % m] for k in range(n)]
        for d in (1, -1):
            for r in range(n):
                out.append(((d, r, "ventana", s), [win[(r + d * k) % n] for k in range(n)]))
    return out


def mejores(G, W, n):
    sc = sorted(((RU.aj(G, Wo), o, Wo) for o, Wo in orient(W, n)), key=lambda x: x[0])
    return sc[:TOP]


def grupos(esq):
    caras, centro = RU.rueda()
    return [R.glifos(x, esq) for x in caras], [R.glifos(x, esq) for x in centro]


def baraja(W, lid, esq, s):
    if s < 0:
        return list(W)
    rng = np.random.default_rng(zlib.crc32(f"r2{lid}{esq}{s}".encode()))
    return list(rng.permutation(W))


def t_lista(arg):
    lid, esq, s = arg
    g = RU.guard()
    L, _ = listas_y_parejas()
    W, n = L[lid]
    GA, GB = grupos(esq)
    t = time.time()
    r = mejores(GA if n == 12 else GB, baraja(W, lid, esq, s), n)
    g.after_launch(time.time() - t, lambda: False)
    return (lid, esq, s), r


def t_par(arg):
    a, b, esq, s, ma, mb = arg
    g = RU.guard()
    GA, GB = grupos(esq)
    t = time.time()
    best = None
    for (ca, oa, Wa), (cb, ob, Wb) in itertools.product(ma, mb):
        st = RU.aj(GA + GB, Wa + Wb) - (ca + cb)
        if best is None or st < best[0]:
            best = (st, oa, ob, Wa, Wb)
    g.after_launch(time.time() - t, lambda: False)
    return (a, b, esq, s), best


def main():
    L, P = listas_y_parejas()
    esqs = ("glyph", "eva")
    usadas = sorted({x for p in P for x in p})
    t0 = time.time()
    with Pool(4) as pool:
        M = dict(pool.map(t_lista, [(l, e, s) for l in usadas for e in esqs for s in range(-1, NN)], chunksize=8))
        print(f"listas: {len(M)} en {time.time() - t0:.0f} s", flush=True)
        args = [(a, b, e, s, M[(a, e, s)], M[(b, e, s)]) for a, b in P for e in esqs for s in range(-1, NN)]
        R2 = dict(pool.map(t_par, args, chunksize=16))
    filas = []
    for a, b in P:
        for e in esqs:
            real = R2[(a, b, e, -1)]
            nul = np.array([R2[(a, b, e, s)][0] for s in range(NN)])
            p = (1 + np.sum(nul <= real[0])) / (NN + 1)
            filas.append((float(p), a, b, e, float(real[0]), float(nul.mean()), float(nul.std()), real[3], real[4], str(real[1]), str(real[2])))
    filas.sort(key=lambda x: (x[0], x[4]))
    json.dump(filas, open(ROOT / f"results/rueda2_{TANDA}.json", "w"), indent=0)
    ps = np.array([f[0] for f in filas])
    o = [f"# E128h · Rueda de f67r2, tanda «{TANDA}» (12 caras + 8 del centro con UNA clave)", "",
         f"{len(filas)} parejas × esquema, {NN} barajadas por lista. p ≤ 0,05: {int((ps <= 0.05).sum())} (por azar ≈ {(int(0.05 * (NN + 1) - 1) + 1) / (NN + 1) * len(filas):.0f}); "
         f"p ≤ 0,02: {int((ps <= 0.02).sum())} (≈ {(int(0.02 * (NN + 1) - 1) + 1) / (NN + 1) * len(filas):.1f}). Con {NN} barajadas la p mínima posible es {1 / (NN + 1):.3f}.", "",
         "| caras | centro | esquema | estadístico | nulo (media ± desv.) | p | caras desde las 9 (3 primeras) | centro desde las 9 (3 primeras) |",
         "|---|---|---|---|---|---|---|---|"]
    for p, a, b, e, st, m, sd, Wa, Wb, oa, ob in filas[:40]:
        fa = " ".join(str(x) if x else "·" for x in Wa[:3]); fb = " ".join(str(x) if x else "·" for x in Wb[:3])
        o.append(f"| {a} | {b} | {e} | {st:.1f} | {m:.1f} ± {sd:.1f} | {p:.3f} | {fa} | {fb} |")
    (ROOT / f"results/rueda2_{TANDA}.md").write_text("\n".join(o) + "\n")
    print("\n".join(o))


if __name__ == "__main__":
    main()
