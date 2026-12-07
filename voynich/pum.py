"""Cifrados de "TODO O NADA" ("pum"): sin pistas parciales hasta acertar la parte estructural.

Idea: la clave se separa en una parte ESTRUCTURAL con pocas opciones (clave de
transposición, salto, ruta, nulos posicionales, agrupación verbosa...) y una SUSTITUCIÓN.
La estructural se ENUMERA ENTERA y cada candidato se evalúa con una huella INVARIANTE A LA
SUSTITUCIÓN: si la parte estructural es la buena, el texto deshecho tiene el perfil de una
lengua aunque la sustitución siga sin resolver ("pum"). Los mejores candidatos de cada
familia pasan a la GPU (campaña `pum`) para resolver su sustitución.

Huella: d12 = h1 - h2 (cuánto predice un símbolo al siguiente) y d23 = h2 - h3 (cuánto
añade el par anterior). Distancia a la lengua D = |d12 - T12| + |d23 - T23|, con T medido
en las 9 lenguas a la MISMA longitud (los sesgos de muestra pequeña se igualan).

Familias enumeradas por página:
  ckey:PERM   transposición columnar con palabra clave (anchos 2-8, todas las permutaciones)
  dec:K       decimación (se escribió tomando cada K-ésimo símbolo)
  snake:W     bustrófedon (filas de ancho W, alternas al revés)
  rail:K / col:W   rail fence y columnar simple
  nth:K:R     nulos en posiciones fijas (cada K-ésimo símbolo)
  wdrop:first|last  nulo posicional: primer / último glifo de cada palabra
Y sobre el manuscrito entero:
  agrupación verbosa aprendida (qué secuencias de glifos son UNA letra) por fusiones sucesivas
"""
from __future__ import annotations

import itertools
import json
from math import gcd
from pathlib import Path

import numpy as np

from .ciphers import transposition as T

ROOT = Path(__file__).resolve().parent.parent


# ---------------------------------------------------------------- huella invariante
def fingerprint(ids: np.ndarray) -> tuple[float, float, float, int]:
    ids = np.asarray(ids, dtype=np.int64)
    n = len(ids)
    if n < 10:
        return 0.0, 0.0, 0.0, 0
    _, ids = np.unique(ids, return_inverse=True)
    k = int(ids.max()) + 1

    def H(x):
        c = np.bincount(x)
        c = c[c > 0] / len(x)
        return float(-(c * np.log2(c)).sum())
    h1 = H(ids)
    H12 = H(ids[:-1] * k + ids[1:])
    tri = (ids[:-2] * k + ids[1:-1]) * k + ids[2:]
    _, tri = np.unique(tri, return_inverse=True)
    H123 = H(tri)
    h2, h3 = H12 - h1, H123 - H12
    return h1, h1 - h2, h2 - h3, k


_TARGETS: dict[int, tuple[float, float]] = {}


def targets(n: int, samples: int = 4) -> tuple[float, float]:
    """(T12, T23) medios de las 9 lenguas para textos de longitud n."""
    key = int(round(n, -2))
    if key in _TARGETS:
        return _TARGETS[key]
    import yaml
    from .langmodel import to_ids
    d12, d23 = [], []
    for l in yaml.safe_load((ROOT / "config" / "languages.yaml").read_text()):
        f = ROOT / "data" / "lang" / l / "corpus.txt"
        if not f.exists():
            continue
        txt = f.read_text().replace(" ", "")
        for s in range(samples):
            a = (len(txt) - n) * (s + 1) // (samples + 1)
            _, x12, x23, _ = fingerprint(to_ids(txt[a:a + n]))
            d12.append(x12); d23.append(x23)
    _TARGETS[key] = (float(np.mean(d12)), float(np.mean(d23)))
    return _TARGETS[key]


def distance(fp, tg) -> float:
    return abs(fp[1] - tg[0]) + abs(fp[2] - tg[1])


