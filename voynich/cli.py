"""CLI del proyecto: scripts/vms <comando>."""
from __future__ import annotations

import argparse
import json
import math
from collections import Counter
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent


def cmd_fetch(a):
    from . import fetch
    fetch.fetch_transcription(ROOT / "data" / "raw" / "voynich")
    langs = yaml.safe_load((ROOT / "config" / "languages.yaml").read_text())
    for lid, cfg in langs.items():
        if a.lang and lid not in a.lang:
            continue
        for src in cfg["sources"]:
            try:
                p = fetch.fetch_source(src, ROOT / "data" / "raw" / "corpus" / lid)
                print(f"[{lid}] {src.get('name')}: {p.stat().st_size/1e3:.0f} kB  sha256={fetch.sha256(p)[:12]}")
            except Exception as e:  # noqa: BLE001
                print(f"[{lid}] {src.get('name')}: ERROR {e}")


def cmd_build_lang(a):
    from . import langmodel
    langs = yaml.safe_load((ROOT / "config" / "languages.yaml").read_text())
    for lid, cfg in langs.items():
        if a.lang and lid not in a.lang:
            continue
        d = ROOT / "data" / "raw" / "corpus" / lid
        texts = [p.read_text(errors="replace") for p in sorted(d.glob("*.txt"))] if d.exists() else []
        if not texts:
            print(f"[{lid}] sin corpus, ejecuta `vms fetch --lang {lid}`")
            continue
        st = langmodel.build(ROOT / "data" / "lang" / lid, texts, curated_units=cfg.get("units"))
        top = [l.split("\t")[0] for l in (ROOT / "data" / "lang" / lid / "top_words.txt").read_text().splitlines()]
        rank = {w: i for i, w in enumerate(top)}
        ws = cfg["words"]
        missing = [w for w in ws if w not in rank]
        print(f"[{lid}] {st['n_words']:>7} palabras, {st['n_letters']:>8} letras | "
              f"techo={st['ceiling']:.3f} suelo={st['floor']:.3f} | "
              f"palabras clave fuera del top-300: {missing}")
        print(f"        unidades multiletra ({len(st['units'])}): {' '.join(st['units'])}")
        (ROOT / "data" / "lang" / lid / "stats.json").write_text(json.dumps(st, indent=1))


def cmd_stats(a):
    from .ivtff import parse
    P = parse(ROOT / "data" / "raw" / "voynich" / "ZL3b-n.txt")
    pc = yaml.safe_load((ROOT / "config" / "pages.yaml").read_text())
    folios = a.folio or [p["folio"] for p in pc["explore"]]

    def ent(s):
        c = Counter(s); n = len(s)
        h1 = -sum(v / n * math.log2(v / n) for v in c.values())
        b = Counter(zip(s, s[1:]))
        h12 = -sum(v / (n - 1) * math.log2(v / (n - 1)) for v in b.values())
        return h1, h12 - h1

    for f in folios:
        p = P[f]
        t = p.text_continuous.replace("?", "")
        h1, h2 = ent(t)
        print(f"{f}: Currier {p.currier}, ilustr. {p.illustration}, mano {p.vars.get('H')}, "
              f"{len(p.lines)} líneas, {len(t)} glifos EVA, {len(p.text_spaced.split())} palabras, "
              f"h1={h1:.2f} h2={h2:.2f}")
        if a.show:
            print("   ", t[:300], "...")


def cmd_plan(a):
    from .search import plan_campaign
    n = plan_campaign(a.campaign)
    print(f"Campaña '{a.campaign}': {n} trabajos nuevos encolados.")


def cmd_search(a):
    import os
    if a.cpu:  # mismo kernel compilado para CPU (voynich/cpu/backend.py); antes de importar engine
        os.environ["VOYNICH_BACKEND"] = "cpu"
        if a.threads:
            os.environ["OMP_NUM_THREADS"] = str(a.threads)
    from .search import run
    run(a.campaign, a.max_batches)


def cmd_status(a):
    from .search import db
    con = db()
    rows = con.execute("SELECT campaign, status, COUNT(*) n FROM jobs GROUP BY campaign, status "
                       "ORDER BY campaign, status").fetchall()
    if not rows:
        print("Sin trabajos. Usa `vms plan <campaña>`.")
    for r in rows:
        print(f"{r['campaign']:>10} {r['status']:>8} {r['n']:>6}")
    nf = con.execute("SELECT COUNT(*) FROM findings").fetchone()[0]
    print(f"Hallazgos: {nf}")


