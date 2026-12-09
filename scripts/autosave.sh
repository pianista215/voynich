#!/usr/bin/env bash
# Cada hora (mientras haya una búsqueda en marcha): exporta y hace commit + push de results/.
# No recalcula hallazgos (lo hace la propia búsqueda tras cada lote).
cd "$(dirname "$0")/.."
while true; do
  sleep 3600
  pgrep -f "voynich.cli search" > /dev/null || continue
  exec 9> state/git.lock; flock 9
  scripts/vms export > /dev/null 2>&1
  git add -A results > /dev/null 2>&1
  git commit -qm "Autoguardado horario de resultados ($(date '+%F %H:%M'))

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_012Brxic2xnTKQNhZfgE3msa" > /dev/null 2>&1 && git push -q origin main > /dev/null 2>&1
  flock -u 9
done
