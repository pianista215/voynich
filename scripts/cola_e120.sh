#!/bin/bash
# E120: CAPAS APILADAS (usuario 2026-12-29: "Muy bien adelante"): lado del texto claro SIN VOCALES (+ abreviado) × cifra AGRUPADA, lado de los
# glifos glyph^ / verbose / apr_todo × alfabeto de variantes fundidas × con/sin letra alta × fwd/rev/wordrev. Motor de clave única (homófonos + nulos)
# y lectura Viterbi; VALIDACIÓN CRUZADA (clave con el 80 %, se lee el 20 % apartado). CPU 6 hilos con nice, reanudable
# (results/agrupada_e120*.jsonl). La lanza el relevo como trabajo 'cpu' detrás de E119 (state/apilada.ok). Deja state/e120.ok.
# Parar: matar este bash y su python por PID.
cd "$(dirname "$0")/.."
PY=.venv/bin/python
LOG=state/e120.log
commit() { flock state/git.lock -c "git add results/agrupada_e120*.jsonl && git commit -qm '$1' && git push -q" || true; }
run() { nice -n 5 $PY -W ignore scripts/agrupada.py --tag _e120 "$@" >> $LOG 2>&1; }
$PY -W ignore -c "from voynich import derivadas as d; d.construye_sv(d.BASE + ['la_abr', 'fr_abr'])" >> $LOG 2>&1
# 1) controles positivos con validación cruzada (lenguas sin vocales de varias familias + latín abreviado sin vocales)
run --controles --cv-control --fams f,d --ks 14,12,10 --control-langs la_sv,it_sv,cs_old_sv,fnhd_sv,la_abr_sv
commit "E120: capas apiladas, controles positivos"
SV=$($PY -c "import yaml; print(','.join(l + '_sv' for l in yaml.safe_load(open('config/languages.yaml'))))")
read -r F K < <($PY scripts/agrupada_pasan.py --archivo agrupada_e120_control.jsonl --langs la_sv,it_sv,cs_old_sv,fnhd_sv)
read -r FA KA < <($PY scripts/agrupada_pasan.py --archivo agrupada_e120_control.jsonl --langs la_abr_sv)
echo "$(date '+%F %T') pasan: sin vocales familias=$F K=$K · abreviado sin vocales familias=$FA K=$KA" >> $LOG
SCH=glyph^,verbose,apr_todo
for d in fwd rev wordrev; do
  [ -n "$FA" ] && run --voynich --langs la_abr_sv,fr_abr_sv --fams "$FA" --ks "$KA" --schemes $SCH --directions $d
  [ -n "$F" ] && run --voynich --langs "$SV" --fams "$F" --ks "$K" --schemes $SCH --directions $d
  commit "E120: capas apiladas ($d)"
done
# alfabeto de variantes fundidas (E69) y sin letra alta (decisión 16), dirección normal
vari() {
  [ -n "$FA" ] && run --voynich --langs la_abr_sv,fr_abr_sv --fams "$FA" --ks "$KA" --schemes $SCH --directions fwd
  [ -n "$F" ] && run --voynich --langs "$SV" --fams "$F" --ks "$K" --schemes $SCH --directions fwd
}
( export VMS_FUSION="k=t,ch=sh,l=r,a=o,e+"; vari ); commit "E120: capas apiladas (variantes fundidas)"
( export VMS_SIN_MAYUS=1; vari ); commit "E120: capas apiladas (sin letra alta)"
touch state/e120.ok
