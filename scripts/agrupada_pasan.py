"""E117: qué (familia, K) de la cifra agrupada pasan su control positivo → "familias Ks" (p.ej. "f,d 14,12") para cola_agrupada.sh.
Pasa una combinación si, en la MAYORÍA de sus casos (lenguas × semillas), recupera los grupos (≥ 90 %) Y la lectura da palabras largas
(≥ 8 por 1000; los descifrados del Voynich dan ~1, E114). Lo que no pasa NO se cuenta como descartado (decisión 15): solo no se puede buscar así."""
import argparse
import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ap = argparse.ArgumentParser()
ap.add_argument("--archivo", default="agrupada_control.jsonl")
ap.add_argument("--langs", default="", help="E119: solo los casos de estas lenguas")
ap.add_argument("--te", type=float, default=None, help="E119: solo los casos con este troceo equivocado")
a = ap.parse_args()
f = ROOT / "results" / a.archivo
casos = defaultdict(list)
for x in (json.loads(l) for l in f.read_text().splitlines()) if f.exists() else []:
    if a.langs and x["lengua"] not in a.langs.split(","):
        continue
    if a.te is not None and abs(x.get("tokerr", 0) - a.te) > 1e-9:
        continue
    # con troceo equivocado (E119) el acierto por glifo baja solo por los trozos de más (deberían ser nulos): se juzga por la LECTURA (≥ 90 % de su techo)
    rec = x["acierto_grupo"] >= 0.9 if not x.get("tokerr") else x["acierto_letra"] >= 0.9 * x["techo_lectura"]
    # largas: ≥ 8 por 1000, o ≥ la mitad de las del texto original si la lengua tiene pocas (sin vocales: 5-11 en el original)
    casos[(x["fam"], x["K"])].append(rec and x["largas"] >= min(8, 0.5 * x.get("largas_original", 16)))
ok = sorted({k for k, v in casos.items() if sum(v) > len(v) / 2})
fams = sorted({fam for fam, _ in ok})
ks = sorted({K for _, K in ok}, reverse=True)
# la cola recorre familias × K: solo vale si todas las combinaciones de esas listas pasan; si no, se queda con la familia que más pasa
if fams and len(ok) < len(fams) * len(ks):
    mejor = max(fams, key=lambda fm: sum(1 for x in ok if x[0] == fm))
    fams, ks = [mejor], sorted({K for fm, K in ok if fm == mejor}, reverse=True)
print(",".join(fams), ",".join(map(str, ks)))
