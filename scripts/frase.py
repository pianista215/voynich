"""E70 · Frase probable que CRECE (ver voynich/frase.py). Solo CPU, reanudable, se para con state/EMERGENCIA.

Configuración = troceo × sección × dirección × lengua; por cada una, el texto real y 2 controles (markov, wshuf) con el
mismo proceso. Resultado: results/frase{_fus}.jsonl. Indicio = ganancia del real (clave congelada por la frase − clave
libre) claramente por encima de la de los controles, y texto legible alrededor de la frase.
Uso:  nice -n 5 .venv/bin/python -W ignore scripts/frase.py [--splits esq:verbose,par] [--threads 4]
      ... scripts/frase.py --cp            # control positivo (latín cifrado con frases metidas)
"""
import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from voynich import derivadas, langmodel, frase as F, pareja as p  # noqa: E402
from voynich.gpu.safety import CpuGuard  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--splits", default="esq:verbose,esq:glyph_i,par,tri")
ap.add_argument("--sections", default="B,A")
ap.add_argument("--directions", default="fwd,rev")
ap.add_argument("--langs")
ap.add_argument("--threads", type=int, default=4)
ap.add_argument("--k", type=int, default=10, help="colocaciones que se hacen crecer con el solver por texto")
ap.add_argument("--cp", action="store_true")
ap.add_argument("--casos", help="control positivo: índices de los casos (0-6)")
a = ap.parse_args()
ITERS = lambda split: 200_000 if split.startswith("esq:") else 1_000_000  # noqa: E731


def cp():
    """Latín del 20 % final del corpus, 3 frases latinas metidas una vez cada una, homofónico. Dos dificultades."""
    lang = "la"
    w = (ROOT / "data/lang/la/corpus.txt").read_text().split()
    base = langmodel.to_ids("".join(w[int(len(w) * .8):])).astype(int)
    fr = F.frases(lang)
    for n, nsym, seed in [c for i, c in enumerate(((20000, 30, 1), (4000, 30, 2), (20000, 80, 3), (4000, 60, 4),
                                                    (20000, 100, 5), (20000, 80, 6), (8000, 80, 7)))
                          if a.casos is None or str(i) in a.casos.split(",")]:
        rng = np.random.default_rng(seed)
        x = list(base[:n]); verdad_pos = []
        for j in rng.choice(len(fr), 3, replace=False):
            s, c = fr[j]; i = int(rng.integers(0, len(x)))
            x[i:i] = list(c); verdad_pos.append((s, i))
        # posiciones finales (las inserciones posteriores desplazan las anteriores)
        x = np.array(x); seq, verdad = F.cifra(x, nsym, rng)
        pos = {}
        for s, _ in verdad_pos:
            c = langmodel.to_ids(s); L = len(c)
            W = np.lib.stride_tricks.sliding_window_view(x, L)
            pos[s] = np.flatnonzero((W == c).all(1)).tolist()
        t = time.time()
        for kind in ("real", "markov"):
            if kind == "markov" and a.casos and "real" in a.casos:
                continue
            sq = seq if kind == "real" else p.control_seq(seq, None, "markov", 1)
            r = F.evalua(sq, np.zeros(nsym, np.int32), lang, 400_000, threads=a.threads)
            acc = lambda k: round(float((k[sq] == verdad[sq]).mean()), 3) if kind == "real" else None  # noqa: E731
            verdaderas = [e for e in r["top"] if any(abs(e["pos"] - q) < 2 for q in pos.get(e["frase"], []))]
            print(f"CP n={n} nsym={nsym} {kind:6s} col={r['ncol']} libre {r['libre']:.4f} acierto {acc(r['_libre'])} | "
                  f"gan.max {(r['ganmax'] or 0):+.4f} | frases verdaderas en el top: {len(verdaderas)}/{len(pos)} "
                  + " ".join(f"[{e['frase']} t={e['t']} gan={e['gan']:+.4f} acierto={acc(e['_key'])}]" for e in verdaderas)
                  + f" | mejor: {r['top'][0]['frase'] if r['top'] else '-'} gan {(r['ganmax'] or 0):+.4f}"
                  + (f" acierto {acc(r['top'][0]['_key'])} texto {r['top'][0]['texto'][:60]}" if r['top'] else "")
                  + f" ({time.time()-t:.0f}s)",
                  flush=True)


if a.cp:
    cp(); sys.exit()

LANGS = a.langs.split(",") if a.langs else derivadas.BASE
OUT = ROOT / "results" / f"frase{p.sufijo_fusion()}.jsonl"
done = {json.loads(x)["id"] for x in OUT.read_text().splitlines()} if OUT.exists() else set()
guard = CpuGuard(yaml.safe_load((ROOT / "config/search.yaml").read_text()).get("cpu_safety"), aux=True)
for split in a.splits.split(","):
    for sec in a.sections.split(","):
        lines = p.voynich_lines(sec)
        for d in a.directions.split(","):
            seq, cls, vocab, ws = p.build(lines, split, d)
            if len(vocab) < 20:
                continue
            for lang in LANGS:
                cid = f"{split}/{sec}/{d}/{lang}"
                if cid in done:
                    continue
                if (ROOT / "state" / "EMERGENCIA").exists():
                    sys.exit("state/EMERGENCIA: parada")
                t = time.time(); rec = {"id": cid, "n": len(seq), "nsym": len(vocab)}
                for kind in ("real", "markov", "wshuf"):
                    s = seq if kind == "real" else p.control_seq(seq, ws, kind, 1)
                    r = F.limpia(F.evalua(s, cls, lang, ITERS(split), k=a.k, threads=a.threads))
                    if kind != "real":
                        r.pop("top")
                    rec[kind] = r
                ctl = max(rec["markov"]["ganmax"] or -9, rec["wshuf"]["ganmax"] or -9)
                rec["delta"] = round((rec["real"]["ganmax"] or -9) - ctl, 4)
                with OUT.open("a") as fh:
                    fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
                b = rec["real"]["top"][0] if rec["real"]["top"] else {}
                print(f"{cid:26s} n={len(seq)} sym={len(vocab)} col {rec['real']['ncol']} (m {rec['markov']['ncol']} "
                      f"w {rec['wshuf']['ncol']}) gan {rec['real']['ganmax']} (m {rec['markov']['ganmax']} "
                      f"w {rec['wshuf']['ganmax']}) delta {rec['delta']:+.4f} {time.time()-t:.0f}s "
                      f"{b.get('frase', '-')}: {b.get('texto', '')[:60]}", flush=True)
                guard.after_launch(time.time() - t, lambda: False)
