#!/usr/bin/env python3
"""E116 · Corpus de ALEMÁN DEL SUR DEL S. XV (`fnhd`, alto alemán temprano moderno) y VÉNETO ANTIGUO (`vec`)
(usuario 2026-12-28: "Adelante añade esos también a la búsqueda con el checo").

Por qué: los desnudos en baños de 1450-1550 salen sobre todo en los "hijos de los planetas" de los libros domésticos del sur de
Alemania (Hausbuch de Wolfegg, Tubinga), en la alquimia (Konstanz, Augsburgo), en los librillos de baños (Núremberg, Baden) y,
en Italia, en el De Sphaera de Módena. Nuestro `gmh` es alemán medio de los s. XII-XIV y nuestro `it` es toscano.

Fuentes (dominio público):
  fnhd: Narrenschiff (Brant, Basilea 1494; impresión de 1499 transcrita página a página en de.wikisource, espacio Seite),
        Der Ring (Wittenwiler, Constanza h. 1408-10; ed. 1851), Des Teufels Netz (lago de Constanza h. 1420; ed. Barack 1863),
        Buch der Natur (Megenberg, Baviera h. 1350, historia natural con hierbas; ed. Pfeiffer 1861), Oswald von Wolkenstein
        (Tirol h. 1400-1445; ed. Weber 1847). (Fuera: Der Ackermann aus Böhmen; el OCR de Knieschek 1877 es malo y la ed. de 1917 es sobre todo aparato.)
  vec:  Libro di cucina del secolo XIV (recetario veneciano; ed. Frati 1899), Trattati religiosi e Libro de li exempli in antico dialetto veneziano (ed. Ulrich 1891), I monumenti del
        dialetto di Lio Mazor (autos judiciales 1312-1314; ed. Levi 1904), Poesie di Leonardo Giustinian (Venecia, s. XV; ed. Wiese 1883).
(Fuera: Navigatio sancti Brendani, ed. Novati 1892: el OCR lee la s larga como f, «mefe», «cofa».)
OCR de archive.org limpiado línea a línea con el mismo filtro que Flandes (`scripts/corpus_flandes.py`): marcas de la lengua antigua,
ninguna del idioma moderno de los editores, poca basura de OCR, sin aparato.

Uso: .venv/bin/python scripts/corpus_sur.py [--lang fnhd vec]  → data/raw/corpus/<lang>/<nombre>_limpio.txt
"""
from __future__ import annotations

import argparse
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
import corpus_flandes as cf  # noqa: E402
from voynich.fetch import wikisource_pages, wikisource_bulk  # noqa: E402
from voynich.langmodel import normalize_words  # noqa: E402

FUENTES = {
    "fnhd": {
        "ring": ("derring00kellgoog", 300_000),
        "teufels_netz": ("desteufelsnetzs00baragoog", 250_000),
        "buch_natur": ("dasbuchdernatur00pfeigoog", 250_000),
        "wolkenstein": ("diegedichteoswa00webegoog", 200_000),
    },
    "vec": {
        "cucina": ("librodicucinade00fratgoog", None),
        "trattati": ("trattatireligios00ulriuoft", None),
        "lio_mazor": ("imonumentideldi00levigoog", None),
        "giustinian": ("poesieediteedin00giusgoog", None),
    },
}
WS_FNHD = {"narrenschiff": ("Narrenschiff (Brant) 1499", 300_000)}   # de.wikisource, espacio Seite (ns 102): transcripción limpia

cf.MARCA["fnhd"] = set(
    "vnd vnnd und ich du er sy si sie wir ir jr ist was nit niht nicht dz daz das der die den dem hat hett het wol so wie als da do "
    "wann wenn uff vff uß vß ouch och auch ein eyn kein mit von vonn zů zuo ze zu jm im in sin syn sein min myn mein dir mir uns vns "
    "sol sel mag mügen ward wart hie hye wer wan noch gar gen vil vor nach".split())
cf.MODERNO["fnhd"] = set(
    "werden wird wurde wurden worden welche welcher welches welchen dieser dieses diesem diesen jedoch bereits sowie ihrer ihren ihnen "
    "anm vgl hs hss bl ausgabe handschrift handschriften seite zeile druck lies fehlt vers verse strophe jahrhundert jahrhunderts dichter "
    "gedicht gedichte herausgeber bemerkung anmerkung lesart lesarten text cod nämlich überhaupt einleitung vorrede wörterbuch "
    "les des est dans une pour the and of".split())
cf.MARCA["vec"] = set(
    "el la li lo le e et che chi de del dela dele dei in a al ala ali per con se si no non xe fo fe ha ave sì quelo quela questo zo "
    "zoè ello ella elli ele soa so cusì cussì ancora molto tuto tuti ogni lu lui ge ge' ghe uno una era sia fi fose dise dixe dito "
    "vui nui mi ti elo como sì da dal".split())
cf.MODERNO["vec"] = set(
    "della delle degli nella nelle negli sono essere essendo questa codice cod nota note pag pagg vedi cfr mss testo edizione lezione "
    "verso versi secolo dialetto veneziano veneziani veneto forma forme parola parole voce voci latino toscano glossario manoscritto "
    "carta carte intorno inoltre invece altresì perciò und der die das ist the and of".split())
GOOGLE = set("google ressource ressourcen verfügung missbrauch kostspielig nutzungsrichtlinien dominio pubblico custodi oneroso "
              "invitiamo incoraggiamo scopi materiali biblioteche digitalizzazione automatizzate".split())
cf.MODERNO["fnhd"] |= GOOGLE | set("diese thiere zeit jahre jahr jahren zwar sogar später früher nachdem während hatte hatten konnte "
                                   "könig könige leistete herzog herzogs graf grafen burg schloss urkunde urkunden".split())
