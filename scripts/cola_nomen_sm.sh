#!/bin/bash
# E105 SIN letra alta (decisión 16: todo experimento con y sin ella). Mismo nomenclátor que cola_nomen.sh con VMS_SIN_MAYUS=1
# (resultados en results/nomen_sm.jsonl, reanudable), ~23 h, CPU 6 hilos con nice. Lo lanza el relevo. Parar: matar este bash y su python por PID.
cd "$(dirname "$0")/.."
PY=.venv/bin/python
VMS_SIN_MAYUS=1 nice -n 5 $PY -W ignore scripts/nomen.py --T 60,30,120 --esquemas glyph_i,verbose,glyph >> state/nomen_sm.log 2>&1
flock state/git.lock -c "git add results/nomen*.jsonl && git commit -qm 'E105: nomenclátor sin letra alta' && git push -q" || true
touch state/nomen_sm.ok
