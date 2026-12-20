"""E75: ¿habría encontrado el solver libre de E56 una clave con reparto de época? Mismas claves falsas para los dos solvers.
Reinicios (de 8) que recuperan >= 95 % de las letras, si la mejor es la buena, acuerdo y legibilidad."""
import sys, time
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT))
from voynich import epoca as e, langmodel, pareja as p  # noqa: E402
H = int(sys.argv[1]) if len(sys.argv) > 1 else 6
o = ["# E75 · Claves de época: solver libre (E56) frente a solver con reparto impuesto", "",
     "| lengua | signos | errores | solver | reinicios buenos | la mejor acierta | acuerdo | legibilidad | s |", "|---|---|---|---|---|---|---|---|---|"]
for err in (0.0, 0.15):
    for lang in ("la", "it", "fr"):
        for nsym in (24, 34):
            lm = p.lang_model(lang)
            ws = (ROOT / "data/lang" / lang / "corpus.txt").read_text().split()
            ids = langmodel.to_ids("".join(ws[int(len(ws) * 0.9):])).astype(np.int64)[:35000]
            seq, truth = e.cifra(ids, nsym, "mantua", np.random.default_rng(nsym + len(lang)), err); s = seq[seq >= 0]
            for nom in ("libre E56", "época"):
                t = time.time()
                res = p.solve(seq, np.zeros(nsym, np.int32), lm, iters=200_000, threads=H) if nom == "libre E56" else \
                    e.solve(seq, nsym, lm, "mantua", threads=H)
                ac = [float((k[s] == truth[s]).mean()) for _, k in res]
                o.append(f"| {lang} | {nsym} | {err:.0%} | {nom} | {sum(x >= .95 for x in ac)}/8 | {ac[0]:.2f} | "
                         f"{p.agreement(seq, res):.2f} | {p.leg(seq, res[0][1], lm):.2f} | {time.time()-t:.0f} |")
                print(o[-1], flush=True)
                (ROOT / "results/epoca_controles.md").write_text("\n".join(o) + "\n")
