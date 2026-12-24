#!/usr/bin/env bash
# Recuento tolerante (decisión 17) de TODOS los resultados cuando acabe la repetición KL2 (los 6.598 reencolados aún no tienen resultado).
# ~10 min, 1 hilo. -> results/tolerante.md/.csv ; marca state/tolerante_postkl2.ok. Lo lanza el relevo (config/relevo.txt).
cd "$(dirname "$0")/.."
until .venv/bin/python scripts/kl2_pendientes.py; do [ -e state/EMERGENCIA ] && exit 1; sleep 600; done
nice -n 5 .venv/bin/python -W ignore scripts/analisis/tolerante.py >> state/tolerante.log 2>&1 && touch state/tolerante_postkl2.ok
flock state/git.lock -c 'git add results/tolerante.md results/tolerante.csv && git commit -qm "Recuento tolerante tras la repetición KL2

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_012Brxic2xnTKQNhZfgE3msa" && git push -q' >> state/tolerante.log 2>&1
echo "fin cola_tolerante $(date '+%F %T')"
