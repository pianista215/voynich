"""Corpus ABREVIADO de manuscritos reales 1300-1500 (CoMMA, HuggingFace, CC-BY 4.0): lee en streaming los .jsonl (27 GB en total)
y guarda solo extractos. Salida (no versionada): data/raw/corpus_comma/{la,fr}_{tema,otros}.jsonl. Se detiene al llegar al tope."""
import json
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data/raw/corpus_comma"; OUT.mkdir(parents=True, exist_ok=True)
URL = "https://huggingface.co/datasets/comma-project/comma-jsonl/resolve/main/parts_{:04d}.jsonl"
TEMA = re.compile(r"\b(recipe|rec̃|herb\w{1,4}|radic\w{1,4}|puluis|pulu\w+|urin\w+|febr\w+|stomac\w+|unguent\w+|sirup\w+|planet\w+|zodiac\w*|apozim\w*|emplast\w+|calid\w+ et sicc\w+|racine\w*|fieure\w*|pouldre\w*)\b", re.I)  # por texto: los .jsonl no traen descripción
TOPE = {"tema": 8_000_000, "otros": 3_000_000}; POR_MS = {"tema": 200_000, "otros": 60_000}; MAX_PART = 1_200_000_000
got: dict = {}


def anio(x):
    m = re.search(r"\d{3,4}", str(x or "")); return int(m.group()) if m else None


for part in range(int(sys.argv[1]) if len(sys.argv) > 1 else 0, 7):
    req = urllib.request.Request(URL.format(part), headers={"User-Agent": "python-urllib"})
    read = n = 0
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            for raw in r:
                read += len(raw); n += 1
                if read > MAX_PART: break
                try: d = json.loads(raw)
                except ValueError: continue
                a, b = anio(d.get("notBefore")), anio(d.get("notAfter"))
                pass
                if a is None or not 1300 <= a <= 1490 or (b or a) > 1520: continue
                lf = str(d.get("language_categorized")); l = "la" if lf.endswith("y Latin") else "fr" if lf.endswith("y French") else None
                if not l: continue
                tx = d.get("text"); tx = tx if isinstance(tx, str) else json.dumps(tx, ensure_ascii=False)
                k = "tema" if len(TEMA.findall(tx)) / len(tx) > 1 / 1500 else "otros"
                c = f"{l}_{k}"
                if got.get(c, 0) >= TOPE[k] or len(tx) < 5000: continue
                m = len(tx) // 10; x = tx[m:m + POR_MS[k]]; got[c] = got.get(c, 0) + len(x)
                with (OUT / f"{c}.jsonl").open("a") as fh:
                    fh.write(json.dumps({"id": d.get("biblissima_id"), "ms": d.get("shelfmark"), "de": a, "a": b, "lang": lf, "text": x}, ensure_ascii=False) + "\n")
    except Exception as e:  # noqa: BLE001
        print("parte", part, "error", e, flush=True)
    print("parte", part, "leídos", read // 10**6, "MB,", n, "ms;", got, flush=True)
    if all(got.get(f"{l}_{k}", 0) >= TOPE[k] for l in ("la",) for k in TOPE): break