def cmd_report(a):
    from .search import db
    con = db()
    where = "j.control='real'" + (" AND j.campaign=?" if a.campaign else "")
    args = (a.campaign,) if a.campaign else ()
    q = f"""SELECT j.*, r.legibility, r.word_z, r.long_hits, r.hits_best, r.plaintext, r.words_json,
                   f.reason, f.delta
            FROM jobs j JOIN results r ON r.job_id=j.id LEFT JOIN findings f ON f.job_id=j.id
            WHERE {where} ORDER BY {'f.delta' if a.by == 'delta' else 'r.legibility'} DESC
            LIMIT ?"""
    for r in con.execute(q, args + (a.top,)).fetchall():
        d = f"{r['delta']:+.3f}" if r["delta"] is not None else "  n/a "
        print(f"#{r['id']:<6} {r['page']:>5} {r['scheme']:>8} {r['direction']:>7} {r['transp']:>6} "
              f"{r['lang']:>8} {r['mode']:>8} p{r['period']}  L={r['legibility']:.3f} Δctl={d} "
              f"wz={r['word_z']:.1f} conv={r['hits_best']}")
        if a.text:
            print("    ", r["plaintext"][:240])
            print("     palabras:", r["words_json"])
            if r["reason"]:
                print("     HALLAZGO:", r["reason"])
    # resumen por lengua (media de legibilidad real vs control)
    print("\nResumen por lengua (media L real / media L control):")
    q2 = """SELECT j.lang, j.control, AVG(r.legibility) m, COUNT(*) n FROM jobs j
            JOIN results r ON r.job_id=j.id GROUP BY j.lang, j.control ORDER BY j.lang"""
    agg: dict = {}
    for r in con.execute(q2).fetchall():
        agg.setdefault(r["lang"], {})[r["control"]] = (r["m"], r["n"])
    for l, v in agg.items():
        real = v.get("real", (float("nan"), 0))
        ctl = next((v[k] for k in v if k != "real"), (float("nan"), 0))
        print(f"  {l:>8}: real {real[0]:.3f} (n={real[1]})  control {ctl[0]:.3f} (n={ctl[1]})")


def cmd_findings(a):
    from .search import db
    con = db()
    for r in con.execute("""SELECT f.*, j.page, j.scheme, j.direction, j.transp, j.lang, j.mode, j.period,
                            r.plaintext FROM findings f JOIN jobs j ON j.id=f.job_id
                            JOIN results r ON r.job_id=j.id ORDER BY f.delta DESC""").fetchall():
        print(f"#{r['job_id']} {r['page']} {r['scheme']} {r['direction']} {r['transp']} {r['lang']} "
              f"{r['mode']} p{r['period']}: {r['reason']}")
        print("    ", r["plaintext"][:200])


def cmd_refind(a):
    from .search import db, evaluate_findings, load_cfg
    con = db()
    with con:
        con.execute("DELETE FROM findings")
    evaluate_findings(con, load_cfg("search"))
    print(f"Hallazgos recalculados: {con.execute('SELECT COUNT(*) FROM findings').fetchone()[0]}")


def cmd_verdict(a):
    from . import archive
    from .search import db
    archive.set_verdict(a.job_id, a.verdict, " ".join(a.note or []))
    archive.update(db())
    print(f"#{a.job_id}: {a.verdict}")


def cmd_verify(a):
    from .search import verify
    for v in verify(a.job_id, a.folio):
        print(f"{v['folio']:>6} cobertura={v['coverage']:.2f} L={v['legibility']:.3f} "
              f"wz={v['word_z']:.1f} palabras={v['words']}")
        print("        ", v["sample"])


def cmd_eyeball(a):
    from .eyeball import run
    pc = yaml.safe_load((ROOT / "config" / "pages.yaml").read_text())
    run(a.folio or [p["folio"] for p in pc["explore"]], a.lang, a.top)


def cmd_spaces(a):
    from .spacetest import run, run_extra
    if a.faltan:
        md = run_extra(a.scheme)
        out = ROOT / "results" / "espacios_faltan.md"
        out.write_text(md)
        print(md)
        return
    md = run(a.scheme, a.section)
    out = ROOT / "results" / f"espacios_{a.scheme}{'_' + a.section if a.section else ''}.md"
    out.write_text(md)
    print(md)
    print(f"Guardado en {out}")


def cmd_selfcite(a):
    from .selfcite import run
    md = run()
    (ROOT / "results" / "autocopia.md").write_text(md)
    print(md)


def cmd_export(a):
    from .export import export_campaigns, manifest
    for p in export_campaigns():
        print(f"{p}  ({p.stat().st_size/1e6:.1f} MB)")
    print(manifest())


def cmd_pum(a):
    from . import pum
    if a.accion == "learn":
        import json
        r = pum.learn_grouping(section=a.section)
        print(json.dumps({k: r[k] for k in ("merges", "drops", "target")}, ensure_ascii=False))
    else:
        camp = getattr(a, "campaign", None) or "pum"
        n = pum.scan_and_plan(campaign=camp)
        print(f"Campaña '{camp}': {n} trabajos nuevos encolados. Informes en results/pum/")


