"""Motor de búsqueda: genera trabajos, los ejecuta en lotes GPU, persiste y reanuda.

Estado:
  state/search.db         SQLite: jobs, results, findings
  state/ckpt/batch.npz    checkpoint del lote en curso (escritura atómica)

Un trabajo = (campaña, página, tokenización, dirección, transposición, lengua, modo, periodo, control).
control='markov1' -> mismo trabajo sobre un texto SINTÉTICO generado con la misma
estadística de pares de tokens (cadena de Markov de orden 1) que la página. Es la línea
base de "cuánto inventa el optimizador" aprovechando solo la estructura local del Voynich.
(Barajar sin más es un control demasiado débil: el Voynich siempre le gana por +0,5.)
"""
from __future__ import annotations

import hashlib
import itertools
import json
import signal
import sqlite3
import time
from pathlib import Path

import numpy as np
import yaml

from . import langmodel, scoring
from .ciphers import substitution, transposition
from .ivtff import parse
from .tokenize import page_tokens, page_word_tokens

ROOT = Path(__file__).resolve().parent.parent
STATE = ROOT / "state"
DB = STATE / "search.db"
CKPT = STATE / "ckpt" / "batch.npz"
TRANSCRIPTION = ROOT / "data" / "raw" / "voynich" / "ZL3b-n.txt"
LANGDIR = ROOT / "data" / "lang"

SCHEMA = """
CREATE TABLE IF NOT EXISTS jobs(
  id INTEGER PRIMARY KEY, campaign TEXT, jkey TEXT UNIQUE,
  page TEXT, scheme TEXT, direction TEXT, transp TEXT, lang TEXT, mode TEXT,
  period INTEGER, control TEXT, iters INTEGER, seed INTEGER,
  status TEXT DEFAULT 'pending', started REAL, finished REAL);
CREATE INDEX IF NOT EXISTS jobs_status ON jobs(status, campaign);
CREATE INDEX IF NOT EXISTS jobs_ctl ON jobs(campaign, page, lang, mode, scheme, period, control);
CREATE TABLE IF NOT EXISTS results(
  job_id INTEGER PRIMARY KEY, best_total REAL, mean_quad REAL, legibility REAL,
  restart_mean REAL, restart_sd REAL, hits_best INTEGER, ntok INTEGER, ct_len INTEGER, kl REAL,
  key_json TEXT, shifts_json TEXT, vocab_json TEXT, plaintext TEXT,
  words_json TEXT, word_z REAL, long_hits INTEGER);
CREATE TABLE IF NOT EXISTS findings(
  id INTEGER PRIMARY KEY, job_id INTEGER UNIQUE, reason TEXT, legibility REAL,
  control_legibility REAL, delta REAL, word_z REAL, created REAL);
"""


def db() -> sqlite3.Connection:
    STATE.mkdir(exist_ok=True)
    con = sqlite3.connect(DB, timeout=120)  # dos trabajadores + refind/export: margen amplio (E34)
    con.row_factory = sqlite3.Row
    con.executescript(SCHEMA)
    cols = {r[1] for r in con.execute("PRAGMA table_info(jobs)")}
    if "scorer" not in cols:  # migración: puntuador (quad | anagram)
        with con:
            con.execute("ALTER TABLE jobs ADD COLUMN scorer TEXT DEFAULT 'quad'")
    if "pos" not in cols:  # migración: cifrado posicional (none | text:K | wordidx:K | word:free | slots)
        with con:
            con.execute("ALTER TABLE jobs ADD COLUMN pos TEXT DEFAULT 'none'")
    if "worker" not in cols:  # migración: quién ejecuta el trabajo (gpu | cpu); NULL = gpu
        with con:
            con.execute("ALTER TABLE jobs ADD COLUMN worker TEXT")
    if "crib" not in cols:  # migración: crib "glifo=valor" (p.ej. "s=et"), 'none' = sin crib
        with con:
            con.execute("ALTER TABLE jobs ADD COLUMN crib TEXT DEFAULT 'none'")
    return con


def load_cfg(name: str) -> dict:
    return yaml.safe_load((ROOT / "config" / f"{name}.yaml").read_text())


