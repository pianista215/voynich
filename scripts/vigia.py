#!/usr/bin/env python3
"""Vigía independiente de los trabajadores (segunda barrera, además de los guardianes internos).

Cada 30 s: temperaturas CPU (Tctl), GPU y NVMe -> state/temps.log (una línea cada 5 min, o
siempre que algo pase de lo normal).
EMERGENCIA (3 lecturas seguidas por encima de CPU >= 88 °C, GPU >= 80 °C o NVMe >= 70 °C):
mata primero las cadenas `cola.sh` (para que no lancen la siguiente campaña), después SIGINT a
los `vms search` (guardan checkpoint) y deja state/EMERGENCIA con el motivo.
Sincronización (cada 5 min): trabajos 'running' de un trabajador sin proceso vivo, trabajos
reservados por los dos, resultados duplicados -> se anotan en el registro como AVISO.

Uso: .venv/bin/python scripts/vigia.py   (en segundo plano; se para con kill)
"""
import os
import signal
import sqlite3
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from voynich.gpu.safety import cpu_temp  # noqa: E402

LOG = ROOT / "state" / "temps.log"
LIM = {"cpu": 88, "gpu": 80, "nvme": 70}
NORMAL = {"cpu": 82, "gpu": 72, "nvme": 60}


def gpu_temp():
    try:
        out = subprocess.run(["nvidia-smi", "--query-gpu=temperature.gpu,power.draw",
                              "--format=csv,noheader,nounits"], capture_output=True, text=True,
                             timeout=10).stdout.strip().split(",")
        return int(out[0]), float(out[1])
    except Exception:  # noqa: BLE001
        return None, None


def nvme_temp():
    ts = []
    for h in Path("/sys/class/hwmon").glob("hwmon*"):
        try:
            if (h / "name").read_text().strip() == "nvme":
                ts.append(int((h / "temp1_input").read_text()) // 1000)
        except OSError:
            pass
    return max(ts) if ts else None


def procs():
    out = subprocess.run(["ps", "-eo", "pid,args"], capture_output=True, text=True).stdout
    cola, search = [], {"gpu": [], "cpu": []}
    for line in out.splitlines()[1:]:
        pid, _, args = line.strip().partition(" ")
        if "vigia.py" in args:
            continue
        if args.startswith("bash scripts/cola.sh") or args.startswith("/bin/bash scripts/cola.sh"):
            cola.append(int(pid))
        elif "voynich.cli search" in args:
            search["cpu" if "--cpu" in args else "gpu"].append(int(pid))
    return cola, search


def log(msg):
    with open(LOG, "a") as f:
        f.write(time.strftime("%F %T ") + msg + "\n")


def emergency(reason):
    cola, search = procs()
    for p in cola:
        os.kill(p, signal.SIGTERM)
    time.sleep(1)
    for p in search["gpu"] + search["cpu"]:
        os.kill(p, signal.SIGINT)
    (ROOT / "state" / "EMERGENCIA").write_text(time.strftime("%F %T ") + reason + "\n")
    log(f"EMERGENCIA: {reason}. Paradas cadenas {cola} y búsquedas {search} (con checkpoint).")


def sync_check():
    _, search = procs()
    con = sqlite3.connect(ROOT / "state" / "search.db", timeout=30)
    msgs = []
    for w in ("gpu", "cpu"):
        n = con.execute("SELECT count(*) FROM jobs WHERE status='running' AND "
                        "COALESCE(worker,'gpu')=?", (w,)).fetchone()[0]
        if n and not search[w]:
            msgs.append(f"{n} trabajos 'running' de {w} sin proceso vivo (se recuperan al relanzar {w})")
        # GPU/CPU con el kernel: 1 lote = 16; anillos (scorer 'ring', solo CPU): 4 por hilo (≤ 128)
        nk = con.execute("SELECT count(*) FROM jobs WHERE status='running' AND COALESCE(worker,'gpu')=? "
                         "AND IFNULL(scorer,'quad')!='ring'", (w,)).fetchone()[0]
        if nk > 16:
            msgs.append(f"{w} tiene {nk} trabajos 'running' (> 1 lote)")
        if n - nk > 128:
            msgs.append(f"{w} tiene {n - nk} trabajos de anillos 'running' (> 128)")
    # una búsqueda que se cae deja un Traceback en su log y la cadena salta EN SILENCIO a la siguiente
    # campaña (E34): avisar de los logs recientes con errores
    for f in (ROOT / "state").glob("search_*.log"):
        if time.time() - f.stat().st_mtime < 600 and "Traceback" in f.read_text(errors="ignore")[-20000:]:
            msgs.append(f"{f.name} termina con un error (Traceback): la campaña pudo quedar a medias")
    dup = con.execute("SELECT count(*) FROM jobs j WHERE status='done' AND NOT EXISTS "
                      "(SELECT 1 FROM results r WHERE r.job_id=j.id)").fetchone()[0]
    if dup:
        msgs.append(f"{dup} trabajos 'done' sin resultado")
    con.close()
    return msgs


def main():
    over = 0
    last_line = last_sync = 0.0
    log("vigía arrancado")
    while True:
        c, (g, pw), n = cpu_temp(), gpu_temp(), nvme_temp()
        t = {"cpu": c, "gpu": g, "nvme": n}
        hot = [k for k, v in t.items() if v is not None and v >= LIM[k]]
        warm = [k for k, v in t.items() if v is not None and v >= NORMAL[k]]
        over = over + 1 if hot else 0
        line = f"cpu {c}°C · gpu {g}°C {pw or 0:.0f}W · nvme {n}°C"
        if warm or time.time() - last_line > 300:
            log(line + (f"  ALTA: {','.join(warm)}" if warm else ""))
            last_line = time.time()
        if over >= 3:
            emergency(f"{line} (límites {LIM})")
            over = 0
        if time.time() - last_sync > 300:
            for m in sync_check():
                log("AVISO sincronización: " + m)
            last_sync = time.time()
        time.sleep(30)


if __name__ == "__main__":
    main()
