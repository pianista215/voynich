"""Archivo permanente de hallazgos: results/hallazgos/

Cada hallazgo que aparece alguna vez tiene su fichero <job>_<lengua>_<folio>.md con todo lo
necesario para entenderlo y recuperarlo aunque se pierda la base de datos:
  - cómo se llegó: campaña, página, tokenización, dirección, transposición, lengua, modo,
    periodo, puntuador, estrategia, iteraciones, semilla, motivo del hallazgo
  - la clave completa y legible (glifo -> letra / dígrafo / nulo) + JSON para máquina
  - transcripción EVA de la página (ZL3b) y texto descifrado (continuo y con los espacios
    del manuscrito)
  - sus controles (texto sintético) y la verificación en otras páginas
Los ficheros NUNCA se borran: si un hallazgo deja de cumplir los criterios (p.ej. llegan
controles más fuertes) se marca como RETIRADO con fecha en el propio fichero y en el índice.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIR = ROOT / "results" / "hallazgos"
STATE = DIR / "index.json"


def _now() -> str:
    return time.strftime("%Y-%m-%d %H:%M")


def _key_table(vocab, key, units_str) -> list[str]:
    rows = ["| glifo (EVA) | → | en claro |", "|---|---|---|"]
    for i, g in enumerate(vocab):
        v = key[i] if i < len(key) else None
        if v is None:
            continue
        u = units_str[v] if v < len(units_str) else "?"
        rows.append(f"| `{g}` | → | {'∅ (nulo/espacio)' if u == '' else '`' + u + '`'} |")
    return rows


def _spaced_reading(job, vocab, key, shifts, lm) -> str | None:
    """Descifrado palabra a palabra respetando los espacios del manuscrito."""
    from .ciphers.substitution import NULLSYM
    from .langmodel import ALPHABET, NL
    from .search import pages
    from .tokenize import page_word_tokens
    if job["transp"] != "none" or (job["pos"] or "none") != "none":
        return None
    words = [w.replace("?", "") for w in pages()[job["page"]].text_spaced.split()]
    idx = {t: i for i, t in enumerate(vocab)}
    units = lm["units"]
    out, pos = [], 0
    for wt in page_word_tokens([w for w in words if w], job["scheme"], job["direction"]):
        s = ""
        for t in wt:
            if t not in idx:
                s += "·"
                continue
            u = units[key[idx[t]]]
            shv = int(shifts[pos % job["period"]]) if job["period"] > 1 else 0
            s += "".join(ALPHABET[(int(u[1 + k]) + shv) % NL] for k in range(int(u[0])))
            pos += 1
        out.append(s or "∅")
    return " ".join(out)


def _render(con, fid_row, info) -> str:
    from .langmodel import unit_strings
    from .search import load_cfg, load_lms, pages, verify
    jid = fid_row["job_id"]
    j = con.execute("SELECT * FROM jobs WHERE id=?", (jid,)).fetchone()
    r = con.execute("SELECT * FROM results WHERE job_id=?", (jid,)).fetchone()
    cfg = load_cfg("search")
    camp = cfg["campaigns"].get(j["campaign"], {})
    lm = load_lms([j["lang"]])[j["lang"]]
    vocab, key = json.loads(r["vocab_json"]), json.loads(r["key_json"])
    shifts = json.loads(r["shifts_json"]) or [0]
    ustr = unit_strings(lm)
    page = pages()[j["page"]]
    status = info["status"]
    L = [f"# Hallazgo #{jid} — {j['lang']} · {j['page']} · {j['mode']}", "",
         f"**Estado: {status.upper()}**"
         + (f" (retirado el {info['retired']}: dejó de superar a sus controles)" if status == "retirado" else ""),
         f"· primera vez: {info['first_seen']} · última comprobación: {info['last_seen']}", "",
         *( [f"**Veredicto manual:** {info['verdict']} — {info.get('verdict_note', '')} ({info.get('verdict_date', '')})", ""]
            if info.get("verdict") else [] ),
         f"**Motivo:** {fid_row['reason'] if fid_row['reason'] else info.get('reason', '')}", "",
         "## Cómo se llegó", "",
         "| parámetro | valor |", "|---|---|",
         f"| campaña | `{j['campaign']}` |",
         f"| página (folio) | `{j['page']}` — Currier {page.currier}, ilustración {page.illustration}, mano {page.vars.get('H')} |",
         f"| tokenización | `{j['scheme']}` |",
         f"| dirección | `{j['direction']}` (fwd normal · rev página invertida · wordrev cada palabra invertida) |",
         f"| transposición previa | `{j['transp']}` |",
         f"| lengua | `{j['lang']}` |",
         f"| modo de cifrado | `{j['mode']}` |",
         f"| periodo (Alberti/Vigenère) | {j['period']} |",
         f"| cifrado posicional | `{j['pos'] or 'none'}` |",
         f"| crib (glifo=valor fijado) | `{j['crib'] or 'none'}` |",
         f"| puntuador | `{j['scorer'] or 'quad'}` |",
         f"| estrategia | `{camp.get('strategy', 'sa')}` |",
         f"| iteraciones / cadenas | {j['iters']} / 1024 |",
         f"| semilla | {j['seed']} (determinista: hash de la configuración) |",
         f"| clave de trabajo | `{j['jkey']}` |",
         f"| KL letras / KL bigramas | {cfg['engine']['kl_weight']} / "
         f"{camp.get('kl2_weight', cfg['engine'].get('kl2_weight', 0))} |", "",
         "## Métricas", "",
         f"- Legibilidad: **{r['legibility']:.3f}** · mejor control: "
         f"{fid_row['control_legibility'] if fid_row['control_legibility'] is not None else float('nan'):.3f}"
         f" · diferencia: {fid_row['delta'] if fid_row['delta'] is not None else float('nan'):+.3f}",
         f"- word_z: {r['word_z']:.2f} · palabras clave distintas ≥4 letras: {r['long_hits']}",
         f"- Palabras clave encontradas: `{r['words_json']}`",
         f"- Cadenas que convergieron al mismo óptimo: {r['hits_best']}/1024", "",
         "## Clave (glifo → texto en claro)", ""]
    L += _key_table(vocab, key, ustr)
    if j["period"] > 1:
        L += ["", f"Desplazamientos periódicos: `{shifts}`"]
    L += ["", "## Transcripción EVA de la página (ZL3b)", "", "```"]
    L += page.lines
    L += ["```", "", "## Texto descifrado (continuo, como lo puntúa el motor)", "", "```"]
    t = r["plaintext"]
    L += [t[i:i + 100] for i in range(0, len(t), 100)]
    L += ["```", ""]
    ring = (j["scorer"] or "quad") == "ring"
    sp = None if ring else _spaced_reading(j, vocab, key, shifts, lm)
    if sp:
        L += ["## Texto descifrado con los espacios del manuscrito", "", "```"]
        L += [sp[i:i + 100] for i in range(0, len(sp), 100)]
        L += ["```", ""]
    L += ["## Controles (mismo trabajo sobre texto sintético con la estructura local del Voynich)", ""]
    for c in con.execute(
            """SELECT j.id, j.control, j.direction, r.legibility, r.plaintext FROM jobs j
               JOIN results r ON r.job_id=j.id WHERE j.campaign=? AND j.page=? AND j.scheme=?
               AND j.transp=? AND j.lang=? AND j.mode=? AND j.period=?
               AND IFNULL(j.scorer,'quad')=IFNULL(?,'quad') AND IFNULL(j.pos,'none')=IFNULL(?,'none')
               AND IFNULL(j.crib,'none')=IFNULL(?,'none') AND j.id!=?""",
            (j["campaign"], j["page"], j["scheme"], j["transp"], j["lang"], j["mode"],
             j["period"], j["scorer"], j["pos"], j["crib"], jid)).fetchall():
        L.append(f"- #{c['id']} {c['control']} {c['direction']}: L={c['legibility']:.3f} · `{c['plaintext'][:120]}`")
    if ring and "verify" not in info:  # anillos: misma clave en otras páginas vs palabras barajadas (E38)
        try:
            from .rings import verify as ring_verify
            info["verify"] = [{"folio": v["folio"], "coverage": 1.0, "legibility": v["legibility"],
                               "word_z": v["word_z"],
                               "sample": f"barajado {v['control_legibility']:.3f} (Δ {v['delta']:+.3f}) · "
                                         + v["sample"]} for v in ring_verify(jid, n_ctl=2)]
        except Exception as e:  # noqa: BLE001
            info["verify"] = [{"error": str(e)}]
    if "verify" not in info:
        try:
            info["verify"] = [{k: v[k] for k in ("folio", "coverage", "legibility", "word_z", "sample")}
                              for v in verify(jid)]
        except Exception as e:  # noqa: BLE001
            info["verify"] = [{"error": str(e)}]
    L += ["", "## Verificación: misma clave, sin re-optimizar, en otras páginas", "",
          "| folio | cobertura | legibilidad | word_z | muestra |", "|---|---|---|---|---|"]
    for v in info["verify"]:
        if "error" in v:
            L.append(f"| error | {v['error']} | | | |")
        else:
            L.append(f"| {v['folio']} | {v['coverage']:.2f} | {v['legibility']:.3f} | "
                     f"{v['word_z']:.1f} | `{v['sample'][:70]}` |")
    L += ["", "Si la legibilidad se mantiene fuera de la página de origen → candidato serio; "
          "si cae → sobreajuste.", "",
          "## Cómo reproducirlo", "",
          f"- Re-aplicar esta clave a otras páginas: `scripts/vms verify {jid} --folio f2r f75r`",
          "- La clave completa está abajo en JSON: con ella y la transcripción se descifra sin la DB.",
          f"- Re-ejecutar la búsqueda (misma semilla → mismo resultado): poner el trabajo {jid} en "
          "`pending` en `state/search.db` y `scripts/vms search`.", "",
          "```json", json.dumps({"job": dict(j), "vocab": vocab, "key_units": key,
                                 "key_readable": {g: (ustr[key[i]] if isinstance(key[i], int) and 0 <= key[i] < len(ustr)
                                                      else key[i]) for i, g in enumerate(vocab)
                                                  if i < len(key)},
                                 "shifts": shifts}, ensure_ascii=False, indent=1), "```", ""]
    return "\n".join(L)


def update(con) -> int:
    """Sincroniza el archivo con la tabla findings. Devuelve nº de hallazgos activos."""
    DIR.mkdir(parents=True, exist_ok=True)
    state = json.loads(STATE.read_text()) if STATE.exists() else {}
    current = {str(r["job_id"]): r for r in con.execute("SELECT * FROM findings").fetchall()}
    now = _now()
    for sid, row in current.items():
        info = state.get(sid, {"first_seen": now})
        info.update(status="activo", last_seen=now, reason=row["reason"])
        info.pop("retired", None)
        j = con.execute("SELECT lang, page FROM jobs WHERE id=?", (row["job_id"],)).fetchone()
        info["file"] = f"{row['job_id']}_{j['lang']}_{j['page']}.md"
        (DIR / info["file"]).write_text(_render(con, row, info))
        state[sid] = info
    for sid, info in state.items():
        if sid not in current and info["status"] == "activo":
            info.update(status="retirado", retired=now)
            f = DIR / info["file"]
            if f.exists():
                txt = f.read_text().replace("**Estado: ACTIVO**",
                                            f"**Estado: RETIRADO** (el {now}: dejó de superar a sus controles)", 1)
                f.write_text(txt)
    STATE.write_text(json.dumps(state, indent=1, ensure_ascii=False))
    idx = ["# Índice de hallazgos", "",
           "Todos los que han aparecido alguna vez. Los retirados se conservan (no se borra nada).",
           "Ver también `results/verificaciones.md` (análisis manual de cada caso).", "",
           "| # | estado | veredicto | fichero | motivo | primera vez | retirado |",
           "|---|---|---|---|---|---|---|"]
    for sid, info in sorted(state.items(), key=lambda kv: (kv[1]["status"] != "activo", int(kv[0]))):
        idx.append(f"| {sid} | {info['status']} | {info.get('verdict', '')} | [{info['file']}]({info['file']}) | "
                   f"{info.get('reason', '')} | {info['first_seen']} | {info.get('retired', '')} |")
    (DIR / "INDEX.md").write_text("\n".join(idx) + "\n")
    return len(current)


def set_verdict(job_id: int, verdict: str, note: str = "") -> None:
    """Veredicto manual (p.ej. 'descartado', 'prometedor'); se conserva para siempre."""
    state = json.loads(STATE.read_text()) if STATE.exists() else {}
    sid = str(job_id)
    if sid not in state:
        raise SystemExit(f"#{job_id} no está en el archivo de hallazgos")
    state[sid].update(verdict=verdict, verdict_note=note, verdict_date=_now())
    STATE.write_text(json.dumps(state, indent=1, ensure_ascii=False))
    f = DIR / state[sid]["file"]
    if f.exists():
        txt = f.read_text()
        import re
        txt = re.sub(r"\*\*Veredicto manual:\*\*.*\n\n", "", txt)
        txt = txt.replace("## Cómo se llegó", f"**Veredicto manual:** {verdict} — {note} "
                          f"({state[sid]['verdict_date']})\n\n## Cómo se llegó", 1)
        f.write_text(txt)
