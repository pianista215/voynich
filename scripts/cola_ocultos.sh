#!/usr/bin/env bash
# Novena cola: E78 (Bacon) y E76 (Steganographia de Tritemio). Reanudable. Para parar: matar este bash y su python por PID.
# Controles positivos pasados el 2026-12-20 (Bacon 20 de 20, Steganographia 10 de 10).
cd "$(dirname "$0")/.."
[ -e state/EMERGENCIA ] && exit 1
PY="nice -n 10 .venv/bin/python -W ignore scripts/ocultos.py"
$PY bacon        >> state/bacon.log 2>&1
$PY stegano      >> state/stegano.log 2>&1
echo "fin cola_ocultos $(date '+%F %T')"
