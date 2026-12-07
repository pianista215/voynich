"""Descarga de transcripciones y corpus. Idempotente: lo ya descargado no se repite."""
from __future__ import annotations

import hashlib
import html
import json
import re
import time
import urllib.parse
from pathlib import Path

import requests

UA = {"User-Agent": "Mozilla/5.0 (voynich-research local corpus builder)"}
GUTENBERG_MIRROR = "http://mirrors.xmission.com/gutenberg"
VOYNICH_DATA = "https://www.voynich.nu/data"
_last = [0.0]


def _get(url: str, params: dict | None = None, timeout: int = 60, pause: float = 1.0) -> requests.Response:
    wait = pause - (time.time() - _last[0])
    if wait > 0:
        time.sleep(wait)
    for attempt in range(5):
        try:
            r = requests.get(url, params=params, headers=UA, timeout=timeout)
            _last[0] = time.time()
            if r.status_code == 429 or r.status_code >= 500:
                time.sleep(5 * (attempt + 1))
                continue
            r.raise_for_status()
            return r
        except requests.RequestException:
            time.sleep(5 * (attempt + 1))
    raise RuntimeError(f"no se pudo descargar {url}")


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def html_to_text(h: str) -> str:
    h = re.sub(r"(?is)<(script|style|table[^>]*class=\"[^\"]*(navbox|header)[^\"]*\").*?</\1>", " ", h)
    h = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", h)
    h = re.sub(r"(?is)<sup[^>]*>.*?</sup>", " ", h)       # llamadas a notas
    h = re.sub(r"(?s)<[^>]+>", " ", h)
    return html.unescape(h)


# ---------------------------------------------------------------- transcripción
def fetch_transcription(dest: Path, files=("ZL3b-n.txt", "IT2a-n.txt")) -> list[Path]:
    dest.mkdir(parents=True, exist_ok=True)
    out = []
    for f in files:
        p = dest / f
        if not p.exists():
            p.write_bytes(_get(f"{VOYNICH_DATA}/{f}").content)
        out.append(p)
    return out


# ---------------------------------------------------------------- corpus
def gutenberg(book_id: int) -> str:
    s = str(book_id)
    path = "/".join(s[:-1]) if len(s) > 1 else "0"
    for name in (f"{s}-0.txt", f"{s}-8.txt", f"{s}.txt"):
        try:
            r = _get(f"{GUTENBERG_MIRROR}/{path}/{s}/{name}", timeout=120, pause=0.2)
        except RuntimeError:
            continue
        raw = r.content
        for enc in ("utf-8", "latin-1"):
            try:
                txt = raw.decode(enc)
                break
            except UnicodeDecodeError:
                continue
        m1 = re.search(r"\*\*\*\s*START OF[^\n]*\n", txt)
        m2 = re.search(r"\*\*\*\s*END OF", txt)
        if m1 and m2:
            txt = txt[m1.end():m2.start()]
        else:  # etexts antiguos: cortar la licencia inicial
            m = re.search(r"\*END\*[^\n]*\n", txt)
            if m:
                txt = txt[m.end():]
        return txt
    raise RuntimeError(f"Gutenberg {book_id} no encontrado en el mirror")


def _ws_api(lang: str) -> str:
    """lang='mul' = Wikisource multilingüe (wikisource.org, p. ej. occitano)."""
    return "https://wikisource.org/w/api.php" if lang == "mul" else f"https://{lang}.wikisource.org/w/api.php"


def wikisource_pages(lang: str, prefix: str, ns: int = 0) -> list[str]:
    """Títulos con ese prefijo. ns=104/102... para el espacio 'Página' (texto de los DjVu)."""
    api = _ws_api(lang)
    titles, cont = [], {}
    while True:
        params = {"action": "query", "list": "allpages", "apprefix": prefix, "apnamespace": ns,
                  "aplimit": 500, "format": "json", **cont}
        d = _get(api, params).json()
        titles += [p["title"] for p in d["query"]["allpages"]]
        if "continue" not in d:
            break
        cont = d["continue"]
    return titles


def wikisource_text(lang: str, title: str) -> str:
    api = _ws_api(lang)
    d = _get(api, {"action": "parse", "page": title, "prop": "text", "format": "json",
                   "disablelimitreport": 1, "disableeditsection": 1}).json()
    if "parse" not in d:
        return ""
    h = d["parse"]["text"]["*"]
    # quitar cajas de cabecera/navegación típicas de Wikisource
    h = re.sub(r'(?is)<div[^>]*(ws-header|headertemplate|ws-noexport|noprint)[^>]*>.*?</div>', " ", h)
    return html_to_text(h)


_HEADER_TPL = re.compile(r"(?is)\{\{\s*(encabezado|header|intestazione|cabeçalho|capçalera|"
                         r"versión|version|textquality|calidad|qualità|ws-header)\b")


