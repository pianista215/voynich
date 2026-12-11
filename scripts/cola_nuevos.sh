#!/usr/bin/env bash
# Cuarta cola (E60, E61, E64-E67), de más corta a más larga. Reanudable: para parar, matar este bash y su python por PID.
cd "$(dirname "$0")/.."
# si ya hay un numeros.py en marcha (lanzado a mano), espera a que acabe
while ps -eo args | grep -q "^\.venv/bin/python -W ignore scripts/numeros\.py"; do sleep 20; done
PY="nice -n 5 .venv/bin/python -W ignore"
$PY scripts/numeros.py                                             >> state/numeros.log 2>&1  # E61 palabra = número (letra)
# E64: modelos de lengua abreviada y sin vocales, cuando acabe la descarga del corpus CoMMA
while ps -eo args | grep -q "^python3 -I scripts/fetch_comma\.py"; do sleep 20; done
[ -e data/lang/la_abr/COMPLETO ] || { $PY -m voynich.derivadas > state/derivadas.log 2>&1 && touch data/lang/la_abr/COMPLETO; }
ABR=la_abr,fr_abr
$PY scripts/numeros.py --langs $ABR --solo '(cp|fwd|rev)/(todo|B)/sep/3/' >> state/numeros.log 2>&1
$PY scripts/parte.py --partes ini_linea,fin_linea,altas            >> state/parte.log 2>&1    # E67 mensaje en una parte
$PY scripts/bifolio.py --directions fwd                            >> state/bifolio.log 2>&1  # E65 clave por bifolio
$PY scripts/bifolio.py --directions fwd --langs $ABR               >> state/bifolio.log 2>&1
$PY scripts/bifolio.py --directions rev,wordrev                    >> state/bifolio.log 2>&1
$PY scripts/cruz.py                                                >> state/cruz.log 2>&1     # E66 corte cruzado
$PY scripts/cruz.py --langs $ABR                                   >> state/cruz.log 2>&1
$PY scripts/parte.py --partes ini_palabra,fin_palabra              >> state/parte.log 2>&1    # E67 (palabras)
$PY scripts/nulos.py --directions fwd                              >> state/nulos.log 2>&1    # E60 glifos nulos
$PY scripts/nulos.py --directions fwd --langs derivadas            >> state/nulos.log 2>&1    # E64
$PY scripts/pareja.py --langs $ABR --splits par --sections B,A     >> state/pareja_abr.log 2>&1 # E64 sobre E54
$PY scripts/nulos.py --directions rev,wordrev                      >> state/nulos.log 2>&1
$PY scripts/nulos.py --directions rev,wordrev --langs derivadas    >> state/nulos.log 2>&1
echo "fin cola_nuevos $(date '+%F %T')"
