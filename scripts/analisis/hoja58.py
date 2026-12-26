"""E108: todo lo que se puede sacar de la hoja 58 (f58r + f58v) con la transcripción.

1. "Carácter de más" al principio de línea (nota de ZL en el párrafo 3 de f58r): primera palabra = glifo + palabra
   frecuente, siendo la palabra entera rara. Se compara con todos los párrafos del manuscrito (sin la línea 1 de
   cada párrafo, así que la letra alta inicial no interviene: decisión 16).
2. Palabras que solo aparecen en la hoja 58 (y si están a un glifo de otra palabra: decisión 17).
3. A qué páginas se parece su vocabulario (coseno de frecuencias).
4. Diferencias ZL / IT2a en la hoja.
5. Columna de glifos iniciales y finales de línea por párrafo.

Uso: .venv/bin/python scripts/analisis/hoja58.py   (salida en results/imagenes/hoja58.json)
"""
from __future__ import annotations

import json
import math
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ))
from voynich.ivtff import clean_line  # noqa: E402

LINE_RE = re.compile(r"^<(f\w+)\.(\d+),([^>]*)>\s*(.*)$")
PAGE_RE = re.compile(r"^<(f\w+)>\s*(.*)$")
VAR_RE = re.compile(r"\$(\w)=(\w+)")
HOJA = ("f58r", "f58v")


def lee(path):
    """[(folio, nlinea, parrafo_id, inicio_parrafo, palabras)] solo de texto en párrafos (P)."""
    out, vars_, par, cnt = [], {}, None, 0
    with open(path, encoding="latin-1") as fh:
        for raw in fh:
            raw = raw.rstrip("\n")
            if not raw or raw.startswith("#"):
                continue
            m = LINE_RE.match(raw)
            if m:
                folio, n, code, txt = m.group(1), int(m.group(2)), m.group(3), m.group(4)
                if len(code) < 2 or code[1] != "P":
                    continue
                ini = "<%>" in txt or par is None or par[0] != folio
                if ini:
                    cnt += 1
                    par = (folio, cnt)
                pal = [w for w in re.split(r"[.,]", clean_line(txt)) if w]
                if pal:
                    out.append((folio, n, par[1], ini, pal))
                if "<$>" in txt:
                    par = (folio, -1)
                continue
            m = PAGE_RE.match(raw)
            if m:
                vars_[m.group(1)] = dict(VAR_RE.findall(m.group(2)))
    return out, vars_


def a_un_glifo(w, vocab_por_len):
    """¿Hay otra palabra (fuera de la hoja) a distancia de edición 1?"""
    cands = []
    for L in (len(w) - 1, len(w), len(w) + 1):
        for v in vocab_por_len.get(L, ()):
            if v != w and dist1(w, v):
                cands.append(v)
    return cands


def dist1(a, b):
    if abs(len(a) - len(b)) > 1:
        return False
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b)) == 1
    if len(a) > len(b):
        a, b = b, a
    for i in range(len(b)):
        if b[:i] + b[i + 1:] == a:
            return True
    return False


def extra_inicial(lineas, frec, min_rest=20, max_w=2):
    """Por párrafo: líneas (no primeras) cuya 1.ª palabra es glifo + palabra frecuente y ella misma rara."""
    por_par = defaultdict(lambda: [0, 0, []])
    for folio, n, p, ini, pal in lineas:
        if ini:
            continue
        w = pal[0]
        r = por_par[(folio, p)]
        r[0] += 1
        if len(w) >= 3 and frec[w[1:]] >= min_rest and frec[w] <= max_w:
            r[1] += 1
            r[2].append(f"{w[0]}+{w[1:]}")
    return por_par


