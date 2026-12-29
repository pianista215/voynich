#!/bin/bash
# E121: CIFRA DE SELECTOR (usuario 2026-12-29: "un carácter indicara que se tome la siguiente letra o las siguientes dos o la anterior y la
# siguiente... o que haya un carácter de inicio y otro de fin"). Criba sin clave (scripts/analisis/selector_criba.py) + ataque con clave
# (homofónico + nulos de E60) sobre lo seleccionado por cada regla que pasa la criba, con controles wshuf y markov. CPU 6 hilos, nice,
# reanudable (results/selector*.jsonl). Uso: cola_selector.sh 1 (tanda corta, ~11 h; deja state/selector1.ok) | 2 (resto, ~65 h; state/selector.ok).
# Parar: matar este bash y su python por PID.
cd "$(dirname "$0")/.."
PY=.venv/bin/python
LOG=state/selector.log
commit() { flock state/git.lock -c "git add results/selector* && git commit -qm '$1' && git push -q" || true; }
run() { nice -n 5 $PY -W ignore scripts/selector.py "$@" >> $LOG 2>&1; nice -n 5 $PY -W ignore scripts/selector.py --informe >> $LOG 2>&1; }
L5=la,it,cs_old,gmh,fr
L14=$($PY -c "import yaml; print(','.join(l for l in yaml.safe_load(open('config/languages.yaml')) if l not in '$L5'.split(',')))")
if [ "$1" = 1 ]; then
  nice -n 5 $PY -W ignore scripts/analisis/selector_criba.py >> $LOG 2>&1
  run --control
  run --cabs glyph/B/ma,glyph/A/ma --dirs fwd --langs $L5
  commit "E121: cifra de selector, tanda 1 (glyph, con letra alta, fwd, 5 lenguas)"
  touch state/selector1.ok
else
  run --cabs glyph/B/ma,glyph/A/ma --dirs rev --langs $L5;  commit "E121: selector, tanda 2 (rev)"
  run --cabs glyph/B/sm,glyph/A/sm --dirs fwd --langs $L5;  commit "E121: selector, tanda 3 (sin letra alta)"
  run --cabs glyph/B/ma,glyph/A/ma --dirs fwd --langs $L14; commit "E121: selector, tanda 4 (otras 14 lenguas)"
  run --cabs eva/B/ma,eva/A/ma --dirs fwd --langs $L5;      commit "E121: selector, tanda 5 (troceo eva)"
  touch state/selector.ok
fi
