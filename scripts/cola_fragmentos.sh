#!/usr/bin/env bash
# E91 · Frases conocidas con y sin abreviaturas contra TODO el texto (duodécima cola). PREPARADA; lanzarla a mano cuando el usuario lo diga.
# Reanudable (salta las configuraciones hechas): results/fragmentos.jsonl -> results/fragmentos.md. Para parar: matar este bash y su python por PID.
# 24 configuraciones (agrupación × sentido × letra alta), ~3 min cada una con 8 hilos.
cd "$(dirname "$0")/.."
[ -e state/EMERGENCIA ] && exit 1
echo "== cola_fragmentos $(date '+%F %T')"
nice -n 5 .venv/bin/python -W ignore scripts/fragmentos.py --threads 8 >> state/fragmentos.log 2>&1
flock state/git.lock sh -c 'git add results/fragmentos.jsonl results/fragmentos.md && git commit -q -m "E91 frases conocidas con abreviaturas: resultados" && git push -q' || true
echo "fin cola_fragmentos $(date '+%F %T')"
