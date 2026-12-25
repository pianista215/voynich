#!/usr/bin/env python3
"""E97 · Corpus de las lenguas de Flandes y alrededores (usuario 2026-12-25): neerlandés del s. XV (`nl_xv`),
bajo alemán medio de la Hansa (`gml`) y picardo (`pcd`).

Fuentes: OCR de ediciones del s. XIX y principios del XX en archive.org (dominio público). Solo ediciones en letra
redonda: las impresas en gótica (Narrenschyp de Brandes, Historie van Reynaert de 1485, crónicas de Lübeck,
Fastnachtspiele de Seelmann, Gothaer Arzneibuch) salen como basura en el OCR y quedan fuera. DBNL prohíbe la
descarga automática (robots.txt) y no se usa.

Las ediciones traen introducción, notas y aparato en alemán, neerlandés, francés o inglés modernos. Filtro por línea:
se queda si tiene ≥ 3 palabras, ≥ 1 palabra-marca de la lengua antigua, NINGUNA palabra-marca del idioma moderno de
los editores, poca basura de OCR (caracteres raros, palabras con cifras) y ninguna sigla de aparato. Los números de
verso del principio y final de línea se quitan.

Uso: .venv/bin/python scripts/corpus_flandes.py [--lang nl_xv gml pcd]   → data/raw/corpus/<lang>/<nombre>_limpio.txt
(el OCR en bruto queda en data/raw/ia/<lang>/)
"""
from __future__ import annotations

import argparse
import re
import sys
import time
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
UA = {"User-Agent": "voynich-research-bot/0.1 (local statistical study)"}

FUENTES = {
    "nl_xv": {
        "minnen_loep1": "derminnenloepdircpotter1",        # Dirc Potter, Der minnen loep (1411-1412), ed. Leendertz 1845-46
        "minnen_loep2": "derminnenloepdircpotter2",
        "minnen_loep3": "derminnenloepdircpotter3",
        "kaetspel": "datkaetspelghemoralizeertfrederi",    # Jan van den Berghe, Dat kaetspel ghemoralizeert (1431), ed. 1915
        "antidotarium": "eenemiddelnederl00nicouoft",      # Antidotarium Nicolai en neerlandés medio (recetas), ed. 1917
        "elckerlijc": "denspyeghelders00raafgoog",         # Den spyeghel der salicheyt van Elckerlijc (h. 1495), ed. 1897
    },
    "gml": {
        "reinke": "reinkedevosnach00lubbgoog",             # Reinke de Vos, Lübeck 1498, ed. Lübben 1867
        "redentin": "RedentinerOsterspielSchroder",        # Redentiner Osterspiel (1464), ed. Schröder 1893
        # Valentin und Namelos, ed. Seelmann 1884: SOLO el poema bajoalemán (líneas 3779-9661 del OCR); el resto del libro es la
        # prosa en alemán central, extractos en sueco antiguo, fragmentos en neerlandés medio y notas (contaminaba el control positivo)
        "valentin": ("ValentinUndNamelosSeelmann", None, (3779, 9661)),
        "arzneibuecher": "mittelniederdeutsche-arzneibucher_1921",   # Mittelniederdeutsche Arzneibücher (recetas médicas), ed. 1921
        "dodes_dantz": "desdodesdantzlub00unse",          # Des dodes dantz (Lübeck 1489), transcripción diplomática, ed. 1910
    },
    "pcd": {
        "feuillee": "langloislejeudelafeuillee",           # Adam de la Halle, Le jeu de la feuillée (h. 1276), ed. Langlois 1911
        "robin": "30081003547068",                         # Adam de la Halle, Robin et Marion + Jeu du pèlerin, ed. 1924
        "saint_nicolas": "lijustdesaintnic00bode",         # Jean Bodel, Li jus de saint Nicholai (Arras), ed. 1904
        "aucassin": "aucassinetnicole00suchuoft",          # Aucassin et Nicolette (picardo), ed. Suchier 1903
        "chartes_ponthieu": "tudesurledialec00rayngoog",   # cartas picardas del Ponthieu s. XIII-XIV (prosa), ed. Raynaud 1876
        "manekine": "romandelmaneki6800philuoft",          # Philippe de Rémi, Roman de la Manekine (picardo, s. XIII), ed. Michel 1840
        "istore_flandres2": ("istoreetchroniqu02kervuoft", 400_000),  # Istore et chroniques de Flandres (prosa s. XIV-XV), ed. Kervyn 1880, t. 2
    },
}

