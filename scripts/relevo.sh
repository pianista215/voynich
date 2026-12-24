#!/usr/bin/env bash
# Relevo automático (usuario 2026-12-24: "si la CPU o la GPU se quedan sin trabajo, ir lanzando siguientes").
# Cada 5 min: recorre config/relevo.txt en orden y lanza el primer trabajo de cada tipo cuyo recurso esté libre,
# que no esté ya en marcha y cuya condición de fin no se cumpla. Un lanzamiento por tipo y vuelta.
# No hace nada si existe state/EMERGENCIA. Parada nocturna: matarlo el PRIMERO (antes que las colas).
cd "$(dirname "$0")/.."
LOG=state/relevo.log
cpu_libre_prev=0; gpu_libre_prev=0
while true; do
  if [ -e state/EMERGENCIA ]; then sleep 300; continue; fi
  gpu_ocupada=0
  ps -eo args | grep -qE "voynich.cli search --campaign [a-z_]+$" && gpu_ocupada=1
  [ -n "$(nvidia-smi --query-compute-apps=pid --format=csv,noheader 2>/dev/null)" ] && gpu_ocupada=1
  gpu_libre=$(( !gpu_ocupada )); gpu_ok=$(( gpu_libre && gpu_libre_prev )); gpu_libre_prev=$gpu_libre  # 2 vueltas seguidas libre (entre campañas hay huecos de commit)
  carga=$(cut -d' ' -f1 /proc/loadavg)
  temp=$(.venv/bin/python -c "from voynich.gpu.safety import cpu_temp; print(cpu_temp() or 99)" 2>/dev/null || echo 99)
  cpu_libre=0; awk -v c="$carga" -v t="$temp" 'BEGIN{exit !(c < 12 && t < 72)}' && cpu_libre=1
  cpu_ok=$(( cpu_libre && cpu_libre_prev )); cpu_libre_prev=$cpu_libre
  lanzado_gpu=0; lanzado_cpu=0
  while IFS='|' read -r tipo nombre marcha fin cmd; do
    [[ -z "$tipo" || "$tipo" == \#* ]] && continue
    bash -c "$marcha" > /dev/null 2>&1 && continue         # ya en marcha
    bash -c "$fin" > /dev/null 2>&1 && continue            # terminado
    if [ "$tipo" = gpu ] && [ $gpu_ok = 1 ] && [ $lanzado_gpu = 0 ]; then
      echo "$(date '+%F %T') GPU libre → lanzo $nombre" >> $LOG
      setsid nohup bash -c "$cmd" >> "state/relevo_$nombre.log" 2>&1 < /dev/null &
      lanzado_gpu=1; gpu_ok=0; gpu_libre_prev=0
    elif [ "$tipo" = cpu ] && [ $cpu_ok = 1 ] && [ $lanzado_cpu = 0 ]; then
      echo "$(date '+%F %T') CPU libre (carga $carga, $temp °C) → lanzo $nombre" >> $LOG
      setsid nohup bash -c "$cmd" >> "state/relevo_$nombre.log" 2>&1 < /dev/null &
      lanzado_cpu=1; cpu_libre_prev=0
    fi
  done < config/relevo.txt
  # aviso si todo está libre y no queda nada aprobado
  if [ $gpu_ok = 1 ] && [ $lanzado_gpu = 0 ]; then echo "$(date '+%F %T') AVISO: GPU libre y nada aprobado en la lista" >> $LOG; fi
  sleep 300
done