def wikitext_to_text(w: str) -> str:
    """Wikitexto -> texto. Elimina cabeceras/navegación pero CONSERVA el contenido
    de las plantillas envoltorio ({{bc|<poem>...}}, {{prose|...}})."""
    w = re.sub(r"(?is)<ref[^>]*/>|<ref[^>]*>.*?</ref>", " ", w)
    w = re.sub(r"(?is)<noinclude>.*?</noinclude>", " ", w)
    # cabeceras: borrar el bloque completo (con llaves equilibradas)
    while True:
        m = _HEADER_TPL.search(w)
        if not m:
            break
        i, depth = m.start(), 0
        j = i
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
    w = re.sub(r"(?s)\{\|.*?\|\}", " ", w)                         # tablas
    w = re.sub(r"\[\[(?:Categor[ií]a|Category|Categoria|Kategorie|File|Archivo|Imagen|Image)[^\]]*\]\]", " ", w, flags=re.I)
    w = re.sub(r"\[\[(?:[^|\]]*\|)?([^\]]*)\]\]", r"\1", w)          # [[a|b]] -> b
    w = re.sub(r"\[https?://\S+\s*([^\]]*)\]", r"\1", w)
    w = re.sub(r"\{\{[^|{}]*\|", " ", w)                               # apertura de envoltorio
    w = re.sub(r"\{\{[^{}]*\}\}", " ", w)                              # plantillas simples restantes
    w = w.replace("}}", " ").replace("{{", " ")
    w = re.sub(r"(?s)<[^>]+>", " ", w)
    w = re.sub(r"'{2,}|={2,}|^[*#:;]+", " ", w, flags=re.M)
    w = re.sub(r"__\w+__", " ", w)
    return html.unescape(w)


def wikisource_bulk(lang: str, titles: list[str]) -> list[str]:
    """Wikitexto de hasta 50 páginas por petición (mucho más rápido que action=parse)."""
    api = _ws_api(lang)
    out = {}
    for i in range(0, len(titles), 50):
        chunk = titles[i:i + 50]
        d = _get(api, {"action": "query", "prop": "revisions", "rvprop": "content",
                       "rvslots": "main", "titles": "|".join(chunk), "format": "json",
                       "formatversion": 2}).json()
        for pg in d["query"]["pages"]:
            revs = pg.get("revisions")
            if revs:
                out[pg["title"]] = wikitext_to_text(revs[0]["slots"]["main"]["content"])
    return [out.get(t, "") for t in titles]


def fetch_source(src: dict, cache_dir: Path) -> Path:
    """src: {'type': 'gutenberg'|'wikisource'|'url', ...}. Guarda texto plano en cache_dir."""
    cache_dir.mkdir(parents=True, exist_ok=True)
    name = src.get("name") or re.sub(r"\W+", "_", json.dumps(src, sort_keys=True))[:80]
    out = cache_dir / f"{name}.txt"
    if out.exists() and out.stat().st_size > 0:
        return out
    t = src["type"]
    if t == "gutenberg":
        txt = gutenberg(int(src["id"]))
    elif t == "wikisource":
        if src.get("prefix"):
            titles = wikisource_pages(src["lang"], src["prefix"], int(src.get("ns", 0)))
            if src.get("max_pages"):
                titles = titles[: int(src["max_pages"])]
        elif src.get("titles"):  # lista explícita (p. ej. solo los textos medievales de una categoría mezclada)
            titles = list(src["titles"])
            for pre in src.get("prefixes", []):
                titles += wikisource_pages(src["lang"], pre, int(src.get("ns", 0)))
        else:
            titles = [src["title"]]
        txt = "\n\n".join(wikisource_bulk(src["lang"], titles))
    elif t == "url":
        urls = src["urls"] if "urls" in src else [src["url"]]
        parts = []
        for u in urls:
            r = _get(u, pause=0.5)
            r.encoding = src.get("encoding") or r.apparent_encoding
            parts.append(html_to_text(r.text) if src.get("html", True) else r.text)
        txt = "\n\n".join(parts)
    elif t == "crawl":
        # sigue enlaces del mismo directorio cuyo nombre case con 'pattern'
        start = src["start"]
        base = start.rsplit("/", 1)[0] + "/"
        pat = re.compile(src["pattern"])
        seen, queue, parts = set(), [start], []
        while queue and len(seen) < int(src.get("max_pages", 60)):
            u = queue.pop(0)
            if u in seen:
                continue
            seen.add(u)
            r = _get(u, pause=0.5)
            r.encoding = src.get("encoding") or r.apparent_encoding
            if u != start or pat.search(u.rsplit("/", 1)[1]):
                parts.append(html_to_text(r.text))
            for href in re.findall(r'href="([^"#:]+\.html)"', r.text):
                if pat.search(href):
                    full = urllib.parse.urljoin(base, href)
                    if full.startswith(base) and full not in seen:
                        queue.append(full)
        txt = "\n\n".join(parts)
    elif t == "file":
        txt = Path(src["path"]).read_text(errors="replace")
    else:
        raise ValueError(t)
    out.write_text(txt)
    return out