# ------------------------------------------------------------------ ciphertext
_PAGES = None


def pages():
    global _PAGES
    if _PAGES is None:
        _PAGES = parse(TRANSCRIPTION)
        _add_combos(_PAGES)
    return _PAGES


def _add_combos(P: dict, max_glyphs: int = 4000):
    """Páginas VIRTUALES (config/pages.yaml: combos) para buscar UNA CLAVE COMÚN a un grupo de
    páginas: líneas intercaladas de todas ellas (línea 1 de cada página, luego la 2...) hasta
    `max_glyphs` glifos (el motor admite 4096 símbolos por trabajo). Así la misma clave tiene que
    valer a la vez para todo el grupo, no para una página (petición del usuario, 2026-12-06)."""
    from .ivtff import Page
    combos = load_cfg("pages").get("combos") or {}
    for name, folios in combos.items():
        src = [P[f] for f in folios if f in P]
        out, items, n, i = [], [], 0, 0
        while n < max_glyphs and any(i < len(p.lines) for p in src):
            for p in src:
                if i < len(p.lines) and n < max_glyphs:
                    ln = p.lines[i]
                    out.append(ln); items.append(("P", ln))
                    n += len(ln.replace(".", "").replace(",", ""))
            i += 1
        pg = Page(name, {"L": src[0].currier if src else "?", "I": "combo"}, out, items)
        P[name] = pg


def build_cipher(words: list[str], scheme: str, direction: str, transp: str, mode: str,
                 scorer: str = "quad", pos: str = "none", vocab: list[str] | None = None,
                 clitic: str | None = None):
    """Palabras EVA -> (ct uint8, vocab, pinfo). Base común de búsqueda y verificación.

    scorer='anagram': se conservan las fronteras de palabra del manuscrito como WB=255
    (única excepción a "ignorar espacios": un anagrama por palabra necesita la palabra).
    pos != 'none': cifrados posicionales (ver ciphers/positional.py); pinfo = {pclass,
    period, fixed} con la clase de posición de cada token. Con un vocab dado (verificación)
    se descartan los tokens que no estén en él.
    """
    from collections import Counter
    from .ciphers import positional
    pcls = None
    pinfo = None
    if scorer == "anagram":
        wt = page_word_tokens(words, scheme, direction)
        if clitic:  # conjunción pegada: el glifo inicial/final se separa como palabra propia
            wt2 = []
            for w in wt:
                pre = [[clitic]] if len(w) > 1 and w[0] == clitic else []
                w = w[1:] if pre else w
                post = [[clitic]] if len(w) > 1 and w[-1] == clitic else []
                w = w[:-1] if post else w
                wt2 += pre + [w] + post
            wt = wt2
        toks = []
        for w in wt:
            toks.extend(w)
            toks.append(None)  # frontera
    elif pos != "none":
        wt = page_word_tokens(words, scheme, direction)
        if pos == "slots":
            wt = positional.slot_tokens(wt)
        else:
            pcls, ncls, fixed = positional.classes([len(w) for w in wt], pos)
            pinfo = {"period": ncls, "fixed": fixed}
        toks = [t for w in wt for t in w]
    elif transp.startswith("wdrop:"):  # nulo posicional: primer/último glifo de cada palabra
        wt = page_word_tokens(words, scheme, direction)
        which = transp.split(":")[1]
        wt = [w[1:] if which == "first" else w[:-1] for w in wt if len(w) > 1]
        toks = [t for w in wt for t in w]
    else:
        toks = page_tokens(words, scheme, direction)
    if vocab is None:
        vocab = [t for t, _ in Counter(t for t in toks if t is not None).most_common()]
        maxtok = langmodel.NL if mode == "mono" else 64
        vocab = vocab[:maxtok]  # tokens más raros fuera (pocas apariciones)
    idx = {t: i for i, t in enumerate(vocab)}
    keep = np.array([t is None or t in idx for t in toks], dtype=bool)
    toks = [t for t, k in zip(toks, keep) if k]
    idx[None] = substitution.WB
    ct = np.array([idx[t] for t in toks], dtype=np.uint8)
    if pcls is not None:  # las clases se calcularon sobre las posiciones originales
        pinfo["pclass"] = pcls[keep]
    return ct, vocab, pinfo


