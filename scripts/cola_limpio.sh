#!/usr/bin/env bash
# E73 · Ataques de clave única sobre el texto LIMPIO (sin las manías del escriba, voynich/limpia.py; VMS_LIMPIO=1).
# Octava cola: arranca cuando acaba la tercera (cola_texto.sh) y va DELANTE de la séptima (cola_bolsa.sh, que la espera).
# Reanudable: results/pareja_lim.jsonl y results/bolsa_lim.jsonl. Para parar: matar este bash y su python por PID.
cd "$(dirname "$0")/.."
while ps -eo args | grep -q "^bash scripts/cola_texto\.sh"; do sleep 60; done
[ -e state/EMERGENCIA ] && exit 1
export VMS_LIMPIO=1
PY="nice -n 5 .venv/bin/python -W ignore"
echo "== cola_limpio $(date '+%F %T')"
$PY scripts/pareja.py --splits esq:verbose,esq:glyph_i,esq:glyph,esq:apr_todo --sections B,A >> state/pareja_lim.log 2>&1
$PY scripts/pareja.py --splits par --sections B,A                                            >> state/pareja_lim.log 2>&1
$PY scripts/bolsa.py --splits esq:verbose,esq:glyph_i --threads 8                            >> state/bolsa_lim.log 2>&1
echo "fin cola_limpio $(date '+%F %T')"
