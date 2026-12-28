#!/bin/bash
# E118: ¿dónde se para el escriba? Recargas de pluma frente a las palabras (usuario 2026-12-28: "Prepáralo todo y ponlo a la cola para
# cuando acabe lo actual"). CPU 1 hilo con nice, ~5 min; la lanza el relevo como trabajo 'cpu' al acabar el nomenclátor. Deja state/recargas.ok.
cd "$(dirname "$0")/.."
nice -n 5 .venv/bin/python -W ignore scripts/analisis/recargas.py --perm 2000 >> state/recargas.log 2>&1 || exit 1
flock state/git.lock -c "git add results/imagenes/recargas* && git commit -qm 'E118: recargas de pluma frente a las palabras' && git push -q" || true
touch state/recargas.ok
