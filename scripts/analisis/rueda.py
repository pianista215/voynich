"""E128 · ATAQUE A LA RUEDA DE f67r2 (usuario 2026-12-30: "me centraría en si somos capaces de atacar esa colección del círculo. Con conceptos, nombres,
signos, constelaciones, cualquier cosa. Si sacáramos eso el resto saldría solo").
La rueda tiene 12 caras (lunas) con un rótulo cada una y, en el centro, 8 palabras alrededor de una ESTRELLA DE 8 PUNTAS (rosa de los vientos), empezando a
las 9 en punto, donde sale una línea de puntos. Idea: UNA SOLA clave (glifo → letra o nulo; letras que el escriba se salta) debe leer A LA VEZ las 12 caras
como una lista de 12 nombres en orden circular y las 8 del centro como una lista de 8 en orden circular. Lo conjunto da mucha más potencia que cada lista
por separado (E126b/E127c: con 12 rótulos sueltos la prueba no discrimina).
Listas de 12: meses (13 lenguas), signos (7), 12 vientos de Isidoro (la), apóstoles (la, it). Listas de 8: 8 vientos (it, ca, oc, la), 7 planetas + tierra
(orden caldeo, la/it) y días de la semana + domingo repetido no (solo 7: fuera).
Búsqueda: para cada lista A (12) se toman las 3 mejores orientaciones (de 24) ajustando solo las caras; para cada lista B (8), las 3 mejores (de 16) solo con
el centro; después el ajuste CONJUNTO (misma clave) de las 9 combinaciones. Estadístico: coste conjunto − (coste caras + coste centro) por separado =
lo que cuesta COMPARTIR la clave (pequeño si las dos listas son la lectura verdadera). Nulo: listas A y B barajadas (mismo procedimiento).
Control positivo (revisar antes de lanzar, decisión 15): pares reales (meses + vientos de la misma lengua) cifrados con claves verbosas al azar
(`rotulos.cifra`), largos reales de las listas.
Uso: nice -n 10 .venv/bin/python scripts/analisis/rueda.py control | real | nulo  -> results/rueda_*.md
"""
import itertools
import json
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
from voynich.gpu.safety import CpuGuard  # noqa: E402
from voynich.langmodel import normalize_words  # noqa: E402
from voynich.search import pages  # noqa: E402

