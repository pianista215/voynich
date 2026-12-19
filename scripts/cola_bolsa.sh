#!/usr/bin/env bash
# E72 · "Bolsa de palabras" (séptima cola): clave única para todo el manuscrito puntuada SIN mirar el orden de las
# palabras (por si el texto es un puzzle de trozos). Arranca cuando acaba la tercera cola (cola_texto.sh), para no añadir
# carga a la CPU. Reanudable (salta lo hecho): results/bolsa.jsonl. Para parar: matar este bash y su python por PID.
cd "$(dirname "$0")/.."
while ps -eo args | grep -q "^bash scripts/cola_\(texto\|limpio\)\.sh"; do sleep 60; done
[ -e state/EMERGENCIA ] && exit 1
PY="nice -n 5 .venv/bin/python -W ignore"
echo "== cola_bolsa $(date '+%F %T')"
$PY scripts/bolsa.py --splits esq:verbose,esq:apr_todo,esq:glyph_i --threads 8 >> state/bolsa.log 2>&1
$PY scripts/bolsa.py --splits par,esq:glyph,tri --threads 8                    >> state/bolsa.log 2>&1
echo "fin cola_bolsa $(date '+%F %T')"