# ---------------------------------------------------------------- familias por página
def candidates(n: int):
    yield "none", None
    for W in range(2, 9):
        for perm in itertools.permutations(range(W)):
            if list(perm) != list(range(W)):
                yield "ckey:" + "".join(np.base_repr(p, 36) for p in perm), ("ckey", perm)
    for k in range(2, min(n, 400)):
        if gcd(k, n) == 1:
            yield f"dec:{k}", ("dec", k)
    for w in range(2, 61):
        yield f"snake:{w}", ("snake", w)
    for r in range(2, 11):
        yield f"rail:{r}", ("rail", r)
    for w in range(2, 41):
        yield f"col:{w}", ("col", w)
    for k in range(2, 7):
        for r in range(k):
            yield f"nth:{k}:{r}", ("nth", k, r)


def _apply(ct, spec):
    if spec is None:
        return ct
    if spec[0] == "ckey":
        return T.keyed_columnar_decode(ct, spec[1])
    if spec[0] == "nth":
        return T.nth_drop(ct, spec[1], spec[2])
    return {"dec": T.decimation_decode, "snake": T.snake_decode, "rail": T.rail_fence_decode,
            "col": T.columnar_decode}[spec[0]](ct, spec[1])


def family(name: str) -> str:
    return name.split(":")[0]


def scan_page(folio: str, scheme: str, direction: str = "fwd") -> list[dict]:
    from .search import build_cipher, pages
    words = [w.replace("?", "") for w in pages()[folio].text_spaced.split()]
    words = [w for w in words if w]
    ct, vocab, _ = build_cipher(words, scheme, direction, "none", "homo")
    tg = targets(len(ct))
    out = []
    for name, spec in candidates(len(ct)):
        fp = fingerprint(_apply(ct, spec))
        out.append({"spec": name, "fam": family(name), "D": distance(fp, tg), "d12": fp[1],
                    "d23": fp[2], "nsym": fp[3]})
    for which in ("first", "last"):
        c2, _, _ = build_cipher(words, scheme, direction, f"wdrop:{which}", "homo")
        fp = fingerprint(c2)
        out.append({"spec": f"wdrop:{which}", "fam": "wdrop", "D": distance(fp, targets(len(c2))),
                    "d12": fp[1], "d23": fp[2], "nsym": fp[3]})
    return out


# ---------------------------------------------------------------- agrupación verbosa
def learn_grouping(max_steps: int = 40, max_symbols: int = 40, section: str | None = None,
                   cand_pairs: int = 40, verbose: bool = True) -> dict:
    """Fusiones sucesivas de pares de glifos (dentro de palabra) y/o declarar un glifo nulo,
    eligiendo en cada paso lo que más acerca la huella a la de una lengua."""
    from collections import Counter
    from .search import pages
    words = []
    for p in pages().values():
        if section and p.currier != section:
            continue
        for w in p.text_spaced.split():
            w = w.replace("?", "")
            if w:
                words.append(list(w))
    n0 = sum(len(w) for w in words)

    def stream(ws):
        toks = [t for w in ws for t in w]
        voc = {t: i for i, t in enumerate(sorted(set(toks)))}
        return np.array([voc[t] for t in toks], dtype=np.int64)

    def D_of(ws):
        s = stream(ws)
        fp = fingerprint(s)
        pen = max(0, fp[3] - max_symbols) * 0.05  # inventario demasiado grande
        return distance(fp, targets(len(s))) + pen, fp

    def merge(ws, a, b):
        out = []
        for w in ws:
            r, i = [], 0
            while i < len(w):
                if i + 1 < len(w) and w[i] == a and w[i + 1] == b:
                    r.append(a + b); i += 2
                else:
                    r.append(w[i]); i += 1
            out.append(r)
        return out

    def drop(ws, t):
        return [[x for x in w if x != t] for w in ws if any(x != t for x in w)]

    cur = words
    Dc, fpc = D_of(cur)
    steps = [{"op": "inicio", "D": Dc, "d12": fpc[1], "d23": fpc[2], "nsym": fpc[3]}]
    if verbose:
        print(f"inicio: D={Dc:.3f} d12={fpc[1]:.2f} d23={fpc[2]:.2f} símbolos={fpc[3]}")
    merges, drops = [], []
    for _ in range(max_steps):
        pairs = Counter((w[i], w[i + 1]) for w in cur for i in range(len(w) - 1))
        best = None
        for (a, b), _c in pairs.most_common(cand_pairs):
            ws = merge(cur, a, b)
            D, fp = D_of(ws)
            if best is None or D < best[0]:
                best = (D, fp, ("merge", a, b), ws)
        for t, _c in Counter(x for w in cur for x in w).most_common(25):
            ws = drop(cur, t)
            D, fp = D_of(ws)
            if best is None or D < best[0]:
                best = (D, fp, ("drop", t), ws)
        if best is None or best[0] >= Dc - 1e-4:
            break
        Dc, fpc, op, cur = best
        if op[0] == "merge":
            merges.append([op[1], op[2]])
        else:
            drops.append(op[1])
        steps.append({"op": " ".join(op), "D": Dc, "d12": fpc[1], "d23": fpc[2], "nsym": fpc[3]})
        if verbose:
            print(f"{op}: D={Dc:.3f} d12={fpc[1]:.2f} d23={fpc[2]:.2f} símbolos={fpc[3]}")
    tg = targets(len(stream(cur)))
    return {"section": section or "todo", "merges": merges, "drops": drops, "steps": steps,
            "target": tg, "n_glifos": n0}


