#!/bin/bash
# E119: CIFRA APILADA = cifra agrupada (E117) + otra capa a la vez (usuario 2026-12-28: "Prepáralo todo y ponlo a la cola para cuando acabe
# lo actual"). CPU 6 hilos con nice; reanudable (results/agrupada_apilada*.jsonl). La lanza el relevo como trabajo 'cpu' cuando E117 ha terminado
# (state/agrupada.ok). Solo usa las (familia, K) que pasaron el control de E117. Parar: matar este bash y su python por PID.
#  1) controles: (a) TOKENIZACIÓN IMPERFECTA (10 % y 20 % de símbolos mal troceados) en la e it; (b) lenguas ABREVIADAS (la_abr, fr_abr: manuscritos
#     reales con sus abreviaturas, E64) sin error de troceo.
#  2) abreviadas que pasan → Voynich con glyph^, verbose y apr_todo (agrupación verbosa aprendida), fwd/rev/wordrev + sin letra alta;
#  3) si el troceo imperfecto del 10 % pasa → apr_todo en las 19 lenguas, fwd/rev/wordrev + sin letra alta.
cd "$(dirname "$0")/.."
PY=.venv/bin/python
LOG=state/apilada.log
commit() { flock state/git.lock -c "git add results/agrupada_apilada*.jsonl && git commit -qm '$1' && git push -q" || true; }
run() { nice -n 5 $PY -W ignore scripts/agrupada.py --tag _apilada "$@" >> $LOG 2>&1; }
read -r FAMS KS < <($PY scripts/agrupada_pasan.py)
echo "$(date '+%F %T') E117 pasó con familias=$FAMS K=$KS" >> $LOG
if [ -z "$FAMS" ]; then echo "E117 no pasó ningún control: nada que apilar" >> $LOG; touch state/apilada.ok; exit 0; fi
run --controles --fams "$FAMS" --ks "$KS" --control-langs la,it --tokerr 0.1,0.2
run --controles --fams "$FAMS" --ks "$KS" --control-langs la_abr,fr_abr --tokerr 0
commit "E119: cifra apilada, controles positivos"
for L in la_abr fr_abr; do
  read -r F K < <($PY scripts/agrupada_pasan.py --archivo agrupada_apilada_control.jsonl --langs $L --te 0)
  echo "$(date '+%F %T') $L: pasan familias=$F K=$K" >> $LOG
  [ -z "$F" ] && continue
  for d in fwd rev wordrev; do
    run --voynich --langs $L --fams "$F" --ks "$K" --schemes glyph^,verbose,apr_todo --directions $d
    commit "E119: cifra apilada, $L ($d)"
  done
  VMS_SIN_MAYUS=1 run --voynich --langs $L --fams "$F" --ks "$K" --schemes glyph^,verbose,apr_todo --directions fwd
  commit "E119: cifra apilada, $L sin letra alta"
done
read -r F K < <($PY scripts/agrupada_pasan.py --archivo agrupada_apilada_control.jsonl --langs la,it --te 0.1)
echo "$(date '+%F %T') troceo imperfecto 10 %: pasan familias=$F K=$K" >> $LOG
if [ -n "$F" ]; then
  for d in fwd rev wordrev; do
    run --voynich --fams "$F" --ks "$K" --schemes apr_todo --directions $d
    commit "E119: cifra apilada, apr_todo ($d)"
  done
  VMS_SIN_MAYUS=1 run --voynich --fams "$F" --ks "$K" --schemes apr_todo --directions fwd
  commit "E119: cifra apilada, apr_todo sin letra alta"
fi
touch state/apilada.ok
