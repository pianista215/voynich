#!/usr/bin/env bash
# E96 · ¿las terminaciones del Voynich son gramática? (scripts/analisis/morfologia.py): 1 proceso, ~15-25 min, guardián térmico (aux).
# Parar: matar este bash y su python por PID (se repite entero, no tiene estado).
cd "$(dirname "$0")/.."
[ -e state/EMERGENCIA ] && exit 1
nice -n 5 .venv/bin/python -W ignore scripts/analisis/morfologia.py >> state/morfologia.log 2>&1 || exit 1
flock state/git.lock -c 'git add results/morfologia.md results/morfologia.json && git commit -qm "E96: ¿las terminaciones del Voynich son gramática? (resultado)

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_012Brxic2xnTKQNhZfgE3msa" && git push -q' >> state/morfologia.log 2>&1
echo "fin cola_morfologia $(date '+%F %T')"
