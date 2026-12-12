#!/usr/bin/env bash
# E69d · Ataques de clave única con ALFABETO REDUCIDO (glifos que se comportan como variantes: E69). Arranca cuando acaba la
# cuarta cola (no sobrecargar la CPU). Reanudable (salta lo hecho): results/pareja_fus.jsonl, results/numeros_fus.jsonl.
cd "$(dirname "$0")/.."
while ps -eo args | grep -q "^bash scripts/cola_nuevos\.sh"; do sleep 60; done
[ -e state/EMERGENCIA ] && exit 1
export VMS_FUSION="${VMS_FUSION:-k=t,ch=sh,l=r,a=o,e+}"
PY="nice -n 5 .venv/bin/python -W ignore"
echo "== fusión $VMS_FUSION $(date '+%F %T')"
$PY scripts/numeros.py                                                  >> state/numeros_fus.log 2>&1  # E61: palabra = número
$PY scripts/pareja.py --splits par,palabra --sections B,A --directions fwd,rev >> state/pareja_fus.log 2>&1  # E54: palabra = 1-2 letras
$PY scripts/pareja.py --splits tri,apr --sections B,A --directions fwd,rev     >> state/pareja_fus.log 2>&1
echo "fin cola_fusion $(date '+%F %T')"
