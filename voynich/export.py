"""Exportación versionable de resultados y huellas de los datos (para replicar sin la DB).

  results/campanas/<campaña>.csv   una fila por trabajo terminado: configuración completa,
                                   métricas y los primeros 120 caracteres del descifrado
  results/manifest_datos.json      sha256 de la transcripción y de cada corpus, estadísticas de
                                   cada modelo de lengua, commit, versiones y GPU
"""
from __future__ import annotations

import csv
import hashlib
import json
import platform
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

COLS = ["id", "campaign", "page", "scheme", "direction", "transp", "lang", "mode", "period",
        "pos", "crib", "scorer", "control", "iters", "seed", "legibility", "word_z", "long_hits",
        "kl", "hits_best", "ntok", "ct_len", "key_json", "shifts_json", "vocab_json", "plaintext"]


def export_campaigns() -> list[Path]:
    from .search import db
    con = db()
    outdir = ROOT / "results" / "campanas"
    outdir.mkdir(parents=True, exist_ok=True)
    paths = []
    for (camp,) in con.execute("SELECT DISTINCT campaign FROM jobs ORDER BY campaign").fetchall():
        rows = con.execute(
            """SELECT j.id, j.campaign, j.page, j.scheme, j.direction, j.transp, j.lang, j.mode,
                      j.period, IFNULL(j.pos,'none') pos, IFNULL(j.crib,'none') crib,
                      IFNULL(j.scorer,'quad') scorer, j.control, j.iters, j.seed,
                      r.legibility, r.word_z, r.long_hits, r.kl, r.hits_best, r.ntok, r.ct_len,
                      r.key_json, r.shifts_json, r.vocab_json, substr(r.plaintext, 1, 120) plaintext
               FROM jobs j JOIN results r ON r.job_id=j.id WHERE j.campaign=? ORDER BY j.id""",
            (camp,)).fetchall()
        if not rows:
            continue
        p = outdir / f"{camp}.csv"
        with open(p, "w", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(COLS)
            for r in rows:
                w.writerow([round(r[c], 4) if isinstance(r[c], float) else r[c] for c in COLS])
        paths.append(p)
    return paths


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def manifest() -> Path:
    import numpy as np
    out = {"generado": subprocess.run(["date", "-Iseconds"], capture_output=True, text=True).stdout.strip()}
    try:
        out["commit"] = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True,
                                       text=True).stdout.strip()
    except Exception:  # noqa: BLE001
        pass
    out["python"] = platform.python_version()
    out["numpy"] = np.__version__
    try:
        import cupy as cp
        out["cupy"] = cp.__version__
        out["gpu"] = cp.cuda.runtime.getDeviceProperties(0)["name"].decode()
        out["cuda_driver"] = cp.cuda.runtime.driverGetVersion()
    except Exception as e:  # noqa: BLE001
        out["gpu"] = f"no disponible ({e})"
    out["transcripcion"] = {p.name: {"sha256": _sha(p), "bytes": p.stat().st_size}
                            for p in sorted((ROOT / "data" / "raw" / "voynich").glob("*.txt"))}
    out["corpus"] = {}
    for d in sorted((ROOT / "data" / "raw" / "corpus").glob("*")):
        out["corpus"][d.name] = {p.name: {"sha256": _sha(p), "bytes": p.stat().st_size}
                                 for p in sorted(d.glob("*.txt"))}
    out["modelos"] = {}
    for d in sorted((ROOT / "data" / "lang").glob("*")):
        st = d / "stats.json"
        if st.exists():
            s = json.loads(st.read_text())
            out["modelos"][d.name] = {k: s[k] for k in ("n_words", "n_letters", "ceiling", "floor")
                                      if k in s}
            out["modelos"][d.name]["units"] = s.get("units")
            out["modelos"][d.name]["model_sha256"] = _sha(d / "model.npz")
    p = ROOT / "results" / "manifest_datos.json"
    p.write_text(json.dumps(out, indent=1, ensure_ascii=False))
    return p