# ---------------------------------------------------------------- informe y cola
def scan_and_plan(folios: list[str] | None = None, schemes=("eva", "glyph"), top: int = 3,
                  campaign: str = "pum") -> int:
    """Enumera todas las familias en cada página, escribe results/pum/ y encola en la GPU los
    `top` mejores candidatos de cada familia (para resolver su sustitución con controles)."""
    import yaml
    from .search import _plan_variants, db, load_cfg
    cfg = load_cfg("search")["campaigns"][campaign]
    folios = folios or [p["folio"] for p in load_cfg("pages")["explore"]]
    from .search import twin_langs
    langs = cfg.get("langs") or list(load_cfg("languages").keys())
    if not cfg.get("langs"):
        langs = [l for l in langs if l not in twin_langs(campaign)]
    outdir = ROOT / "results" / "pum"
    outdir.mkdir(parents=True, exist_ok=True)
    rows, summary = [], []
    for folio in folios:
        for scheme in schemes:
            res = scan_page(folio, scheme)
            base = next(r for r in res if r["spec"] == "none")
            md = [f"# Familias \"todo o nada\" — {folio} · `{scheme}`", "",
                  f"Identidad (sin transformar): D={base['D']:.3f} d12={base['d12']:.2f} "
                  f"d23={base['d23']:.2f}. Menor D = más parecido a una lengua.", "",
                  "| familia | candidatos | mejor | D mejor | z del mejor | ¿mejor que identidad? |",
                  "|---|---|---|---|---|---|"]
            fams = sorted({r["fam"] for r in res if r["fam"] != "none"})
            for fam in fams:
                rs = sorted([r for r in res if r["fam"] == fam], key=lambda r: r["D"])
                Ds = np.array([r["D"] for r in rs])
                z = (Ds.mean() - Ds[0]) / (Ds.std() + 1e-9) if len(Ds) > 2 else float("nan")
                md.append(f"| {fam} | {len(rs)} | `{rs[0]['spec']}` | {rs[0]['D']:.3f} | {z:.1f} | "
                          f"{'**sí**' if rs[0]['D'] < base['D'] - 0.02 else 'no'} |")
                summary.append((folio, scheme, fam, rs[0]["spec"], rs[0]["D"], base["D"], z))
                for r in rs[:top]:
                    for lang in langs:
                        for mode in cfg["modes"]:
                            _plan_variants(rows, cfg, campaign, folio, scheme, r["spec"], lang,
                                           mode, 1, "none", "quad", "none")
            (outdir / f"{folio}_{scheme}.md").write_text("\n".join(md) + "\n")
            print(f"{folio} {scheme}: identidad D={base['D']:.3f}; " + ", ".join(
                f"{s[2]} {s[4]:.3f}" for s in summary if s[0] == folio and s[1] == scheme))
    con = db()
    n = 0
    with con:
        for r in rows:
            n += con.execute(
                "INSERT OR IGNORE INTO jobs(campaign,jkey,page,scheme,direction,transp,lang,mode,"
                "period,control,iters,seed,scorer,pos,crib) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                r).rowcount
    return n