def cmd_selftest(a):
    from .selftest import positive_control
    positive_control(a.lang, a.mode, a.nsym, a.period, a.length, a.iters,
                     strategy=a.strategy, scorer=a.scorer, pos=a.pos)


def main():
    p = argparse.ArgumentParser(prog="vms", description="Criptoanálisis del Manuscrito Voynich")
    s = p.add_subparsers(dest="cmd", required=True)
    x = s.add_parser("fetch", help="descarga transcripción y corpus"); x.add_argument("--lang", nargs="*"); x.set_defaults(f=cmd_fetch)
    x = s.add_parser("build-lang", help="construye modelos de n-gramas"); x.add_argument("--lang", nargs="*"); x.set_defaults(f=cmd_build_lang)
    x = s.add_parser("stats", help="estadísticas de páginas"); x.add_argument("--folio", nargs="*"); x.add_argument("--show", action="store_true"); x.set_defaults(f=cmd_stats)
    x = s.add_parser("plan", help="encola una campaña"); x.add_argument("campaign"); x.set_defaults(f=cmd_plan)
    x = s.add_parser("search", help="ejecuta (o retoma) la búsqueda en GPU (o en CPU con --cpu)"); x.add_argument("--campaign"); x.add_argument("--max-batches", type=int); x.add_argument("--cpu", action="store_true", help="trabajador CPU (puede convivir con el de GPU)"); x.add_argument("--threads", type=int, help="hilos OpenMP del trabajador CPU"); x.set_defaults(f=cmd_search)
    x = s.add_parser("status", help="progreso"); x.set_defaults(f=cmd_status)
    x = s.add_parser("report", help="mejores resultados"); x.add_argument("--campaign"); x.add_argument("--top", type=int, default=20); x.add_argument("--text", action="store_true"); x.add_argument("--by", choices=["legibility", "delta"], default="delta"); x.set_defaults(f=cmd_report)
    x = s.add_parser("findings", help="hallazgos guardados"); x.set_defaults(f=cmd_findings)
    x = s.add_parser("refind", help="recalcula los hallazgos con los criterios actuales"); x.set_defaults(f=cmd_refind)
    x = s.add_parser("verdict", help="anota un veredicto manual en el archivo de hallazgos")
    x.add_argument("job_id", type=int); x.add_argument("verdict"); x.add_argument("note", nargs="*"); x.set_defaults(f=cmd_verdict)
    x = s.add_parser("verify", help="aplica la clave de un trabajo a otras páginas"); x.add_argument("job_id", type=int); x.add_argument("--folio", nargs="*"); x.set_defaults(f=cmd_verify)
    x = s.add_parser("eyeball", help="César/Atbash/afín/Vigenère sobre EVA: galería para revisar a ojo")
    x.add_argument("--folio", nargs="*"); x.add_argument("--lang", nargs="*"); x.add_argument("--top", type=int, default=12); x.set_defaults(f=cmd_eyeball)
    x = s.add_parser("spaces", help="¿qué glifo funciona como espacio? (ignora los espacios originales)")
    x.add_argument("--scheme", default="glyph"); x.add_argument("--section", choices=["A", "B"])
    x.add_argument("--faltan", action="store_true", help="espacios originales + un glifo como separador extra / conjunción pegada")
    x.set_defaults(f=cmd_spaces)
    x = s.add_parser("selfcite", help="¿autocopia (Timm & Schinner) o lengua? variantes en líneas vecinas")
    x.set_defaults(f=cmd_selfcite)
    x = s.add_parser("export", help="CSV por campaña en results/campanas/ + manifiesto de datos")
    x.set_defaults(f=cmd_export)
    x = s.add_parser("pum", help="cifrados 'todo o nada': scan (enumera y encola) | learn (agrupación verbosa)")
    x.add_argument("accion", choices=["scan", "learn"]); x.add_argument("--section", choices=["A", "B"])
    x.add_argument("--campaign", default="pum")
    x.set_defaults(f=cmd_pum)
    x = s.add_parser("selftest", help="control positivo: cifra texto conocido y comprueba que se recupera")
    x.add_argument("--lang", default="la"); x.add_argument("--mode", default="homo"); x.add_argument("--nsym", type=int, default=30)
    x.add_argument("--period", type=int, default=1); x.add_argument("--length", type=int, default=2000); x.add_argument("--iters", type=int, default=20000)
    x.add_argument("--pos", default="none", help="cifrado posicional: text:K | wordidx:K | word:free | word:K | slots")
    x.add_argument("--strategy", choices=["sa", "beam+sa"], default="sa"); x.add_argument("--scorer", choices=["quad", "anagram"], default="quad")
    x.set_defaults(f=cmd_selftest)
    a = p.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
