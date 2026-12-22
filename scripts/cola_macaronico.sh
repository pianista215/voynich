#!/usr/bin/env bash
# Undécima cola (PREPARADA, sin lanzar; usuario 2026-12-22): idea 1 del "monje del s. XV", texto MACARRÓNICO (latín + lengua vulgar).
# Modelos mx_<v> de voynich/macaronico.py. Ataque de clave única de E54/E56 (scripts/pareja.py) con y sin manías del escriba
# (decisión 16: VMS_LIMPIO=1 quita la letra alta inicial). Controles positivos: state/macaronico_cp.jsonl y BITACORA E90.
# Reanudable (results/pareja.jsonl y pareja_lim.jsonl; ids con mx_). Para parar: matar este bash y su python por PID.
cd "$(dirname "$0")/.."
[ -e state/EMERGENCIA ] && exit 1
PY="nice -n 5 .venv/bin/python -W ignore"
MX=mx_it,mx_osp_xv,mx_osp_med,mx_ca,mx_gp,mx_gl_pt_xv,mx_fr,mx_oc,mx_enm,mx_gmh,mx_dum
echo "== cola_macaronico $(date '+%F %T')"
for LIMPIO in "" 1; do
  [ -e state/EMERGENCIA ] && exit 1
  VMS_LIMPIO=$LIMPIO $PY scripts/pareja.py --langs $MX --splits esq:verbose,esq:glyph_i --sections B,A --directions fwd,rev >> state/macaronico.log 2>&1
  VMS_LIMPIO=$LIMPIO $PY scripts/pareja.py --langs $MX --splits par --sections B,A --directions fwd,rev                     >> state/macaronico.log 2>&1
done
echo "fin cola_macaronico $(date '+%F %T')"
