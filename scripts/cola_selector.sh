#!/bin/bash
# E121: CIFRA DE SELECTOR (usuario 2026-12-29: "un carácter indicara que se tome la siguiente letra o las siguientes dos o la anterior y la
# siguiente... o que haya un carácter de inicio y otro de fin"). Criba sin clave (scripts/analisis/selector_criba.py) + ataque con clave
# (homofónico + nulos de E60) sobre lo seleccionado por cada regla que pasa la criba, con controles wshuf y markov. CPU 6 hilos, nice,
# reanudable (results/selector*.jsonl). Uso: cola_selector.sh 1 (tanda corta, ~11 h; deja state/selector1.ok) | 2 (resto, >100 h; empieza por glifos raros y agrupada dentro, ~25 h; state/selector.ok).
# Parar: matar este bash y su python por PID.
cd "$(dirname "$0")/.."
PY=.venv/bin/python
LOG=state/selector.log
commit() { flock state/git.lock -c "git add results/selector* && git commit -qm '$1' && git push -q" || true; }
run() { nice -n 5 $PY -W ignore scripts/selector.py "$@" >> $LOG 2>&1; nice -n 5 $PY -W ignore scripts/selector.py --informe >> $LOG 2>&1; }
L5=la,it,cs_old,gmh,fr
L14=$($PY -c "import yaml; print(','.join(l for l in yaml.safe_load(open('config/languages.yaml')) if l not in '$L5'.split(',')))")
SV6=la_sv,it_sv,cs_old_sv,gmh_sv,fr_sv,la_abr
if [ "$1" = 1 ]; then
  nice -n 5 $PY -W ignore scripts/analisis/selector_criba.py >> $LOG 2>&1
  run --control
  # la idea concreta del usuario: trocitos de CADA palabra entre un glifo de inicio y otro de fin (+ marcas sencillas y verbosas)
  run --cabs glyph/B/ma,glyph/A/ma --dirs fwd --langs $L5 --tipos m
  run --cabs glyph/B/ma,glyph/A/ma --dirs fwd --langs $L5,$SV6 --tipos b --ambito pal
  commit "E121: cifra de selector, tanda 1 (marcas y trocitos de cada palabra; glyph, con letra alta, fwd)"
  touch state/selector1.ok
else
  # añadido 2026-12-29 (usuario: "sí, añádelo"): (a) glifos RAROS de inicio/fin (criba ~1,5 h + ataque ~10 h);
  # (b) cifra AGRUPADA de E117 (las familia/K que pasaron su control) y lenguas ABREVIADAS dentro de los trocitos de cada palabra (~13 h)
  nice -n 5 $PY -W ignore scripts/analisis/selector_criba.py --raros >> $LOG 2>&1
  run --control --raros solo --langs la,it,cs_old
  run --cabs glyph/B/ma,glyph/A/ma --dirs fwd --langs $L5,fr_abr,la_abr --tipos b --raros solo --max-reglas 150
  commit "E121: selector, glifos raros de inicio y fin"
  run --control --grupos auto --langs la,it,cs_old,la_abr
  run --cabs glyph/B/ma,glyph/A/ma --dirs fwd --langs la,it,cs_old,la_abr --grupos auto --tipos b --ambito pal --max-reglas 60
  run --cabs glyph/B/ma,glyph/A/ma --dirs fwd --langs fr_abr,la_abr_sv,fr_abr_sv --tipos b --ambito pal
  commit "E121: selector, cifra agrupada y abreviadas dentro de los trocitos"
  run --cabs glyph/B/ma,glyph/A/ma --dirs fwd --langs $L5 --tipos b,u --ambito flujo,pal;  commit "E121: selector, tanda 2 (corchetes en el texto y dos marcas)"
  run --cabs glyph/B/sm,glyph/A/sm --dirs fwd --langs $L5 --tipos m;                         commit "E121: selector, tanda 3 (sin letra alta)"
  run --cabs glyph/B/sm,glyph/A/sm --dirs fwd --langs $L5,$SV6 --tipos b --ambito pal
  run --cabs glyph/B/ma,glyph/A/ma --dirs rev --langs $L5 --tipos m,b --ambito pal;         commit "E121: selector, tanda 4 (rev)"
  run --cabs glyph/B/ma,glyph/A/ma --dirs fwd --langs $L14 --tipos m,b --ambito pal;        commit "E121: selector, tanda 5 (otras 14 lenguas)"
  run --cabs eva/B/ma,eva/A/ma --dirs fwd --langs $L5 --tipos m,b --ambito pal;             commit "E121: selector, tanda 6 (troceo eva)"
  run --cabs glyph/B/sm,glyph/A/sm,glyph/B/ma,glyph/A/ma --dirs fwd,rev --langs $L5 --tipos b,u --ambito flujo,pal; commit "E121: selector, tanda 7 (resto)"
  touch state/selector.ok
fi
