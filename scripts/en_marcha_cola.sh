#!/usr/bin/env bash
# Sale con 0 si hay una cadena scripts/cola.sh del trabajador pedido (gpu|cpu) en marcha. Para scripts/relevo.sh.
# Las dos cadenas tienen la misma línea de órdenes; se distinguen por WORKER=cpu en su entorno.
for p in $(pgrep -f "^bash scripts/cola.sh "); do
  if tr '\0' '\n' < /proc/$p/environ 2>/dev/null | grep -qx "WORKER=cpu"; then w=cpu; else w=gpu; fi
  [ "$w" = "$1" ] && exit 0
done
exit 1
