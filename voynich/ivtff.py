"""Parser para transcripciones IVTFF (formato de voynich.nu) en alfabeto EVA.

Convenciones IVTFF relevantes:
  <fNNx>            cabecera de página, con variables <! $I=.. $L=.. $H=..>
  <fNNx.N,@P0>      locus de línea
  .                 espacio seguro
  ,                 espacio dudoso ("half-space")
  [a:b]             lecturas alternativas -> nos quedamos con la primera (configurable)
  {xx}              ligaduras / glifos raros -> se quitan llaves
  @NNN;             glifo raro numerado -> se sustituye por '?'
  <%> <$> <!..>     marcas de párrafo/fin/comentarios -> se eliminan
  <-> <~>           línea cortada por un dibujo -> espacio
  ?                 glifo ilegible
  # ...             comentario de línea
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

PAGE_RE = re.compile(r"^<(f\w+)>\s*(.*)$")
LINE_RE = re.compile(r"^<(f\w+)\.(\d+),([^>]*)>\s*(.*)$")
VAR_RE = re.compile(r"\$(\w)=(\w+)")


@dataclass
class Page:
    folio: str
    vars: dict = field(default_factory=dict)
    lines: list[str] = field(default_factory=list)  # texto EVA con '.' como espacio
    # (tipo, texto) por línea: tipo = P párrafo, L etiqueta, C circular, R radial
    items: list[tuple[str, str]] = field(default_factory=list)

    @property
    def text_spaced(self) -> str:
        """Palabras separadas por espacio (espacios seguros y dudosos)."""
        return " ".join(l.replace(",", " ").replace(".", " ") for l in self.lines)

    @property
    def text_continuous(self) -> str:
        """La página como una única cadena sin espacios (hipótesis del proyecto)."""
        return "".join(l.replace(".", "").replace(",", "") for l in self.lines)

    @property
    def currier(self) -> str:
        return self.vars.get("L", "?")

    @property
    def illustration(self) -> str:
        return self.vars.get("I", "?")


def clean_line(raw: str, alt_index: int = 0) -> str:
    s = raw
    s = re.sub(r"<![^>]*>", "", s)          # comentarios en línea
    s = re.sub(r"<[-~]>", ".", s)            # corte por un dibujo = espacio (antes pegaba las dos palabras: E57)
    s = re.sub(r"<[%$]>", "", s)             # marcas de párrafo
    s = re.sub(r"<[^>]*>", "", s)            # cualquier otra marca
    s = re.sub(r"@\d+;", "?", s)             # glifos raros
    s = re.sub(r"\[([^\]]*)\]", lambda m: m.group(1).split(":")[min(alt_index, m.group(1).count(":"))], s)
    s = s.replace("{", "").replace("}", "").replace("'", "")
    s = s.replace("-", ".").replace("=", ".")  # rupturas por ilustraciones = espacio
    s = re.sub(r"[^a-z?.,]", "", s)
    s = re.sub(r"[.,]{2,}", ".", s).strip(".,")
    return s


def parse(path: str | Path, alt_index: int = 0) -> dict[str, Page]:
    pages: dict[str, Page] = {}
    with open(path, encoding="latin-1") as fh:
        for raw in fh:
            raw = raw.rstrip("\n")
            if not raw or raw.startswith("#"):
                continue
            m = LINE_RE.match(raw)
            if m:
                folio = m.group(1)
                page = pages.setdefault(folio, Page(folio))
                txt = clean_line(m.group(4), alt_index)
                if txt:
                    page.lines.append(txt)
                    code = m.group(3)
                    page.items.append((code[1] if len(code) > 1 else "?", txt))
                continue
            m = PAGE_RE.match(raw)
            if m:
                folio = m.group(1)
                page = pages.setdefault(folio, Page(folio))
                page.vars.update(dict(VAR_RE.findall(m.group(2))))
    return pages
