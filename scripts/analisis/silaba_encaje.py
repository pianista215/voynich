"""E112 paso 0: ¿las partes de la palabra del Voynich se comportan como las partes de la SÍLABA? (antes de construir el solver)

Lenguas: sílabas (ataque, núcleo, coda) del corpus en texto continuo. Voynich: palabras (cabeza, cuerpo, rima) de los párrafos.
Medidas: tipos y entropía de cada parte; IM dentro de la unidad (principio ↔ rima) y ENTRE unidades seguidas (rima de una ↔ principio de
la siguiente); tipos/tokens de la unidad entera. Mismo número de unidades en todos (las del Voynich).
Uso: .venv/bin/python scripts/analisis/silaba_encaje.py
"""
import json, math, sys
from collections import Counter
from pathlib import Path
RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ)); sys.path.insert(0, str(RAIZ / "scripts/analisis"))
from voynich import silaba
from hoja58 import lee

def H(c):
    n = sum(c.values()); return -sum(v / n * math.log2(v / n) for v in c.values())
def MI(pares):
    j = Counter(pares); a = Counter(x for x, _ in pares); b = Counter(y for _, y in pares)
    return H(a) + H(b) - H(j)
def resumen(unid, nombre, etiquetas):
    # unid: lista de (p0, p1, p2); principio = p0+p1 ; rima = p2 (Voynich) / ataque ; núcleo+coda (lenguas)
    N = len(unid)
    if nombre == "voynich":
        prin = [u[0] + "|" + u[1] for u in unid]; rim = [u[2] for u in unid]
    else:
        prin = [u[0] for u in unid]; rim = [u[1] + u[2] for u in unid]
    r = dict(N=N, tipos_unidad=len(set(unid)), ttr=round(len(set(unid)) / N, 3))
    for k, e in enumerate(etiquetas):
        c = Counter(u[k] for u in unid); r[f"H_{e}"] = round(H(c), 2); r[f"tipos_{e}"] = len(c)
    r["H_principio"] = round(H(Counter(prin)), 2); r["H_rima"] = round(H(Counter(rim)), 2)
    r["IM_dentro"] = round(MI(list(zip(prin, rim))), 3)
    r["IM_entre(rima→principio sig.)"] = round(MI(list(zip(rim[:-1], prin[1:]))), 3)
    r["IM_entre(ultima parte→primera parte sig.)"] = round(MI([(a[2] or a[1] or a[0], b[0] or b[1] or b[2]) for a, b in zip(unid, unid[1:])]), 3)
    return r

lz, _ = lee(RAIZ / "data/raw/voynich/ZL3b-n.txt")
V = [silaba.partes_voynich(w) for *_, pal in lz for w in pal if "?" not in w]
N = len(V)
res = {"voynich": resumen(V, "voynich", ["cabeza", "cuerpo", "rima"])}
for lang in ["la", "it", "osp_xv", "ca", "fr", "gmh", "dum"]:
    s, _ = silaba.silabas_texto(lang, nmax=N)
    res[lang] = resumen(s[:N], lang, ["ataque", "nucleo", "coda"])
claves = ["N", "tipos_unidad", "ttr", "H_principio", "H_rima", "IM_dentro", "IM_entre(rima→principio sig.)", "IM_entre(ultima parte→primera parte sig.)"]
print(f"{'':8s}" + "".join(f"{k[:22]:>24s}" for k in claves))
for n, r in res.items():
    print(f"{n:8s}" + "".join(f"{str(r[k]):>24s}" for k in claves))
for n, r in res.items():
    print(n, {k: v for k, v in r.items() if k.startswith(("H_", "tipos_")) and k not in ("H_principio", "H_rima")})
print("ejemplo latín:", silaba.silabas_texto("la", nmax=12)[0])
(RAIZ / "results/silaba_encaje.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
