#!/bin/bash
# E105: nomenclátor (palabras-código + deletreo homofónico), clave única, CPU 6 hilos con nice. Reanudable (results/nomen.jsonl).
# Primero T=60 con glyph_i (B, A × 16 lenguas, ~11 h); después el resto. Lo lanza el relevo. Parar: matar este bash y su python por PID.
cd "$(dirname "$0")/.."
PY=.venv/bin/python
nice -n 5 $PY -W ignore scripts/nomen.py --T 60 --esquemas glyph_i >> state/nomen.log 2>&1
flock state/git.lock -c "git add results/nomen*.jsonl && git commit -qm 'E105: nomenclátor T60 glyph_i' && git push -q" || true
nice -n 5 $PY -W ignore scripts/nomen.py --T 60,30,120 --esquemas glyph_i,verbose,glyph >> state/nomen.log 2>&1
flock state/git.lock -c "git add results/nomen*.jsonl && git commit -qm 'E105: nomenclátor completo' && git push -q" || true
touch state/nomen.ok