def ciphertext(page: str, scheme: str, direction: str, transp: str, mode: str,
               control: str, seed: int, scorer: str = "quad", pos: str = "none",
               crib: str = "none"):
    """Devuelve (ids uint8, vocab, pinfo). Se descartan glifos ilegibles '?'."""
    words = [w.replace("?", "") for w in pages()[page].text_spaced.split()]
    words = [w for w in words if w]
    clitic = crib.split("=")[0] if crib != "none" else None
    if control.startswith("lshuf"):
        # control "palabras barajadas DENTRO DE CADA LÍNEA" (E39): conserva qué palabras van juntas en la
        # línea y el orden de las líneas; rompe solo el orden exacto de las palabras vecinas
        rng_l = np.random.default_rng(seed ^ 0x11E5)
        words = []
        for ln in pages()[page].lines:
            lw = [w.replace("?", "") for w in ln.replace(",", ".").split(".")]
            lw = [w for w in lw if w]
            words += list(rng_l.permutation(lw)) if lw else []
    if control.startswith("wshuf"):
        # control "palabras barajadas" (E38): mismas palabras del Voynich (misma repetición de palabras
        # enteras) en orden aleatorio. Justo para los anillos: un giro real se rompe al desordenar.
        words = list(np.random.default_rng(seed ^ 0x5EED).permutation(words))
    ct, vocab, pinfo = build_cipher(words, scheme, direction, transp, mode, scorer, pos,
                                    clitic=clitic)
    if control == "shuffle":
        ct = np.random.default_rng(seed ^ 0x5EED).permutation(ct)
    elif control.startswith("markov1"):  # markov1, markov1#2, markov1#3... (semillas distintas)
        ct = markov_surrogate(ct, len(vocab), seed ^ 0x5EED)
    ct = transposition.apply(ct, transp)
    return ct, vocab, pinfo


def markov_surrogate(ct: np.ndarray, ntok: int, seed: int) -> np.ndarray:
    """Texto sintético de igual longitud con las mismas transiciones token->token.
    Las fronteras de palabra (WB) se tratan como un token más (conserva longitudes)."""
    if (ct == substitution.WB).any():
        c2 = np.where(ct == substitution.WB, ntok, ct).astype(np.uint8)
        out = markov_surrogate(c2, ntok + 1, seed)
        return np.where(out == ntok, substitution.WB, out).astype(np.uint8)
    rng = np.random.default_rng(seed)
    T = np.zeros((ntok, ntok))
    np.add.at(T, (ct[:-1], ct[1:]), 1)
    T += 1e-9
    T /= T.sum(axis=1, keepdims=True)
    cdf = np.cumsum(T, axis=1)
    out = np.empty_like(ct)
    out[0] = ct[0]
    u = rng.random(len(ct))
    for i in range(1, len(ct)):
        out[i] = min(int(np.searchsorted(cdf[out[i - 1]], u[i])), ntok - 1)
    return out


# ------------------------------------------------------------------ jobs
def job_key(d: dict) -> str:
    k = "|".join(str(d[k]) for k in ("campaign", "page", "scheme", "direction", "transp",
                                      "lang", "mode", "period", "control"))
    if d.get("scorer", "quad") != "quad":  # las claves antiguas no cambian
        k += "|" + d["scorer"]
    if d.get("pos", "none") != "none":
        k += "|pos=" + d["pos"]
    if d.get("crib", "none") != "none":
        k += "|crib=" + d["crib"]
    return k


def twin_langs(name: str) -> set:
    """Lenguas que una campaña cede a sus gemelas `<name>_<sufijo>` (con `langs` explícitas): `_fr` (E37),
    `_nuevas` (occitano y neerlandés medio, E45)... Así replanificar la original no duplica trabajos."""
    out = set()
    for k, v in load_cfg("search")["campaigns"].items():
        if k.startswith(name + "_") and v.get("langs"):
            out |= set(v["langs"])
    return out


