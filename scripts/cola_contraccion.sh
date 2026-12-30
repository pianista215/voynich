#!/bin/bash
# E124: CONTRACCIÓN (idea 2026-12-30; la abreviatura medieval más común: dns = dominus, scs = sanctus): palabra del Voynich = principio (1.ª letra
# de una palabra del claro) + final (su última letra); lo de en medio, signo de abreviatura. Mismo ataque de clave única que E54 (scripts/pareja.py,
# troceo principio+final) con los modelos de lengua <l>_fl (primera + última letra de cada palabra real, voynich/derivadas.construye_fl).
# Control positivo (latín, 2 semillas, largo real): 95-96 % de letras, acuerdo 0,98 (su Markov 0,47). CPU 8 hilos, nice, reanudable (results/pareja.jsonl,
# _sm sin letra alta). Uso: cola_contraccion.sh 1 (5 lenguas, ~2,5 h; state/contraccion1.ok) | 2 (19 lenguas, troceo fijo y aprendido, ~12 h; state/contraccion.ok). Lo lanza el relevo. Parar: matar este bash y su python por PID.
cd "$(dirname "$0")/.."
PY=.venv/bin/python
commit() { flock state/git.lock -c "git add results/pareja*.jsonl && git commit -qm '$1' && git push -q" || true; }
L5=la_fl,it_fl,cs_old_fl,gmh_fl,fr_fl
LT=$($PY -c "import yaml; print(','.join(l + '_fl' for l in yaml.safe_load(open('config/languages.yaml'))))")
$PY -c "import yaml; from voynich import derivadas as d; d.construye_fl(list(yaml.safe_load(open('config/languages.yaml'))))" >> state/contraccion.log 2>&1
if [ "$1" = 1 ]; then   # tanda corta (~2,5 h): las 5 lenguas principales, con y sin letra alta
nice -n 5 $PY -W ignore scripts/pareja.py --splits par --langs $L5 >> state/contraccion.log 2>&1;            commit "E124: contracción, 5 lenguas, principio+final"
VMS_SIN_MAYUS=1 nice -n 5 $PY -W ignore scripts/pareja.py --splits par --langs $L5 >> state/contraccion.log 2>&1; commit "E124: contracción sin letra alta"
touch state/contraccion1.ok; exit 0
fi
nice -n 5 $PY -W ignore scripts/pareja.py --splits par,apr --langs $LT >> state/contraccion.log 2>&1;       commit "E124: contracción, 19 lenguas, troceo fijo y aprendido"
VMS_SIN_MAYUS=1 nice -n 5 $PY -W ignore scripts/pareja.py --splits par --langs $LT >> state/contraccion.log 2>&1; commit "E124: contracción, 19 lenguas, sin letra alta"
touch state/contraccion.ok