DOCE = {f"meses_{k}": v for k, v in R.MESES.items()}
DOCE.update({f"signos_{k}": v for k, v in R.SIGNOS.items()})
DOCE.update({
    # Isidoro, Etym. XIII.11, en orden de la rosa (E, SE… en el sentido de las agujas vistas desde el norte arriba): subsolano, euro, euroaustro, austro,
    # austroafrico, africo, favonio, coro, circio, septentrion, aquilon, vulturno
    "vientos12_la": "subsolanus eurus euroauster auster austroafricus africus fauonius corus circius septentrio aquilo uulturnus",
    "apostoles_la": "petrus andreas iacobus iohannes philippus bartholomaeus thomas matthaeus iacobus simon iudas matthias",
    "apostoles_it": "piero andrea iacopo giovanni filippo bartolomeo tomaso matteo iacopo simone giuda mattia",
})
OCHO = {
    "vientos8_it": "tramontana greco levante scirocco ostro libeccio ponente maestro",
    "vientos8_ca": "tramuntana gregal llevant xaloc migjorn garbi ponent mestral",
    "vientos8_oc": "tramontana grec levant eissalot miegjorn labech ponent mistral",
    "vientos8_la": "septentrio aquilo subsolanus eurus auster africus fauonius corus",
    "planetas8_la": "saturnus iupiter mars sol uenus mercurius luna terra",
    "planetas8_it": "saturno giove marte sole venere mercurio luna terra",
}
# E128d (usuario 2026-12-30: "Santas… reglas de matemáticas… música… ciudades. Prueba todo lo que se te ocurra"). Solo listas con ORDEN FIJO de la época
# (sin orden, 12 palabras cualesquiera encajan con cualquier cosa). LISTAS=amplia las añade; salidas con sufijo _amplia.
DOCE2 = {
    "dioses_manilio": "pallas uenus phoebus mercurius iuppiter ceres uulcanus mars diana uesta iuno neptunus",   # Astronomica II, por signos desde Aries
    "dioses_ennio": "iuno uesta minerua ceres diana uenus mars mercurius iouis neptunus uulcanus apollo",       # verso de Ennio (Dii Consentes)
    "casas_la": "uita lucrum fratres genitor nati ualetudo uxor mors pietas regnum benefacta carcer",          # verso de las 12 casas
    "horas12_la": "prima secunda tertia quarta quinta sexta septima octaua nona decima undecima duodecima",
    "numeros12_la": "unus duo tres quattuor quinque sex septem octo nouem decem undecim duodecim",
    "numeros12_it": "uno due tre quattro cinque sei sette otto noue dieci undici dodici",
    "tribus_la": "ruben simeon leui iuda dan nephthali gad aser issachar zabulon ioseph beniamin",              # Gen 49
    "piedras_la": "iaspis sapphirus chalcedonius smaragdus sardonyx sardius chrysolithus beryllus topazius chrysoprasus hyacinthus amethystus",  # Ap 21
    "frutos_la": "caritas gaudium pax patientia benignitas bonitas longanimitas mansuetudo fides modestia continentia castitas",  # Gal 5,22 Vulgata
    "martires_canon": "linus cletus clemens xystus cornelius cyprianus laurentius chrysogonus iohannes paulus cosmas damianus",  # Communicantes
    "apostoles_canon": "petrus paulus andreas iacobus iohannes thomas iacobus philippus bartholomaeus matthaeus simon thaddaeus",  # Communicantes
    "profetas_la": "osee ioel amos abdias ionas michaeas nahum habacuc sophonias aggaeus zacharias malachias",  # 12 menores, Vulgata
    "cesares_la": "caesar augustus tiberius caligula claudius nero galba otho uitellius uespasianus titus domitianus",
}
OCHO2 = {
    "horas_canonicas": "matutinum laudes prima tertia sexta nona uesperae completorium",
    "luna_isidoro": "interlunium bicornis sectilis dimidia plena dimidia sectilis bicornis",                    # Etym. III.54-55
    "figuras_isidoro": "diametra quadrata trigona hexagona asyndeta simul superferens superfertur",              # Etym. III, "Expositio figurarum" (aspectos)
    "partes_oracion": "nomen pronomen uerbum aduerbium participium coniunctio praepositio interiectio",           # Donato
    "vicios_casiano": "gula fornicatio filargyria ira tristitia acedia cenodoxia superbia",
    "tonos_musica": "dorius hypodorius phrygius hypophrygius lydius hypolydius mixolydius hypomixolydius",
    "santos_nobis": "iohannes stephanus matthias barnabas ignatius alexander marcellinus petrus",               # Nobis quoque (canon)
    "santas_canon": "maria felicitas perpetua agatha lucia agnes caecilia anastasia",                           # María + las 7 del canon
    "santas_letania": "maria magdalena agatha lucia agnes caecilia catharina anastasia",                        # letanía de los santos
    "artes_filosofia": "philosophia grammatica rhetorica dialectica arithmetica musica geometria astronomia",
    "numeros8_la": "unus duo tres quattuor quinque sex septem octo",
    "algorismo": "additio subtractio mediatio duplatio multiplicatio diuisio progressio radix",                 # Sacrobosco sin numeratio
}
# E128g (usuario 2026-12-30: "El Hermes trimegisto y todos estos… que les gustaba tanto a los alquimistas… elementos estilo oro plata"). Alquimia y
# listas de 7 (con 7 nombres, una de las 8 palabras del centro queda LIBRE: se prueban los 8 huecos, también en el nulo).
DOCE3 = {
    "procesos_ripley": "calcinatio solutio separatio coniunctio putrefactio congelatio cibatio sublimatio fermentatio exaltatio multiplicatio proiectio",
    # usuario: "Incluso viento fuego aire esta clase de cosas": elemento de cada signo desde Aries (triplicidades) y cualidad (móvil, fijo, común)
    "elementos12_la": "ignis terra aer aqua ignis terra aer aqua ignis terra aer aqua",
    "elementos12_it": "fuoco terra aria acqua fuoco terra aria acqua fuoco terra aria acqua",
    "cualidad12_la": "mobile fixum commune mobile fixum commune mobile fixum commune mobile fixum commune",
}
OCHO3 = {
    "elementos_cualidades": "ignis calidum aer humidum aqua frigidum terra siccum",     # rota: cada cualidad entre los dos elementos que la comparten
    "elementos_humores": "ignis cholera aer sanguis aqua phlegma terra melancholia",
    "elementos_cualidades_it": "fuoco caldo aria umido acqua freddo terra secco",
}
SIETE = {
    "metales7": "plumbum stannum ferrum aurum cuprum argentumuiuum argentum",           # Saturno … Luna (orden caldeo)
    "planetas7_la": "saturnus iupiter mars sol uenus mercurius luna",
    "planetas7_it": "saturno giove marte sole venere mercurio luna",
    "dias7_la": "solis lunae martis mercurii iouis ueneris saturni",
    "dias7_it": "domenica lunedi martedi mercoledi giovedi venerdi sabato",
    "artes7": "grammatica rhetorica dialectica arithmetica musica geometria astronomia",
    "dones7": "sapientia intellectus consilium fortitudo scientia pietas timor",            # Is 11,2
    "virtudes7": "fides spes caritas prudentia iustitia fortitudo temperantia",
    "pecados7": "superbia auaritia luxuria ira gula inuidia acedia",                        # SALIGIA
    "sacramentos7": "baptismus confirmatio eucharistia paenitentia unctio ordo matrimonium",
    "santas7_canon": "felicitas perpetua agatha lucia agnes caecilia anastasia",            # Nobis quoque
    "iglesias7": "ephesus smyrna pergamus thyatira sardis philadelphia laodicia",           # Ap 1,11
}
import os
SUF = ""
NUEVAS = set()
if os.environ.get("LISTAS") == "amplia":
    DOCE.update(DOCE2); OCHO.update(OCHO2); SUF = "_amplia"