def plan_campaign(name: str) -> int:
    """Inserta en la DB los trabajos de una campaña (idempotente)."""
    cfg = load_cfg("search")["campaigns"][name]
    pg = load_cfg("pages")[cfg.get("pages", "explore")]
    page_list = [p["folio"] if isinstance(p, dict) else p for p in pg]
    langs = cfg.get("langs") or list(load_cfg("languages").keys())
    langs = [l for l in langs if l not in twin_langs(name)]  # sus lenguas viven en campañas gemelas
    con = db()
    n = 0
    rows = []
    scorer = cfg.get("scorer", "quad")
    lang_cfg = load_cfg("languages")
    for page, scheme, transp, lang, mode, period, pos in itertools.product(
            page_list, cfg["schemes"], cfg.get("transps", ["none"]), langs, cfg["modes"],
            cfg.get("periods", [1]), cfg.get("pos", ["none"])):
        if pos == "slots" and mode == "mono":
            continue
        if scorer == "ring" and "odo" in pos.split(":") and period != 2:
            continue  # cuentakilómetros: en una página solo se mueve el 2º anillo  # los alfabetos por posición multiplican los símbolos: solo homofónico
        cribs = ["none"]
        if cfg.get("crib_glyphs"):  # crib: cada glifo candidato = cada conjunción de la lengua
            cribs = [f"{g}={c}" for g in cfg["crib_glyphs"] for c in lang_cfg[lang].get("conj", [])]
        for crib in cribs:
            _plan_variants(rows, cfg, name, page, scheme, transp, lang, mode, period, pos, scorer, crib)
    with con:
        for r in rows:
            cur = con.execute(
                "INSERT OR IGNORE INTO jobs(campaign,jkey,page,scheme,direction,transp,lang,mode,"
                "period,control,iters,seed,scorer,pos,crib) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", r)
            n += cur.rowcount
    return n


def _plan_variants(rows, cfg, name, page, scheme, transp, lang, mode, period, pos, scorer, crib):
    dirs = cfg["directions"]
    variants = [(d, "real") for d in dirs]
    if cfg.get("controls", True):
        # varios controles: con paisajes accidentados (multiletra) uno solo mide la suerte
        # del optimizador, no la señal. Se compara con el MEJOR de ellos. `extra_controls`
        # añade otros tipos (p.ej. wshuf en los anillos, E38).
        # `controls_all_dirs`: controles TAMBIÉN en cada dirección (E43): con modelos que dependen de la
        # posición dentro de la palabra, un real `rev` frente a controles `fwd` no es comparable.
        cdirs = dirs if cfg.get("controls_all_dirs") else ["fwd"]
        for cdir in cdirs:
            for kind in [cfg.get("control_kind", "markov1")] + list(cfg.get("extra_controls", [])):
                variants.append((cdir, kind))
                for i in range(2, int(cfg.get("controls_n", 1)) + 1):
                    variants.append((cdir, f"{kind}#{i}"))
    for direction, control in variants:
        d = dict(campaign=name, page=page, scheme=scheme, direction=direction, transp=transp,
                 lang=lang, mode=mode, period=period, control=control, scorer=scorer, pos=pos,
                 crib=crib)
        k = job_key(d)
        seed = int(hashlib.sha1(k.encode()).hexdigest()[:8], 16)
        rows.append((name, k, page, scheme, direction, transp, lang, mode, period, control,
                     cfg["iters"], seed, scorer, pos, crib))


# ------------------------------------------------------------------ ejecución
class Stopper:
    def __init__(self):
        self.flag = False
        signal.signal(signal.SIGINT, self._h)
        signal.signal(signal.SIGTERM, self._h)

    def _h(self, *_):
        if self.flag:
            raise KeyboardInterrupt
        print("\n[!] Parada solicitada: guardando checkpoint... (Ctrl+C otra vez = salir ya)")
        self.flag = True

    def __call__(self):
        return self.flag