# palabras-marca de la lengua antigua (en minúsculas, ortografía de las ediciones)
MARCA = {
    "nl_xv": set("ende die dat van vanden hi si sijn sijns niet mi hem hare haer wat soe so als oec ooc mit met int ic ghi wi "
                 "sal sel daer waer dit dese was heeft hadde wort waert dan want omme om ten totten mijn dijn uwe ghij".split()),
    "gml": set("unde un de dat ik he se wat nicht nycht sik myt mit van vor to ok men wol is so dar em en uns wy gy ju juw "
               "myn min din dyn hebbe hebbet wille wil dar vnde vns was quam sprak dorch wente ere eme".split()),
    "pcd": set("li et le que chou cou jou je mi me ke si ne vous il chis chil cil cele mout molt dist fait ains anchois sui "
               "as au del ele moi toi vos nos est ai qui com comme tout tous bien".split()),
}
# palabras-marca del idioma moderno de los editores (alemán, neerlandés, francés, inglés)
MODERNO = {
    "nl_xv": set("zijn wordt worden deze dezen zich wij zij ook uitgave handschrift bl vgl zie eene eenen welke echter "
                 "reeds zoo zoowel schrijver tekst regel vs hs blz the and of be our is from which with this ontbreekt "
                 "lees leest lezing druk gedrukt waarin werd".split()),
    "gml": set("und das ist sich auch wird werden sind eine einer einen von zu zum zur über auf aus bei durch für "
               "anm vgl hs bl ausgabe handschrift oder nur dieser diese dieses wenn schon seite vers les des "
               "est dans une pour qui the and of hat haben wurde zeile druck".split()),
    "pcd": set("dans cette été être était aux notre peut ainsi aussi très après selon voir voyez cf note ms "
               "éd texte mot forme formes dialecte picard siècle chartes auteur und der die das ist bei nur von im mit zu "
               "auch the and of qu'il p.-ê. var leçon manuscrit fol cp".split()),
}
MODERNO["nl_xv"] |= set("onze haar hun ze er zond plaats werd werden koning gedaan maar naar daar waar nog zeer ging terwijl "
                        "alleen eerst gevecht respectievelijk dien zulk eenige".split())
MODERNO["gml"] |= set("sie er ihr ihren ihre ihm ihn seinem seinen seine seiner sein nach war hatte hatten kann soll zwei drei "
                      "ich mich dich euch nr wurden frankreich".split())
MODERNO["pcd"] |= set("suite influence expression exemple ligne lignes lire lisez faut semble plutôt cependant donc chez celle "
                      "celui ceux laquelle lequel sous elles ils pron dém subst adj lexique époque verbes".split())
LATIN = set("quod sunt cum non est nota libr ana recipe et terantur que in ad per".split())  # recetas en latín del Antidotarium


def moderno(ws: list[str], lang: str) -> bool:
    if any(w in MODERNO[lang] for w in ws):
        return True
    if lang == "nl_xv" and any("aa" in w or w.endswith(("lijk", "lijke", "isch", "ische")) for w in ws):
        return True                      # ortografía moderna (el neerlandés medio escribe ae, -lijc/-like)
    if lang in ("nl_xv", "gml") and sum(w in LATIN for w in ws) >= 2:
        return True
    if lang == "pcd" and sum(bool(re.search(r"[èêôûâî]|é(?!s?$|es?$)", w)) for w in ws) >= 2:
        return True                      # acentos del francés moderno (las ediciones ponen sobre todo é final y à)
    return False


