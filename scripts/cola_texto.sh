#!/usr/bin/env bash
# Ataques de CLAVE ÚNICA sobre todo el manuscrito (E54-E56), en serie, con nice, además de las colas GPU/CPU.
# Todo es reanudable (cada config hecha se salta): para parar, matar este bash y su python por PID. Un solo proceso a la vez.
cd "$(dirname "$0")/.."
PY="nice -n 5 .venv/bin/python -W ignore"
ESQ=esq:verbose,esq:apr_todo,esq:glyph_i,esq:glyph
$PY scripts/termin.py --directions fwd          >> state/termin.log 2>&1   # E55 terminaciones abreviadas
$PY scripts/pareja.py --splits $ESQ --sections A,B >> state/pareja.log 2>&1 # E56 grupo de glifos = letra
$PY scripts/pareja.py --splits par,tri,apr,palabra >> state/pareja.log 2>&1 # E54 palabra = 1-3 letras
$PY scripts/termin.py --directions rev,wordrev  >> state/termin.log 2>&1
echo "fin cola_texto $(date '+%F %T')"
