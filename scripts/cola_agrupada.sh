#!/bin/bash
# E117: CIFRA AGRUPADA (aprobado 2026-12-28: "Prepáralo y mételo consecuentemente a la cola"). CPU 6 hilos con nice; reanudable
# (results/agrupada_control.jsonl, results/agrupada*.jsonl). La lanza el relevo como trabajo 'cpu' (uno a la vez, cortos primero).
# 1) controles positivos (la, it, gmh, cs_old × familias f/d × K 14/12/10 × 2 semillas, MISMOS iters que el Voynich);
# 2) solo las (familia, K) que su control recupera Y lee (scripts/agrupada_pasan.py) → Voynich fwd, rev, wordrev; 3) sin letra alta (decisión 16).
# Parar: matar este bash y su python por PID.
cd "$(dirname "$0")/.."
PY=.venv/bin/python
commit() { flock state/git.lock -c "git add results/agrupada*.jsonl && git commit -qm '$1' && git push -q" || true; }
nice -n 5 $PY -W ignore scripts/agrupada.py --controles >> state/agrupada.log 2>&1
commit "E117: cifra agrupada, controles positivos"
read -r FAMS KS < <($PY scripts/agrupada_pasan.py)
echo "$(date '+%F %T') pasan el control: familias=$FAMS K=$KS" >> state/agrupada.log
if [ -z "$FAMS" ]; then echo "ningún caso pasa el control: no se ataca el Voynich" >> state/agrupada.log; touch state/agrupada.ok; exit 0; fi
for d in fwd rev wordrev; do
  nice -n 5 $PY -W ignore scripts/agrupada.py --voynich --fams "$FAMS" --ks "$KS" --directions $d >> state/agrupada.log 2>&1
  commit "E117: cifra agrupada sobre el Voynich ($d)"
done
VMS_SIN_MAYUS=1 nice -n 5 $PY -W ignore scripts/agrupada.py --voynich --fams "$FAMS" --ks "$KS" --directions fwd >> state/agrupada.log 2>&1
commit "E117: cifra agrupada sobre el Voynich, sin letra alta"
touch state/agrupada.ok