def _specs_for(rows, lms, cfg):
    from .gpu.engine import JobSpec
    specs, meta = [], {}
    for r in rows:
        scorer = r["scorer"] or "quad"
        pos = r["pos"] or "none"
        crib = r["crib"] or "none"
        ct, vocab, pinfo = ciphertext(r["page"], r["scheme"], r["direction"], r["transp"],
                                      r["mode"], r["control"], r["seed"], scorer, pos, crib)
        hp = cfg["modes_params"][r["mode"]]
        multi = r["mode"].startswith("multi")
        specs.append(JobSpec(job_id=r["id"], ct=ct, ntok=len(vocab), lang=r["lang"], mode=r["mode"],
                             period=r["period"], iters=r["iters"], t0=hp["t0"],
                             max_null_types=hp.get("max_null_types", 0),
                             max_null_frac=hp.get("max_null_frac", 1.0), seed=r["seed"],
                             kl_weight=cfg["engine"]["kl_weight"], scorer=scorer,
                             kl2_weight=_kl2(cfg, r["campaign"]),
                             multi_prob=hp.get("multi_prob", 0.0) if multi else 0.0,
                             nunits=int(lms[r["lang"]]["nunits"]) if multi else 25))
        if crib != "none":  # crib: congelar el glifo al valor (letra o unidad multiletra)
            g, val = crib.split("=")
            if g in vocab:
                from .langmodel import unit_strings
                us = unit_strings(lms[r["lang"]])
                if val in us:
                    specs[-1].frozen_tok, specs[-1].frozen_val = vocab.index(g), us.index(val)
        if pinfo:
            specs[-1].period = pinfo["period"]
            specs[-1].pclass = pinfo["pclass"]
            specs[-1].fixed_shifts = pinfo["fixed"]
        meta[r["id"]] = (ct, vocab, pinfo)
    return specs, meta


def _kl2(cfg: dict, campaign: str) -> float:
    c = cfg["campaigns"].get(campaign, {})
    return float(c.get("kl2_weight", cfg["engine"].get("kl2_weight", 0.0)))


def load_lms(langs) -> dict:
    out = {}
    for l in langs:
        m = langmodel.load(LANGDIR / l)
        m["words"] = scoring.load_words(l)
        out[l] = m
    return out


