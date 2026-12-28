"""E117: qué (familia, K) de la cifra agrupada pasan su control positivo → "familias Ks" (p.ej. "f,d 14,12") para cola_agrupada.sh.
Pasa una combinación si, en la MAYORÍA de sus casos (lenguas × semillas), recupera los grupos (≥ 90 %) Y la lectura da palabras largas
(≥ 8 por 1000; los descifrados del Voynich dan ~1, E114). Lo que no pasa NO se cuenta como descartado (decisión 15): solo no se puede buscar así."""
import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
f = ROOT / "results" / "agrupada_control.jsonl"
casos = defaultdict(list)
for x in (json.loads(l) for l in f.read_text().splitlines()) if f.exists() else []:
    casos[(x["fam"], x["K"])].append(x["acierto_grupo"] >= 0.9 and x["largas"] >= 8)
ok = sorted({k for k, v in casos.items() if sum(v) > len(v) / 2})
fams = sorted({fam for fam, _ in ok})
ks = sorted({K for _, K in ok}, reverse=True)
# la cola recorre familias × K: solo vale si todas las combinaciones de esas listas pasan; si no, se queda con la familia que más pasa
if fams and len(ok) < len(fams) * len(ks):
    mejor = max(fams, key=lambda fm: sum(1 for x in ok if x[0] == fm))
    fams, ks = [mejor], sorted({K for fm, K in ok if fm == mejor}, reverse=True)
print(",".join(fams), ",".join(map(str, ks)))