elif os.environ.get("LISTAS") == "alquimia":   # solo las parejas con al menos una lista NUEVA (las demás ya están en _amplia)
    DOCE.update(DOCE2); DOCE.update(DOCE3); OCHO.update(OCHO2); OCHO.update(OCHO3); OCHO.update(SIETE); SUF = "_alquimia"
    NUEVAS = set(DOCE3) | set(OCHO3) | set(SIETE)
TOP = 3
SALTA = float(os.environ.get("SALTA", "0.10"))   # control: letras saltadas (0,35 ≈ largo de los rótulos reales, abreviados)
LIGAS = int(os.environ.get("LIGAS", "0"))        # E128f: bigramas escritos con un solo glifo en el control
PARTE = float(os.environ.get("PARTE", "0"))      # E128f: glifos leídos partidos en dos en el control
if R.PERMISIVO:
    SUF += "_perm"


def rueda():
    P = pages()
    L = [l for t, l in P["f67r2"].items if t == "L"]
    caras, centro = L[19:31], L[31:39]
    assert caras[0] == "qotoear" and caras[-1] == "okodar" and centro[0] == "s.air" and centro[-1] == "oran", (caras, centro)
    return caras, centro


def orient(W):
    n = len(W)
    if n == 7:   # 7 nombres para 8 palabras: hueco en la posición h (r codifica r + 100·h)
        out = []
        for d in (1, -1):
            for r in range(7):
                base = [W[(r + d * k) % 7] for k in range(7)]
                for h in range(8):
                    out.append((d, r + 100 * h, base[:h] + [None] + base[h:]))
        return out
    return [(d, r, [W[(r + d * k) % n] for k in range(n)]) for d in (1, -1) for r in range(n)]


def aj(G, W):
    """rotulos.ajusta sin las palabras libres (None)."""
    return R.ajusta([g for g, w in zip(G, W) if w is not None], [w for w in W if w is not None])


def nombre9(W, o):
    r = o[1] % 100
    return f"{W[r]} {'→' if o[0] == 1 else '←'}" + (f" (hueco {o[1] // 100 + 1})" if o[1] >= 100 else "")


def mejores(G, W):
    sc = sorted((aj(G, Wo), d, r, Wo) for d, r, Wo in orient(W))
    return sc[:TOP]


def par(GA, GB, WA, WB):
    """Mejor combinación conjunta. Devuelve (estadístico, coste conjunto, coste A, coste B, orientación A, orientación B)."""
    a = mejores(GA, WA)
    b = mejores(GB, WB)
    best = None
    for (ca, da, ra, Wa), (cb, db, rb, Wb) in itertools.product(a, b):
        cj = aj(GA + GB, Wa + Wb)
        st = cj - (ca + cb)
        if best is None or st < best[0]:
            best = (st, cj, ca, cb, (da, ra), (db, rb))
    return best