def run(campaign: str | None = None, max_batches: int | None = None):
    from .gpu.engine import Batch, cpu_backend
    cfg = load_cfg("search")
    eng = cfg["engine"]
    con = db()
    # dos trabajadores pueden convivir (GPU y CPU): cada uno con su checkpoint y sus trabajos
    worker = "cpu" if cpu_backend() else "gpu"
    if campaign and cfg["campaigns"].get(campaign, {}).get("strategy") == "rings":
        # anillos: solver de backtracking por diccionario en CPU (voynich/rings.py)
        if worker == "gpu":
            print(f"La campaña {campaign} es solo de CPU (anillos): el trabajador GPU la salta.")
            return
        import os
        from . import rings
        rings.run(campaign, threads=int(os.environ.get("OMP_NUM_THREADS", "22")), stop=Stopper())
        return
    CKPT = STATE / "ckpt" / ("batch_cpu.npz" if worker == "cpu" else "batch.npz")
    mine = "COALESCE(worker,'gpu')=?"
    CKPT.parent.mkdir(parents=True, exist_ok=True)
    stop = Stopper()
    lms_cache: dict = {}
    if worker == "cpu":
        from .gpu.safety import CpuGuard
        guard = CpuGuard(cfg.get("cpu_safety"))
    else:
        from .gpu.safety import GpuGuard
        guard = GpuGuard(cfg.get("gpu_safety"))
    nb = 0
    while not stop() and (max_batches is None or nb < max_batches):
        # 1) lote interrumpido -> se retoma; 2) si no, siguiente lote pendiente
        resumed = False
        rows = con.execute(f"SELECT * FROM jobs WHERE status='running' AND {mine} ORDER BY id",
                           (worker,)).fetchall()
        if rows and CKPT.exists():
            resumed = True
        else:
            if rows:
                with con:
                    con.execute(f"UPDATE jobs SET status='pending' WHERE status='running' AND {mine}",
                                (worker,))
            ready = sorted(p.parent.name for p in LANGDIR.glob("*/model.npz"))
            q = ("SELECT * FROM jobs WHERE status='pending' AND lang IN (%s)"
                 % ",".join("?" * len(ready)))
            args: tuple = tuple(ready)
            if campaign:
                q += " AND campaign=?"
                args += (campaign,)
            # reserva atómica (el otro trabajador no puede coger los mismos trabajos)
            con.execute("BEGIN IMMEDIATE")
            rows = con.execute(q + " ORDER BY id LIMIT ?", args + (eng["jobs_per_batch"],)).fetchall()
            con.executemany("UPDATE jobs SET status='running', worker=?, started=? WHERE id=?",
                            [(worker, time.time(), r["id"]) for r in rows])
            con.commit()
            if not rows:
                print("No quedan trabajos pendientes.")
                break
        langs = {r["lang"] for r in rows}
        for l in langs - lms_cache.keys():
            lms_cache.update(load_lms([l]))
        specs, meta = _specs_for(rows, lms_cache, cfg)
        batch = Batch(specs, lms_cache, eng["blocks_per_job"])
        if not (resumed and batch.load(CKPT)):
            # estrategia beam+sa: árbol con poda -> claves iniciales para el recocido
            for i, (sp, r) in enumerate(zip(specs, rows)):
                strat = cfg["campaigns"].get(r["campaign"], {}).get("strategy", "sa")
                if strat == "beam+sa" and sp.scorer == "quad" and not stop():
                    from .gpu.engine import beam_search
                    print(f"\r  árbol con poda {i+1}/{len(specs)} (#{r['id']})   ", end="", flush=True)
                    sp.init_keys = beam_search(sp, lms_cache[sp.lang], width=batch.nthreads_job,
                                               per_parent=eng.get("beam_per_parent", 12),
                                               stop=stop, guard=guard)
            if stop():
                print("\nParado durante el árbol (no hay nada que guardar: se repetirá).")
                with con:
                    con.executemany("UPDATE jobs SET status='pending' WHERE id=?",
                                    [(r["id"],) for r in rows])
                break
            batch.init_state()
            with con:
                con.executemany("UPDATE jobs SET status='running', started=? WHERE id=?",
                                [(time.time(), r["id"]) for r in rows])
        t = time.time()
        label = f"lote {rows[0]['id']}-{rows[-1]['id']} ({len(rows)} trabajos{', reanudado' if resumed else ''})"

        def prog(p, _t=t):
            print(f"\r  {label}: {p*100:5.1f}%  {time.time()-_t:6.1f}s  {guard.status()}   ",
                  end="", flush=True)

        finished = batch.run(CKPT, stop, ckpt_every=eng["checkpoint_seconds"],
                             target_launch_s=eng["target_launch_seconds"], on_progress=prog,
                             guard=guard)
        print()
        if not finished:
            print(f"Checkpoint guardado en {CKPT}. Relanza `scripts/vms search` para continuar.")
            break
        _store_results(con, batch.results(), meta, lms_cache, rows, eng["kl_weight"], cfg)
        CKPT.unlink(missing_ok=True)
        evaluate_findings(con, cfg)
        nb += 1


def _store_results(con, results, meta, lms, rows, kl_weight=0.0, cfg=None):
    by_id = {r["id"]: r for r in rows}
    with con:
        for res in results:
            r = by_id[res["job_id"]]
            ct, vocab, pinfo = meta[res["job_id"]]
            lm = lms[r["lang"]]
            per = pinfo["period"] if pinfo else r["period"]
            shifts = res["shifts"] if not pinfo else _job_shifts(res, pinfo)
            words = substitution.decrypt_words(ct, res["key"], shifts or [0], per, lm["units"],
                                               pinfo["pclass"] if pinfo else None)
            if (r["scorer"] or "quad") == "anagram":
                ev = scoring.evaluate_anagram(words, lm, kl_weight)
                text = " ".join(substitution.ids_to_str(w) for w in words)
            else:
                plain = np.array([l for w in words for l in w], dtype=np.uint8)
                ev = scoring.evaluate(plain, lm, kl_weight, _kl2(cfg, r["campaign"]) if cfg else 0.0)
                text = substitution.ids_to_str(plain)
            con.execute(
                "INSERT OR REPLACE INTO results VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (res["job_id"], res["best_total"], ev["mean_quad"], ev["legibility"],
                 res["restart_mean"], res["restart_sd"], res["hits_best"], len(vocab), len(ct),
                 ev["kl"],
                 json.dumps(res["key"]), json.dumps(shifts), json.dumps(vocab),
                 text, json.dumps(ev["words"]), ev["word_z"],
                 ev["long_hits"]))
            con.execute("UPDATE jobs SET status='done', finished=? WHERE id=?",
                        (time.time(), res["job_id"]))


