#!/usr/bin/env bash
# Decisión 17: control positivo con errores de transcripción (scripts/analisis/ruido_control.py), CPU 8 hilos.
# Espera SOLA a que acabe la campaña de frases (cola_fragmentos.sh) — regla "sé proactivo" (2026-12-23).
# Reanudable (results/ruido_control.jsonl). Para parar: matar este bash y su python por PID.
cd "$(dirname "$0")/.."
while ps -eo args | grep -q "^bash scripts/cola_fragmentos\.sh"; do sleep 60; done
[ -e state/EMERGENCIA ] && exit 1
echo "== cola_ruido $(date '+%F %T')"
VOYNICH_BACKEND=cpu OMP_NUM_THREADS=8 nice -n 5 .venv/bin/python -W ignore scripts/analisis/ruido_control.py >> state/ruido_control.log 2>&1
exec 9> state/git.lock; flock 9
git add results/ruido_control.md results/ruido_control.jsonl > /dev/null 2>&1
git commit -qm "Control con errores de transcripción (decisión 17): resultados

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_012Brxic2xnTKQNhZfgE3msa" > /dev/null 2>&1 && git push -q origin main > /dev/null 2>&1
flock -u 9
echo "fin cola_ruido $(date '+%F %T')"
