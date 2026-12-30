#!/bin/bash
# E67 bis (pendiente desde 2026-12-20): repite las 40 configuraciones de E67 que se ATASCARON repitiendo una letra ("iiii", "cccc": los números
# romanos del corpus premiaban las rachas) con el modelo SIN premio a rachas (unica.modelo_sin_rachas) -> results/parte_bis.jsonl. CPU 8 hilos, nice,
# reanudable. Lo lanza el relevo. Parar: matar este bash y su python por PID.
cd "$(dirname "$0")/.."
PY=.venv/bin/python
nice -n 5 $PY -W ignore scripts/parte.py --repite >> state/parte_bis.log 2>&1
flock state/git.lock -c "git add results/parte_bis.jsonl && git commit -qm 'E67 bis: configuraciones atascadas repetidas sin premio a rachas' && git push -q" || true
touch state/parte_bis.ok
