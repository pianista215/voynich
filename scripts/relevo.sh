#!/usr/bin/env bash
# Relevo automático (usuario 2026-12-24: "si la CPU o la GPU se quedan sin trabajo, ir lanzando siguientes"; "prioriza siempre los algoritmos
# cortos sobre los largos"). Cada 5 min recorre config/relevo.txt (aprobados, de arriba abajo = del más corto al más largo):
#  - gpu: se lanza si nada usa la GPU (dos vueltas seguidas).
#  - cpu_larga (cadenas largas, p.ej. kl2_cpu): se relanza si la CPU está libre (carga < 12 y < 72 °C, dos vueltas).
#  - cpu (trabajos finitos aprobados): UNO A LA VEZ, por encima de las cadenas largas (no esperan a que acaben): se lanza el primero pendiente si
#    ningún otro trabajo 'cpu' está en marcha y la CPU está < 80 °C dos vueltas seguidas. Campo 6 opcional = requisito (shell: cierto = se puede lanzar).
# No hace nada si existe state/EMERGENCIA. Parada nocturna: matarlo el PRIMERO (antes que las colas).
cd "$(dirname "$0")/.."
LOG=state/relevo.log
cpu_libre_prev=0; gpu_libre_prev=0; tibia_prev=0
while true; do
  if [ -e state/EMERGENCIA ]; then sleep 300; continue; fi
  gpu_ocupada=0
  ps -eo args | grep -qE "voynich.cli search --campaign [a-z_]+$" && gpu_ocupada=1
  [ -n "$(nvidia-smi --query-compute-apps=pid --format=csv,noheader 2>/dev/null)" ] && gpu_ocupada=1
  gpu_libre=$(( !gpu_ocupada )); gpu_ok=$(( gpu_libre && gpu_libre_prev )); gpu_libre_prev=$gpu_libre  # 2 vueltas (huecos de commit entre campañas)
  carga=$(cut -d' ' -f1 /proc/loadavg)
  temp=$(.venv/bin/python -c "from voynich.gpu.safety import cpu_temp; print(cpu_temp() or 99)" 2>/dev/null || echo 99)
  cpu_libre=0; awk -v c="$carga" -v t="$temp" 'BEGIN{exit !(c < 12 && t < 72)}' && cpu_libre=1
  cpu_ok=$(( cpu_libre && cpu_libre_prev )); cpu_libre_prev=$cpu_libre
  tibia=0; awk -v t="$temp" 'BEGIN{exit !(t < 80)}' && tibia=1
  tibia_ok=$(( tibia && tibia_prev )); tibia_prev=$tibia
  # ¿hay ya un trabajo 'cpu' (finito) en marcha?
  hueco=1
  while IFS='|' read -r tipo nombre marcha fin cmd req; do
    [ "$tipo" = cpu ] && bash -c "$marcha" > /dev/null 2>&1 && hueco=0
  done < <(grep -v '^#' config/relevo.txt)
  lanzado_gpu=0; lanzado_cpu=0
  while IFS='|' read -r tipo nombre marcha fin cmd req; do
    [[ -z "$tipo" || "$tipo" == \#* ]] && continue
    bash -c "$marcha" > /dev/null 2>&1 && continue          # ya en marcha
    bash -c "$fin" > /dev/null 2>&1 && continue             # terminado
    if [ -n "$req" ] && ! bash -c "$req" > /dev/null 2>&1; then continue; fi   # requisito sin cumplir
    if [ "$tipo" = gpu ] && [ $gpu_ok = 1 ] && [ $lanzado_gpu = 0 ]; then
      echo "$(date '+%F %T') GPU libre → lanzo $nombre" >> $LOG
      setsid nohup bash -c "$cmd" >> "state/relevo_$nombre.log" 2>&1 < /dev/null &
      lanzado_gpu=1; gpu_ok=0; gpu_libre_prev=0
    elif [ "$tipo" = cpu_larga ] && [ $cpu_ok = 1 ]; then
      echo "$(date '+%F %T') CPU libre (carga $carga, $temp °C) → relanzo $nombre" >> $LOG
      setsid nohup bash -c "$cmd" >> "state/relevo_$nombre.log" 2>&1 < /dev/null &
      cpu_ok=0; cpu_libre_prev=0
    elif [ "$tipo" = cpu ] && [ $hueco = 1 ] && [ $tibia_ok = 1 ] && [ $lanzado_cpu = 0 ]; then
      echo "$(date '+%F %T') hueco CPU ($temp °C) → lanzo $nombre" >> $LOG
      setsid nohup bash -c "$cmd" >> "state/relevo_$nombre.log" 2>&1 < /dev/null &
      lanzado_cpu=1; hueco=0; tibia_prev=0
    fi
  done < config/relevo.txt
  if [ $gpu_ok = 1 ] && [ $lanzado_gpu = 0 ]; then echo "$(date '+%F %T') AVISO: GPU libre y nada aprobado en la lista" >> $LOG; fi
  sleep 300
done