def _job_shifts(res: dict, pinfo: dict) -> list:
    """Desplazamientos reales de un trabajo posicional (results() solo trae `period` de ellos)."""
    if pinfo["fixed"] is not None:
        return list(pinfo["fixed"])
    return res["shifts"]


def evaluate_findings(con, cfg):
    """Hallazgo = supera claramente a su control (texto sintético con la misma estructura local).

    Nunca se usan umbrales absolutos: con homófonos el optimizador alcanza legibilidad ~1
    incluso sobre texto sintético, así que solo cuenta la diferencia con el control.
    Se evalúa cuando el control de esa configuración ya está hecho.
    """
    th = cfg["findings"]
    with con:  # se recalculan enteros: si llegan controles más fuertes, el hallazgo cae
        con.execute("DELETE FROM findings")
    ctl_cond = """c.control!='real' AND c.campaign=j.campaign AND c.page=j.page
               AND (c.direction=j.direction OR NOT EXISTS (SELECT 1 FROM jobs c2 WHERE c2.campaign=j.campaign
                    AND c2.page=j.page AND c2.scheme=j.scheme AND c2.lang=j.lang AND c2.mode=j.mode
                    AND c2.control!='real' AND c2.direction=j.direction AND c2.direction!='fwd'))
               AND c.scheme=j.scheme AND c.transp=j.transp AND c.lang=j.lang
               AND c.mode=j.mode AND c.period=j.period
               AND IFNULL(c.scorer,'quad')=IFNULL(j.scorer,'quad')
               AND IFNULL(c.pos,'none')=IFNULL(j.pos,'none')
               AND IFNULL(c.crib,'none')=IFNULL(j.crib,'none')"""
    q = f"""
    SELECT j.id, r.legibility, r.word_z, r.long_hits, length(r.plaintext) AS plain_len,
      (SELECT MAX(rc.legibility) FROM jobs c JOIN results rc ON rc.job_id=c.id WHERE {ctl_cond}) AS ctl,
      (SELECT MAX(rc.word_z) FROM jobs c JOIN results rc ON rc.job_id=c.id WHERE {ctl_cond}) AS ctl_wz
    FROM jobs j JOIN results r ON r.job_id=j.id
    WHERE j.control='real'"""
    with con:
        for row in con.execute(q).fetchall():
            ctl = row["ctl"]
            if ctl is None:
                continue  # el control aún no se ha ejecutado
            # un texto auténtico de ~2000 letras SIEMPRE tiene word_z >= 2,4 en las 9 lenguas;
            # los bucles de sílabas ("serasera...") dan word_z negativo aunque puntúen alto
            if row["word_z"] < th.get("min_word_z_any", 2.0):
                continue
            # cordura: mejor que letras al azar y con texto suficiente (anillos con espacio cifrado:
            # legibilidad negativa "mejor" que un control aún peor, sobre 33 letras descifradas)
            if row["legibility"] <= th.get("min_legibility_abs", 0.0):
                continue
            if row["plain_len"] is not None and row["plain_len"] < th.get("min_plain_len", 200):
                continue
            reasons = []
            delta = row["legibility"] - ctl
            if delta >= th["min_delta_vs_control"]:
                reasons.append(f"legibilidad +{delta:.3f} sobre control")
            dwz = row["word_z"] - (row["ctl_wz"] or 0.0)
            if (dwz >= th["min_word_z_vs_control"] and row["word_z"] >= th.get("min_word_z", 3.0)
                    and row["long_hits"] >= th["min_long_hits"] and delta > 0):
                reasons.append(f"palabras z={row['word_z']:.1f} (+{dwz:.1f} sobre control, "
                               f"{row['long_hits']} largas)")
            if reasons:
                con.execute("INSERT OR IGNORE INTO findings(job_id,reason,legibility,"
                            "control_legibility,delta,word_z,created) VALUES (?,?,?,?,?,?,?)",
                            (row["id"], "; ".join(reasons), row["legibility"], ctl, delta,
                             row["word_z"], time.time()))
    export_findings(con)