def main():
    lz, vars_ = lee(RAIZ / "data/raw/voynich/ZL3b-n.txt")
    li, _ = lee(RAIZ / "data/raw/voynich/IT2a-n.txt")
    frec = Counter(w for *_, pal in lz for w in pal)
    res = {}

    # 1. carácter de más al principio de línea
    pp = extra_inicial(lz, frec)
    filas = []
    for (folio, p), (nl, nx, ej) in pp.items():
        if nl >= 5:
            filas.append(dict(folio=folio, par=p, lineas=nl, extra=nx, frac=nx / nl, L=vars_.get(folio, {}).get("L", "?"), ej=ej))
    filas.sort(key=lambda r: -r["frac"])
    fr = [r["frac"] for r in filas]
    media = sum(fr) / len(fr)
    hoja = [r for r in filas if r["folio"] in HOJA]
    for r in hoja:
        r["rango"] = 1 + sum(f > r["frac"] for f in fr)
    # mismo cálculo para la ÚLTIMA palabra (glifo final de más) como control de que no es un efecto general de borde
    res["extra_inicial"] = dict(parrafos=len(filas), media=media, hoja=hoja, top10=filas[:10])
    # ¿qué glifos sobran?, en todo el manuscrito y en la hoja
    g_all = Counter(e.split("+")[0] for r in filas for e in r["ej"])
    g_hoja = Counter(e.split("+")[0] for r in hoja for e in r["ej"])
    res["extra_glifos"] = dict(todo=g_all.most_common(8), hoja=g_hoja.most_common(8))

    # 5. columnas de glifos iniciales y finales
    col = defaultdict(list)
    for folio, n, p, ini, pal in lz:
        if folio in HOJA:
            col[f"{folio}#{p}"].append((n, pal[0][0], pal[0], pal[-1][-1]))
    res["columnas"] = {k: dict(inicial="".join(x[1] for x in v), final="".join(x[3] for x in v),
                               primeras=[x[2] for x in v]) for k, v in col.items()}
    # glifo inicial de línea: ¿la hoja se aparta de Currier A?
    def dist_ini(filtro):
        c = Counter(pal[0][0] for folio, n, p, ini, pal in lz if not ini and filtro(folio))
        t = sum(c.values())
        return {g: round(k / t, 3) for g, k in c.most_common(8)}, t
    res["inicial_A"] = dist_ini(lambda f: vars_.get(f, {}).get("L") == "A" and f not in HOJA)
    res["inicial_hoja"] = dist_ini(lambda f: f in HOJA)

    # 2. palabras exclusivas de la hoja
    fuera = Counter(w for folio, *_, pal in lz if folio not in HOJA for w in pal)
    dentro = Counter(w for folio, *_, pal in lz if folio in HOJA for w in pal)
    vpl = defaultdict(set)
    for w in fuera:
        vpl[len(w)].add(w)
    excl = []
    for w, k in dentro.most_common():
        if fuera[w] == 0:
            vec = a_un_glifo(w, vpl)
            vec.sort(key=lambda v: -fuera[v])
            excl.append(dict(w=w, n=k, vecinas=[(v, fuera[v]) for v in vec[:3]]))
    res["exclusivas"] = dict(total=len(excl), tokens=sum(e["n"] for e in excl), sin_vecina=[e["w"] for e in excl if not e["vecinas"]],
                             repetidas=[e for e in excl if e["n"] >= 2], todas=excl)
    # control: tasa de palabras exclusivas en páginas A de tamaño parecido
    tasas = []
    porpag = defaultdict(Counter)
    for folio, *_, pal in lz:
        porpag[folio].update(pal)
    for f, c in porpag.items():
        n = sum(c.values())
        if n < 150:
            continue
        resto = frec.copy()
        resto.subtract(c)
        ex = sum(k for w, k in c.items() if resto[w] <= 0)
        tasas.append((f, ex / n, vars_.get(f, {}).get("L", "?")))
    for f in HOJA:
        t = [x for x in tasas if x[0] == f][0][1]
        res.setdefault("tasa_exclusivas", {})[f] = dict(tasa=round(t, 3), rango=1 + sum(x[1] > t for x in tasas), de=len(tasas),
                                                       mediana_A=sorted(x[1] for x in tasas if x[2] == "A")[len([x for x in tasas if x[2] == "A"]) // 2])

    # 3. parecido de vocabulario (coseno, sin las 20 palabras más comunes del manuscrito)
    comunes = {w for w, _ in frec.most_common(20)}
    def vec(c):
        return {w: k for w, k in c.items() if w not in comunes}
    def cos(a, b):
        s = sum(a[w] * b.get(w, 0) for w in a)
        return s / math.sqrt(sum(v * v for v in a.values()) * sum(v * v for v in b.values()) + 1e-9)
    sim = {}
    for f in HOJA:
        a = vec(porpag[f])
        lst = sorted(((cos(a, vec(porpag[g])), g) for g in porpag if g != f and sum(porpag[g].values()) >= 100), reverse=True)
        sim[f] = [(g, round(s, 3), vars_.get(g, {}).get("Q", "?"), vars_.get(g, {}).get("L", "?"), vars_.get(g, {}).get("I", "?")) for s, g in lst[:12]]
        sim[f + "_compañeras"] = {g: round(cos(a, vec(porpag[g])), 3) for g in ("f58r", "f58v", "f57r", "f57v", "f65r", "f65v", "f66r", "f66v") if g != f and g in porpag}
    res["parecido"] = sim

    # 4. diferencias ZL / IT2a
    dif = []
    zi = {(f, n): pal for f, n, p, i, pal in lz if f in HOJA}
    ii = {(f, n): pal for f, n, p, i, pal in li if f in HOJA}
    for k in sorted(zi):
        a, b = zi[k], ii.get(k, [])
        if "".join(a) != "".join(b):
            dif.append(dict(linea=f"{k[0]}.{k[1]}", zl=".".join(a), it=".".join(b)))
        elif a != b:
            dif.append(dict(linea=f"{k[0]}.{k[1]}", espacios=True, zl=".".join(a), it=".".join(b)))
    res["zl_vs_it"] = dict(lineas_distintas=sum(1 for d in dif if not d.get("espacios")), solo_espacios=sum(1 for d in dif if d.get("espacios")), detalle=dif)

    # repeticiones consecutivas y series con el mismo prefijo en la hoja
    rep = []
    for folio, n, p, ini, pal in lz:
        if folio in HOJA:
            for a, b in zip(pal, pal[1:]):
                if a == b:
                    rep.append(f"{folio}.{n}: {a} {b}")
    res["repetidas_seguidas"] = rep

    out = RAIZ / "results/imagenes/hoja58.json"
    out.write_text(json.dumps(res, ensure_ascii=False, indent=1))
    # resumen por pantalla
    print("1) carácter de más al inicio de línea: media", round(media, 3), "en", len(filas), "párrafos")
    for r in hoja:
        print("  ", r["folio"], "par", r["par"], f"{r['extra']}/{r['lineas']}", round(r["frac"], 2), "rango", r["rango"], r["ej"])
    print("   top:", [(r["folio"], r["extra"], r["lineas"]) for r in filas[:8]])
    print("   glifos que sobran:", res["extra_glifos"])
    print("   inicial A:", res["inicial_A"], "\n   inicial hoja:", res["inicial_hoja"])
    print("5) columnas:")
    for k, v in res["columnas"].items():
        print("  ", k, "ini", v["inicial"], "fin", v["final"])
    e = res["exclusivas"]
    print("2) exclusivas:", e["total"], "tipos", e["tokens"], "veces; sin vecina a 1 glifo:", e["sin_vecina"])
    print("   repetidas:", [(x["w"], x["n"], x["vecinas"][:1]) for x in e["repetidas"]])
    print("   tasa:", res["tasa_exclusivas"])
    print("3) parecido:")
    for f in HOJA:
        print("  ", f, sim[f][:8])
        print("   compañeras:", sim[f + "_compañeras"])
    print("4) ZL/IT2a:", res["zl_vs_it"]["lineas_distintas"], "líneas distintas,", res["zl_vs_it"]["solo_espacios"], "solo espacios")
    print("   repetidas seguidas:", rep)


if __name__ == "__main__":
    main()