cf.MODERNO["vec"] |= GOOGLE | set("trova trovasi leggesi segue seguente seguenti codici autore autori pubblicato stampa".split())
SIGLA = re.compile(r"—|\b[A-Z]{1,2}\.\s*[;,:]|\bv\.\s*$|\bvar\b")
cf.LATIN |= set("autem enim sicut quia mihi tibi eius ipse ille unde dicit dixit".split())

_orig_moderno = cf.moderno


def moderno(ws, lang):
    if lang in ("fnhd", "vec"):
        if any(w in cf.MODERNO[lang] for w in ws):
            return True
        if sum(w in cf.LATIN for w in ws) >= 2:      # citas latinas de las ediciones
            return True
        return False
    return _orig_moderno(ws, lang)


cf.moderno = moderno


def ws_paginas(prefijo: str, tope: int | None) -> list[str]:
    tit = wikisource_pages("de", prefijo, 102)
    txt = "\n".join(wikisource_bulk("de", tit))
    lineas = []
    for s in txt.splitlines():
        s = s.replace("ſ", "s").replace("ꝛ", "r")
        for a, b in (("ẽ", "en"), ("ã", "an"), ("õ", "on"), ("ũ", "un"), ("ĩ", "in"), ("ē", "en"), ("ū", "un"), ("ō", "on"), ("ā", "an")):
            s = s.replace(a, b)
        s = re.sub(r"\d+", " ", s).strip()
        if len(s.split()) >= 2:
            lineas.append(s)
    if tope:
        acu = 0
        for i, x in enumerate(lineas):
            acu += sum(c.isalpha() for c in x)
            if acu >= tope:
                return lineas[: i + 1]
    return lineas


def _modelo(lineas):
    """Trigramas de caracteres (normalizados, con espacio) con suavizado add-1: (cuentas, total)."""
    from collections import Counter
    c = Counter()
    for l in lineas:
        t = " " + " ".join(normalize_words(l)) + " "
        c.update(t[i:i + 3] for i in range(len(t) - 2))
    return c, sum(c.values())


def _ll(l, m):
    c, n = m
    t = " " + " ".join(normalize_words(l)) + " "
    v = 26 ** 3
    return sum(math.log((c.get(t[i:i + 3], 0) + 1) / (n + v)) for i in range(len(t) - 2)) / max(1, len(t) - 2)


def segunda_pasada(aceptadas: dict, rechazadas: list[str]) -> dict:
    """Las líneas aceptadas por palabras-marca todavía traen prosa moderna de los editores. Modelo 'antiguo' = aceptadas,
    'moderno' = rechazadas por MODERNO; se reclasifica y se reentrena 3 veces (tipo EM). Se queda lo que se parece más a lo antiguo."""
    todas = [l for v in aceptadas.values() for l in v]
    viejo, nuevo = _modelo(todas), _modelo(rechazadas)
    for _ in range(3):
        keep = {k: [l for l in v if _ll(l, viejo) >= _ll(l, nuevo)] for k, v in aceptadas.items()}
        fuera = [l for k, v in aceptadas.items() for l in v if l not in set(keep[k])]
        viejo, nuevo = _modelo([l for v in keep.values() for l in v]), _modelo(rechazadas + fuera)
    return keep


def _tope(lineas, tope):
    if not tope:
        return lineas
    acu = 0
    for i, x in enumerate(lineas):
        acu += sum(c.isalpha() for c in x)
        if acu >= tope:
            return lineas[: i + 1]
    return lineas


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lang", nargs="*", default=list(FUENTES))
    a = ap.parse_args()
    for lang in a.lang:
        out_dir = ROOT / "data" / "raw" / "corpus" / lang
        out_dir.mkdir(parents=True, exist_ok=True)
        acept, topes, limpias, rech = {}, {}, set(), []
        if lang == "fnhd":
            for nombre, (pre, tope) in WS_FNHD.items():
                acept[nombre], topes[nombre] = ws_paginas(pre, None), tope
                limpias.add(nombre)                       # transcripción de wikisource: no pasa por el segundo filtro
        for nombre, (ia, tope) in FUENTES[lang].items():
            try:
                src = cf.descarga(lang, nombre, ia)
            except Exception as e:  # noqa: BLE001
                print(f"[{lang}] {nombre}: ERROR {e}", flush=True)
                continue
            buenas = []
            for l in src.read_text(errors="replace").splitlines():
                x = cf.limpia_linea(l, lang)
                if x and not SIGLA.search(x):
                    buenas.append(x)
                else:
                    ws = re.findall(r"[a-zà-ÿ']+", l.lower())
                    if len(ws) >= 4 and any(w in cf.MODERNO[lang] for w in ws):
                        rech.append(l)                    # prosa moderna de los editores: modelo 'moderno'
            acept[nombre], topes[nombre] = buenas, tope
        antes = {k: sum(c.isalpha() for c in "".join(v)) for k, v in acept.items()}
        keep = segunda_pasada(acept, rech)
        for k in limpias:
            keep[k] = acept[k]
        tot = 0
        for nombre, lin in keep.items():
            lin = _tope(lin, topes[nombre])
            (out_dir / f"{nombre}_limpio.txt").write_text("\n".join(lin) + "\n")
            n = sum(c.isalpha() for c in "".join(lin)); tot += n
            print(f"[{lang}] {nombre:14s} {n:8d} letras (antes del 2º filtro y del tope: {antes[nombre]})", flush=True)
        print(f"[{lang}] TOTAL {tot} letras · {len(rech)} líneas modernas de referencia", flush=True)


if __name__ == "__main__":
    main()
