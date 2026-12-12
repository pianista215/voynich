#!/usr/bin/env bash
# E70 · Frase probable que CRECE (sexta cola). Arranca cuando acaba la quinta (cola_fusion.sh), que a su vez espera a la cuarta.
# Reanudable (salta lo hecho): results/frase.jsonl y results/frase_fus.jsonl. Para parar: matar este bash y su python por PID.
cd "$(dirname "$0")/.."
while ps -eo args | grep -q "^bash scripts/cola_\(nuevos\|fusion\)\.sh"; do sleep 60; done
[ -e state/EMERGENCIA ] && exit 1
PY="nice -n 5 .venv/bin/python -W ignore"
FUS="k=t,ch=sh,l=r,a=o,e+"
echo "== cola_frase $(date '+%F %T')"
$PY scripts/frase.py --splits esq:verbose,par --k 5 --threads 8                     >> state/frase.log 2>&1
VMS_FUSION=$FUS $PY scripts/frase.py --splits esq:verbose,par --k 5 --threads 8     >> state/frase_fus.log 2>&1
$PY scripts/frase.py --splits esq:glyph_i,tri --k 5 --threads 8                     >> state/frase.log 2>&1
VMS_FUSION=$FUS $PY scripts/frase.py --splits esq:glyph_i,tri --k 5 --threads 8     >> state/frase_fus.log 2>&1
echo "fin cola_frase $(date '+%F %T')"
