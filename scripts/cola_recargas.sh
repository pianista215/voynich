#!/bin/bash
# E118/E118b: ¿dónde se para el escriba? Recargas de pluma frente a las palabras (usuario 2026-12-28: "Prepáralo todo y ponlo a la cola para
# cuando acabe lo actual"; "dale caña a todo": 56 páginas). CPU 1 hilo con nice, ~20 min; la lanza el relevo como trabajo 'cpu' al acabar el
# nomenclátor. Versión final con 2000 permutaciones: 9 páginas (E118) y 56 páginas (E118b, scripts/analisis/ampliado.py). Deja state/recargas.ok.
cd "$(dirname "$0")/.."
nice -n 5 .venv/bin/python -W ignore scripts/analisis/recargas.py --perm 2000 >> state/recargas.log 2>&1 || exit 1
nice -n 5 .venv/bin/python -W ignore scripts/analisis/recargas.py --ampliado --perm 2000 >> state/recargas.log 2>&1 || exit 1
flock state/git.lock -c "git add results/imagenes/recargas* && git commit -qm 'E118/E118b: recargas de pluma frente a las palabras (2000 permutaciones)' && git push -q" || true
touch state/recargas.ok