APARATO = re.compile(r"\b(ms|hs|cf|vgl|var|fol|bl|anm|blz|ibid|p\.-ê|éd)\b\.?|\[|\]|\(\d|\d\)|=")
RARO = re.compile(r"[^A-Za-zÀ-ÿ\s.,;:!?'’\-]")


def descarga(lang: str, nombre: str, ia: str) -> Path:
    d = ROOT / "data" / "raw" / "ia" / lang      # el OCR en bruto, FUERA de data/raw/corpus (build-lang lee todo lo de allí)
    d.mkdir(parents=True, exist_ok=True)
    out = d / f"ia_{nombre}.txt"
    if out.exists() and out.stat().st_size > 1000:
        return out
    meta = requests.get(f"https://archive.org/metadata/{ia}/files", headers=UA, timeout=60).json()
    fs = [f["name"] for f in meta["result"] if f["name"].endswith("_djvu.txt")]
    if not fs:
        raise RuntimeError(f"{ia}: sin _djvu.txt")
    for intento in range(5):  # archive.org da 500 de vez en cuando
        r = requests.get(f"https://archive.org/download/{ia}/{fs[0]}", headers=UA, timeout=300)
        if r.ok:
            break
        time.sleep(10 * (intento + 1))
    r.raise_for_status()
    out.write_text(r.text)
    time.sleep(1)
    return out


def limpia_linea(s: str, lang: str) -> str | None:
    s = re.sub(r"^\s*[\d*†\s]+", "", s)          # número de verso al principio
    s = re.sub(r"[\s\d*]+$", "", s)              # y al final
    s = s.replace("ſ", "s").replace("ꝛ", "r")      # s larga y r rotunda de las transcripciones diplomáticas
    for a, b in (("ẽ", "en"), ("ã", "an"), ("õ", "on"), ("ũ", "un"), ("ĩ", "in"), ("ꝰ", "us")):
        s = s.replace(a, b)                        # tilde de nasal = n abreviada
    if len(s) < 12 or APARATO.search(s.lower()):
        return None
    if len(RARO.findall(s)) > 0.04 * len(s):
        return None
    ws = re.findall(r"[a-zà-ÿ']+", s.lower())
    if len(ws) < 3 or re.search(r"\w\d|\d\w", s):
        return None
    if "^" in s or moderno(ws, lang):
        return None
    if not any(w in MARCA[lang] for w in ws):
        return None
    if sum(len(w) == 1 for w in ws) > 0.4 * len(ws):   # restos de OCR troceado
        return None
    return s.strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lang", nargs="*", default=list(FUENTES))
    a = ap.parse_args()
    for lang in a.lang:
        tot = 0
        for nombre, ia in FUENTES[lang].items():
            ia, tope, rango = (tuple(ia) + (None, None))[:3] if isinstance(ia, tuple) else (ia, None, None)
            # tope de letras: que una fuente no domine; rango de líneas (1-based, inclusivo): solo esa parte del libro
            src = descarga(lang, nombre, ia)
            lineas = src.read_text(errors="replace").splitlines()
            if rango:
                lineas = lineas[rango[0] - 1:rango[1]]
            buenas = [x for x in (limpia_linea(l, lang) for l in lineas) if x]
            if tope:
                acu, corte = 0, len(buenas)
                for i, x in enumerate(buenas):
                    acu += sum(c.isalpha() for c in x)
                    if acu >= tope:
                        corte = i + 1
                        break
                buenas = buenas[:corte]
            out = ROOT / "data" / "raw" / "corpus" / lang / f"{nombre}_limpio.txt"
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text("\n".join(buenas) + "\n")
            letras = sum(c.isalpha() for c in "".join(buenas))
            tot += letras
            print(f"{lang:6s} {nombre:16s} {len(lineas):6d} líneas → {len(buenas):6d} ({letras:,} letras)")
        print(f"{lang:6s} TOTAL {tot:,} letras")
    sys.stdout.flush()


if __name__ == "__main__":
    main()