def guard():
    return CpuGuard(yaml.safe_load((ROOT / "config/search.yaml").read_text()).get("cpu_safety"), aux=True)


def tarea_real(arg):
    na, nb, esq = arg
    g = guard()
    caras, centro = rueda()
    GA = [R.glifos(x, esq) for x in caras]
    GB = [R.glifos(x, esq) for x in centro]
    t = time.time()
    r = par(GA, GB, normalize_words(DOCE[na]), normalize_words(OCHO[nb]))
    g.after_launch(time.time() - t, lambda: False)
    return na, nb, esq, r


def tarea_nulo(arg):
    na, nb, esq, s = arg
    g = guard()
    caras, centro = rueda()
    GA = [R.glifos(x, esq) for x in caras]
    GB = [R.glifos(x, esq) for x in centro]
    rng = np.random.default_rng(zlib.crc32(f"{na}{nb}{esq}{s}".encode()))
    t = time.time()
    r = par(GA, GB, list(rng.permutation(normalize_words(DOCE[na]))), list(rng.permutation(normalize_words(OCHO[nb]))))
    g.after_launch(time.time() - t, lambda: False)
    return na, nb, esq, s, r[0]


def tarea_control(arg):
    lid_a, lid_b, s, modo = arg
    g = guard()
    rng = np.random.default_rng(1000 + s)
    WA = normalize_words(DOCE[lid_a]); WB = normalize_words(OCHO[lid_b])
    ra, rb = int(rng.integers(12)), int(rng.integers(8))
    textoA = " ".join(WA[(ra + k) % 12] for k in range(12)); textoB = " ".join(WB[(rb + k) % 8] for k in range(8))
    # MISMA clave para las dos listas: se cifra el texto unido y se parte
    G = R.cifra(textoA + " " + textoB, rng, salta=SALTA, ligas=LIGAS, parte=PARTE)
    GA, GB = G[:12], G[12:]
    t = time.time()
    if modo == "verdad":
        r = par(GA, GB, WA, WB)
        ok = r[4] == (1, ra) and r[5] == (1, rb)
        nul = np.array([par(GA, GB, list(rng.permutation(WA)), list(rng.permutation(WB)))[0] for _ in range(40)])
        ok = (ok, float(np.mean(nul <= r[0])), float(np.mean([len(x) for x in G])))
    else:     # misma cifra, lista B equivocada (otra lengua u otro concepto): ¿el estadístico distingue?
        otra = {"vientos8_it": "planetas8_it", "vientos8_ca": "planetas8_la", "vientos8_la": "planetas8_la"}[lid_b]
        r = par(GA, GB, WA, normalize_words(OCHO[otra]))
        ok = None
    g.after_launch(time.time() - t, lambda: False)
    return lid_a, lid_b, s, modo, r[0], ok


