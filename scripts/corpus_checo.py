#!/usr/bin/env python3
"""E115 · Corpus de CHECO ANTIGUO (`cs_old`, usuario 2026-12-28: "Mira el checo antiguo").

Por qué: las bañistas del Voynich se parecen a las "doncellas de baño" de la Biblia de Wenceslao (Praga, 1390s) y al
Bellifortis de Kyeser (1405); el manuscrito aparece en Praga y el C14 da 1404-1438. El checo nunca se había probado.

Fuentes (cs.wikisource, ediciones del s. XIX en dominio público, texto antiguo con grafía de edición):
  Dalimil (h. 1314, ed. Jireček 1877) · Alexandreida (h. 1300, fragmentos) · Manuscrito de Hradec (h. 1360: satiras de
  oficios —"O lazebníciech", los bañeros—, leyendas) · Štítný, Kniežky o šašiech (h. 1376; sus Knihy naučení no están en Wikisource) · Podkoní a žák (h. 1400) ·
  Jan Hus, Dcerka (h. 1412) · Petr Chelčický, O cierkvi svaté y O trojiem lidu (h. 1420-1440).
  Se excluyen las páginas de introducción/notas de los editores (Úvod, Předmluva, Poznámky…).

GRAFÍA: hacia 1400 se escribía con la ortografía de DÍGRAFOS (la de diacríticos de Hus, 1406, se generaliza más tarde).
Conversión desde la grafía de edición: č→cz, ř→rz, š→ss, ž→z, ł→l, v→w; ě, ň, ť, ď y vocales largas sin diacrítico.
(j→i lo hace después la normalización común de 24 letras.)

Uso: .venv/bin/python scripts/corpus_checo.py   → data/raw/corpus/cs_old/<nombre>_limpio.txt (bruto en data/raw/cs_ws/)
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from voynich.fetch import wikisource_pages, wikisource_bulk, wikitext_to_text, _get, _ws_api  # noqa: E402

FUENTES = {
    "dalimil": ["Rýmovaná kronika česká tak řečeného Dalimila/"],
    "alexandreis": ["Alexandreis/"],
    "hradecky": ["Hradecký rukopis/"],
    "podkoni": ["Podkoní a žák"],
    "stitny_sachy": ["Kniežky o šašiech"],
    "hus_dcerka": ["Dcerka"],
    "chelcicky": ["O cierkvi svaté", "O trojiem lidu"],
}
EXCLUIR = re.compile(r"/(Úvod|Předmluva|Poznámk|Obsah|Slovník|Rejstřík|Doslov|Ediční|Vysvětliv|Opravy)", re.I)
# Plantillas de cabecera de cs.wikisource: se borran enteras (llaves equilibradas)
CABECERA = re.compile(r"\{\{\s*(NavigacePaP|Textinfo|Forma|Kvalita|Commons|Wikipedie|Autoritní data|Upravit|Rozcestník)\b", re.I)
GRAFIA = [("č", "cz"), ("ř", "rz"), ("š", "ss"), ("ž", "z"), ("ł", "l"), ("ě", "e"), ("ň", "n"), ("ť", "t"), ("ď", "d"),
          ("ů", "u"), ("v", "w")]


def quita_plantillas(w: str) -> str:
    while True:
        m = CABECERA.search(w)
        if not m:
            return w
        i, j, depth = m.start(), m.start(), 0
        while j < len(w) - 1:
            if w[j:j + 2] == "{{":
                depth += 1; j += 2; continue
            if w[j:j + 2] == "}}":
                depth -= 1; j += 2
                if depth == 0:
                    break
                continue
            j += 1
        w = w[:i] + " " + w[j:]


def titulos(prefijo: str) -> list[str]:
    t = wikisource_pages("cs", prefijo)
    t = [x for x in t if x == prefijo.rstrip("/") or x.startswith(prefijo.rstrip("/") + "/")] or t
    return [x for x in t if not EXCLUIR.search(x)]


def bruto(nombre: str, prefijos: list[str]) -> str:
    dest = ROOT / "data/raw/cs_ws" / f"{nombre}.wiki"
    if dest.exists() and dest.stat().st_size:
        return dest.read_text()
    tit = []
    for p in prefijos:
        tit += titulos(p)
    api = _ws_api("cs")
    partes = []
    for i in range(0, len(tit), 50):
        d = _get(api, {"action": "query", "prop": "revisions", "rvprop": "content", "rvslots": "main",
                       "titles": "|".join(tit[i:i + 50]), "format": "json", "formatversion": 2}).json()
        for pg in d["query"]["pages"]:
            if pg.get("revisions"):
                partes.append(f"<!-- {pg['title']} -->\n" + pg["revisions"][0]["slots"]["main"]["content"])
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text("\n\n".join(partes))
    print(f"  {nombre}: {len(tit)} páginas", flush=True)
    return dest.read_text()


def limpia(w: str) -> str:
    w = quita_plantillas(w)
    w = re.sub(r"\{\{\s*Číslo verše\s*\|[^}]*\}\}", " ", w)        # números de verso
    w = re.sub(r"'{2,}", "", w)                                     # cursivas de edición SIN partir la palabra (zem''iu'')
    w = re.sub(r"(?s)<!--.*?-->", " ", w)
    t = wikitext_to_text(w)
    t = re.sub(r"\[[^\]]{0,40}\]", lambda m: m.group(0)[1:-1], t)  # suplementos del editor [..] -> se conservan sin corchetes
    t = re.sub(r"\d+", " ", t)
    t = t.lower()
    for a, b in GRAFIA:
        t = t.replace(a, b)
    lineas = [ln.strip() for ln in t.splitlines()]
    lineas = [ln for ln in lineas if len(ln.split()) >= 2 and "=" not in ln and "http" not in ln]
    return "\n".join(lineas) + "\n"


def main():
    out = ROOT / "data/raw/corpus/cs_old"
    out.mkdir(parents=True, exist_ok=True)
    tot = 0
    for nombre, pref in FUENTES.items():
        txt = limpia(bruto(nombre, pref))
        (out / f"{nombre}_limpio.txt").write_text(txt)
        n = sum(c.isalpha() for c in txt)
        tot += n
        print(f"{nombre:14s} {n:8d} letras", flush=True)
    print(f"TOTAL {tot} letras")


if __name__ == "__main__":
    main()