def export_findings(con):
    """results/findings.json: copia versionable de los hallazgos (la DB no se versiona)."""
    rows = con.execute("""SELECT f.*, j.campaign, j.page, j.scheme, j.direction, j.transp, j.lang,
                          j.mode, j.period, r.key_json, r.shifts_json, r.vocab_json, r.plaintext,
                          r.words_json FROM findings f JOIN jobs j ON j.id=f.job_id
                          JOIN results r ON r.job_id=j.id ORDER BY f.delta DESC""").fetchall()
    out = ROOT / "results" / "findings.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps([dict(r) for r in rows], indent=1, ensure_ascii=False))
    from . import archive
    archive.update(con)  # archivo permanente results/hallazgos/ (nunca borra)


# ------------------------------------------------------------------ verificación
def verify(job_id: int, folios: list[str] | None = None) -> list[dict]:
    """Aplica la clave de un trabajo (sin re-optimizar) a otras páginas."""
    con = db()
    j = con.execute("SELECT * FROM jobs WHERE id=?", (job_id,)).fetchone()
    r = con.execute("SELECT * FROM results WHERE job_id=?", (job_id,)).fetchone()
    vocab = json.loads(r["vocab_json"])
    key = json.loads(r["key_json"])
    shifts = json.loads(r["shifts_json"]) or [0]
    lm = load_lms([j["lang"]])[j["lang"]]
    folios = folios or load_cfg("pages")["verify"]
    out = []
    klw = load_cfg("search")["engine"]["kl_weight"]
    scorer = j["scorer"] or "quad"
    for f in folios:
        words = [w.replace("?", "") for w in pages()[f].text_spaced.split()]
        words = [w for w in words if w]
        if scorer == "anagram":
            # misma preparación que en la búsqueda (incluida la conjunción separada de los cribs; E79)
            crib = j["crib"] or "none"
            ct, _, _ = build_cipher(words, j["scheme"], j["direction"], "none", j["mode"], scorer, vocab=vocab,
                                    clitic=crib.split("=")[0] if crib != "none" else None)
            ntoks_all = sum(len(w) for w in page_word_tokens(words, j["scheme"], j["direction"]))
            dw = substitution.decrypt_words(ct, key, shifts, j["period"], lm["units"])
            ev = scoring.evaluate_anagram(dw, lm, klw)
            sample = " ".join(substitution.ids_to_str(w) for w in dw)[:200]
            cov = (ct != substitution.WB).sum() / max(1, ntoks_all)
        elif (j["pos"] or "none") != "none":
            ct, _, pinfo = build_cipher(words, j["scheme"], j["direction"], j["transp"], j["mode"],
                                        scorer, j["pos"], vocab=vocab)
            per = pinfo["period"] if pinfo else j["period"]
            plain = substitution.decrypt(ct, key, shifts, per, lm["units"],
                                         pinfo["pclass"] if pinfo else None)
            ev = scoring.evaluate(plain, lm, klw, _kl2(load_cfg("search"), j["campaign"]))
            sample = substitution.ids_to_str(plain[:200])
            cov = len(ct) / max(1, sum(len(w) for w in page_word_tokens(words, j["scheme"], j["direction"])))
        else:
            # build_cipher también quita el primer/último glifo en `wdrop:` (antes aquí no se quitaba: E79)
            ct, _, _ = build_cipher(words, j["scheme"], j["direction"], j["transp"], j["mode"], vocab=vocab)
            toks = page_tokens(words, j["scheme"], j["direction"])
            ct = transposition.apply(ct, j["transp"])
            plain = substitution.decrypt(ct, key, shifts, j["period"], lm["units"])
            ev = scoring.evaluate(plain, lm, klw, _kl2(load_cfg("search"), j["campaign"]))
            sample = substitution.ids_to_str(plain[:200])
            cov = len(ct) / max(1, len(toks))
        out.append({"folio": f, "coverage": cov, **ev, "sample": sample})
    return out