def main():
    modo = sys.argv[1]
    if modo == "control":
        args = [(a, b, s, m) for a, b in (("meses_it", "vientos8_it"), ("meses_ca", "vientos8_ca"), ("meses_la", "vientos8_la"))
                for s in range(4) for m in ("verdad", "falsa")]
        with Pool(4) as p:
            res = p.map(tarea_control, args)
        o = ["# E128 · Control positivo del ataque a la rueda (12 + 8 con la misma clave verbosa al azar)", "",
             f"Letras saltadas: {SALTA}. Ligaduras (bigrama = 1 glifo): {LIGAS}. Glifos partidos en dos: {PARTE}. Alineamiento permisivo: {R.PERMISIVO}.", "",
             "| listas | semilla | largo medio (glifos) | estadístico con las listas verdaderas | ¿orientaciones correctas? | p (40 barajadas) | estadístico con lista B equivocada |",
             "|---|---|---|---|---|---|---|"]
        for a, b in (("meses_it", "vientos8_it"), ("meses_ca", "vientos8_ca"), ("meses_la", "vientos8_la")):
            for s in range(4):
                v = [x for x in res if x[0] == a and x[2] == s and x[3] == "verdad"][0]
                f = [x for x in res if x[0] == a and x[2] == s and x[3] == "falsa"][0]
                o.append(f"| {a} + {b} | {s} | {v[5][2]:.1f} | {v[4]:.1f} | {'sí' if v[5][0] else 'NO'} | {v[5][1]:.3f} | {f[4]:.1f} |")
        (ROOT / f"results/rueda_control_s{int(SALTA*100)}{f'_l{LIGAS}' if LIGAS else ''}{f'_p{int(PARTE*100)}' if PARTE else ''}{SUF}.md").write_text("\n".join(o) + "\n")
        print("\n".join(o))
    elif modo == "real":
        args = [(a, b, e) for a in DOCE for b in OCHO for e in ("glyph", "eva") if not NUEVAS or a in NUEVAS or b in NUEVAS]
        with Pool(4) as p:
            res = p.map(tarea_real, args)
        json.dump([(a, b, e, list(map(lambda x: x if not isinstance(x, tuple) else list(x), r))) for a, b, e, r in res],
                  open(ROOT / f"results/rueda_real{SUF}.json", "w"), indent=0)
        res.sort(key=lambda x: x[3][0])
        o = ["# E128 · Ataque a la rueda de f67r2: 12 caras + 8 del centro con UNA clave", "",
             "Estadístico = coste de compartir la clave (conjunto − por separado); cuanto MÁS BAJO, mejor encajan las dos listas a la vez.", "",
             "| lista 12 (caras) | lista 8 (centro) | esquema | estadístico | conjunto | caras | centro | cara de las 9 = | centro de las 9 = |", "|---|---|---|---|---|---|---|---|---|"]
        for a, b, e, (st, cj, ca, cb, oa, ob) in res[:40]:
            WA = normalize_words(DOCE[a]); WB = normalize_words(OCHO[b])
            o.append(f"| {a} | {b} | {e} | {st:.1f} | {cj:.1f} | {ca:.1f} | {cb:.1f} | {nombre9(WA, oa)} | {nombre9(WB, ob)} |")
        (ROOT / f"results/rueda_real{SUF}.md").write_text("\n".join(o) + "\n")
        print("\n".join(o))
    elif modo == "nulo":
        NN = int(os.environ.get("NN", "100"))
        real = {(a, b, e): r for a, b, e, r in json.load(open(ROOT / f"results/rueda_real{SUF}.json"))}
        args = [(a, b, e, s) for (a, b, e) in real for s in range(NN)]
        with Pool(4) as p:
            res = p.map(tarea_nulo, args, chunksize=20)
        nul = {}
        for a, b, e, s, st in res:
            nul.setdefault((a, b, e), []).append(st)
        filas = []
        for k, r in real.items():
            v = np.array(nul[k])
            filas.append((float(np.mean(v <= r[0])), k, r, float(v.mean()), float(v.std())))
        filas.sort(key=lambda x: (x[0], x[2][0]))
        json.dump([(p_, list(k), r, m, sd) for p_, k, r, m, sd in filas], open(ROOT / f"results/rueda_nulo{SUF}.json", "w"), indent=0)
        ps = np.array([f[0] for f in filas])
        o = ["# E128 · Ataque a la rueda: p de cada pareja frente a sus listas barajadas", "",
             f"{len(filas)} parejas (lista de 12 × lista de 8 × esquema), {NN} barajadas cada una. Parejas con p ≤ 0,05: {int((ps <= 0.05).sum())} "
             f"(por azar ≈ {(int(0.05 * NN) + 1) / (NN + 1) * len(filas):.0f}); p ≤ 0,01: {int((ps <= 0.01).sum())} (≈ {(int(0.01 * NN) + 1) / (NN + 1) * len(filas):.1f}; con {NN} barajadas p = 0 ocurre por azar 1 vez de cada {NN + 1}).", "",
             "| lista 12 | lista 8 | esquema | estadístico | nulo (media ± desv.) | p | cara de las 9 = | centro de las 9 = |", "|---|---|---|---|---|---|---|---|"]
        for p_, (a, b, e), r, m, sd in filas[:30]:
            WA = normalize_words(DOCE[a]); WB = normalize_words(OCHO[b]); oa, ob = r[4], r[5]
            o.append(f"| {a} | {b} | {e} | {r[0]:.1f} | {m:.1f} ± {sd:.1f} | {p_:.3f} | {nombre9(WA, oa)} | {nombre9(WB, ob)} |")
        (ROOT / f"results/rueda_nulo{SUF}.md").write_text("\n".join(o) + "\n")
        print("\n".join(o))


if __name__ == "__main__":
    main()
