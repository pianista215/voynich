#!/usr/bin/env bash
# E95b · control negativo de E95: texto sintético que imita la sección B (Markov de orden 1/2/3 sobre glifos, sin significado), 24 tareas,
# ~15-30 min con 4 procesos y guardián térmico. Reanudable: results/familias_neg.jsonl. Lo lanza el relevo tras E95. Parar: matar este bash y su python por PID.
cd "$(dirname "$0")/.."
[ -e state/EMERGENCIA ] && exit 1
nice -n 5 .venv/bin/python -W ignore scripts/familias.py --neg --procs 4 >> state/familias.log 2>&1
.venv/bin/python -W ignore scripts/familias.py --informe > /dev/null 2>&1
flock state/git.lock -c 'git add results/familias_neg.jsonl results/familias.md && git commit -qm "E95b: control negativo de E95 (texto sintético tipo sección B)

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_012Brxic2xnTKQNhZfgE3msa" && git push -q' >> state/familias.log 2>&1
echo "fin cola_familias_neg $(date '+%F %T')"
