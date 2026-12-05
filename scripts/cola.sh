#!/usr/bin/env bash
# Ejecuta campañas en orden; tras cada una: recalcula hallazgos, exporta y hace commit + push.
# Uso: scripts/cola.sh campaña1 campaña2 ...          (trabajador GPU)
#      WORKER=cpu THREADS=22 scripts/cola.sh campañas... (trabajador CPU, puede ir a la vez)
# GPU y CPU pueden recorrer la MISMA lista: la reserva de trabajos es atómica (search.py) y cada
# uno tiene su checkpoint. Nunca dos trabajadores del mismo tipo a la vez.
# Para parar: SIGINT al proceso python de `vms search` (guarda checkpoint) y después matar
# este script por PID (ver CLAUDE.md, "Operativa de la cola").
cd "$(dirname "$0")/.."
WORKER=${WORKER:-gpu}
ARGS=(); SUF=""
if [ "$WORKER" = cpu ]; then ARGS=(--cpu --threads "${THREADS:-22}"); SUF="_cpu"; fi
guardar() {
  exec 9> state/git.lock; flock 9   # los dos trabajadores no pueden hacer commit a la vez
  scripts/vms refind > /dev/null
  scripts/vms export > /dev/null
  git add -A results docs CLAUDE.md config > /dev/null 2>&1
  git commit -qm "$1

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_012Brxic2xnTKQNhZfgE3msa" > /dev/null 2>&1 && git push -q origin main > /dev/null 2>&1
  flock -u 9
}
for c in "$@"; do
  echo "== $c $(date '+%F %T')"
  scripts/vms search --campaign "$c" "${ARGS[@]}" > "state/search_$c$SUF.log" 2>&1
  guardar "Resultados de la campaña $c [$WORKER] ($(scripts/vms status | tr -s ' ' | grep " $c done" | awk '{print $3}') hechos)"
done
{ echo "# Resumen al terminar la cola ($(date '+%Y-%m-%d %H:%M'))"; echo; echo '```'; scripts/vms status; echo '```'; echo
  echo "Hallazgos: results/hallazgos/INDEX.md · Por campaña: results/campanas/*.csv"; } > results/resumen_cola$SUF.md
guardar "Resultados al terminar la cola de campañas [$WORKER]"
echo "fin $(date '+%F %T')"
