#!/usr/bin/env bash
# E94 · Ataques de clave única (E61 palabra=número, E54 palabra=1-2 letras) con el ALFABETO REDUCIDO AMPLIADO por las confusiones medidas
# entre transcripciones (E92: r/s, p/f, número de i; además de k=t, ch=sh, l=r, a=o, e+ de E69). CON y SIN la letra alta inicial (decisión 16).
# ~13 h, 8 hilos. Reanudable: results/{numeros,pareja}_fusx(_sm).jsonl. Lo lanza el relevo. Parar: matar este bash y su python por PID.
cd "$(dirname "$0")/.."
export VMS_FUSION="k=t,p=f,ch=sh,l=r,l=s,a=o,e+,i+" VMS_FUSION_SUF=_fusx
PY="nice -n 5 .venv/bin/python -W ignore"
for sm in "" 1; do
  [ -e state/EMERGENCIA ] && exit 1
  export VMS_SIN_MAYUS=$sm
  echo "== fusx sm=${sm:-0} $VMS_FUSION $(date '+%F %T')"
  $PY scripts/numeros.py                                                          >> state/numeros_fusx.log 2>&1
  $PY scripts/pareja.py --splits par,palabra --sections B,A --directions fwd,rev  >> state/pareja_fusx.log 2>&1
  $PY scripts/pareja.py --splits tri,apr --sections B,A --directions fwd,rev      >> state/pareja_fusx.log 2>&1
  flock state/git.lock -c "git add results/numeros_fusx*.jsonl results/pareja_fusx*.jsonl && git commit -qm 'E94: alfabeto ampliado sm=${sm:-0}

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_012Brxic2xnTKQNhZfgE3msa' && git push -q" >> state/pareja_fusx.log 2>&1
done
echo "fin cola_fusx $(date '+%F %T')"
