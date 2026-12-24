#!/usr/bin/env bash
# E95 · palabras medianas (6-8 glifos) como cribs + escalado tolerante (scripts/familias.py). 156 tareas, ~30 min con 4 procesos, con guardián
# térmico. Reanudable: results/familias.jsonl. Lo lanza el relevo. Parar: matar este bash y su python (y sus hijos) por PID.
cd "$(dirname "$0")/.."
[ -e state/EMERGENCIA ] && exit 1
nice -n 5 .venv/bin/python -W ignore scripts/familias.py --procs 4 >> state/familias.log 2>&1
.venv/bin/python -W ignore scripts/familias.py --informe > /dev/null 2>&1
flock state/git.lock -c 'git add results/familias.jsonl results/familias.md && git commit -qm "E95: palabras medianas como cribs (resultado)

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_012Brxic2xnTKQNhZfgE3msa" && git push -q' >> state/familias.log 2>&1
echo "fin cola_familias $(date '+%F %T')"
