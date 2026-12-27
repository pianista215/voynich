#!/bin/bash
# E112: SÍLABA POR PARTES sobre el Voynich (aprobado 2026-12-27: "Espera que pase nomenclator y lanzamos luego esto").
# CPU 6 hilos con nice; reanudable (results/silaba*.jsonl). Lo lanza el relevo cuando existe state/nomen.ok.
# Bloques: (1) con letra alta, A → B → todo × 16 lenguas; (2) sin letra alta (decisión 16); (3) ignorando la cabeza qo-/o-/y-.
# Parar: matar este bash y su python por PID.
cd "$(dirname "$0")/.."
PY=.venv/bin/python
nice -n 5 $PY -W ignore scripts/silaba.py --voynich --sections A,B,todo --cabeza si >> state/silaba.log 2>&1
flock state/git.lock -c "git add results/silaba*.jsonl && git commit -qm 'E112: sílaba por partes, bloque 1 (con letra alta)' && git push -q" || true
VMS_SIN_MAYUS=1 nice -n 5 $PY -W ignore scripts/silaba.py --voynich --sections A,B,todo --cabeza si >> state/silaba.log 2>&1
flock state/git.lock -c "git add results/silaba*.jsonl && git commit -qm 'E112: sílaba por partes, bloque 2 (sin letra alta)' && git push -q" || true
nice -n 5 $PY -W ignore scripts/silaba.py --voynich --sections A,B,todo --cabeza no >> state/silaba.log 2>&1
flock state/git.lock -c "git add results/silaba*.jsonl && git commit -qm 'E112: sílaba por partes, bloque 3 (sin cabeza)' && git push -q" || true
touch state/silaba.ok
