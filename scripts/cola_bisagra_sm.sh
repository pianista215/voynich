#!/usr/bin/env bash
# E84 SIN la letra alta inicial de párrafo (decisión 16): `daiin` fijada como palabra de enlace. ~3 h, 6 hilos. Reanudable: results/bisagra_sm.jsonl.
# Lo lanza el relevo. Para parar: matar este bash y su python por PID.
cd "$(dirname "$0")/.."
[ -e state/EMERGENCIA ] && exit 1
VMS_SIN_MAYUS=1 nice -n 5 .venv/bin/python -W ignore scripts/bisagra.py >> state/bisagra_sm.log 2>&1
flock state/git.lock -c 'git add results/bisagra_sm.jsonl && git commit -qm "E84 sin letra alta inicial (bisagra_sm)

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_012Brxic2xnTKQNhZfgE3msa" && git push -q' >> state/bisagra_sm.log 2>&1
echo "fin cola_bisagra_sm $(date '+%F %T')"
