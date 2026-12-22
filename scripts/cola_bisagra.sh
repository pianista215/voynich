#!/usr/bin/env bash
# Décima cola: E84 (`daiin` fijada como palabra de enlace). Controles: 7 de 7 textos recuperados; palabra verdadera pierde 0,00, equivocada >= 0,07.
# Reanudable: results/bisagra.jsonl. Para parar: matar este bash y su python por PID.
cd "$(dirname "$0")/.."
[ -e state/EMERGENCIA ] && exit 1
nice -n 5 .venv/bin/python -W ignore scripts/bisagra.py >> state/bisagra.log 2>&1
echo "fin cola_bisagra $(date '+%F %T')"
