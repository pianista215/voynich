# E90 · Pruebas del texto macarrónico (ver docs/BITACORA.md, E90)
Orden: `python -m voynich.macaronico` (modelos mx_*) → `cp_mx.py`, `cp_mx_corto.py` (controles positivos → state/macaronico_cp.jsonl, copia en
results/macaronico_controles.jsonl) → `../macaronico_rescore.py` (re-puntuar claves guardadas → results/macaronico.md) → `tramos.py`/`tramos2.py`
(medidas por tramos) → `ganancia.py` (calibración de la ganancia) → `ganancia_todo.py` (todas las claves → results/macaronico_ganancia.json) →
`tramos3.py`, `larit_ctl.py` (controles re-resueltos de los casos más altos). Los scripts se encadenan con exec(): ejecutarlos desde esta carpeta.
