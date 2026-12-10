#!/usr/bin/env bash
# Cuarta cola (E60-E61): palabra = número (letra) y glifos nulos. Reanudable; parar matando este bash y su python por PID.
cd "$(dirname "$0")/.."
# si ya hay un numeros.py en marcha (lanzado a mano), espera a que acabe
while ps -eo args | grep -q "^\.venv/bin/python -W ignore scripts/numeros\.py"; do sleep 20; done
PY="nice -n 5 .venv/bin/python -W ignore"
$PY scripts/numeros.py                          >> state/numeros.log 2>&1
$PY scripts/nulos.py --directions fwd           >> state/nulos.log 2>&1
$PY scripts/nulos.py --directions rev,wordrev   >> state/nulos.log 2>&1
echo "fin cola_nuevos $(date '+%F %T')"
