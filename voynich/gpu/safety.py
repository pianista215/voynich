"""Protección de la GPU: ciclo de trabajo + guardián térmico/potencia (NVML, sin sudo).

La GPU tiene ~5 años: preferimos ir más lentos que forzarla.
- duty_cycle: fracción del tiempo calculando (0.6 = descansa 40 %).
- Si la temperatura llega a max_temp (o la potencia supera max_power_w de forma
  sostenida) se pausa hasta bajar a resume_temp.
"""
from __future__ import annotations

import time


class GpuGuard:
    def __init__(self, cfg: dict | None, device: int = 0):
        cfg = cfg or {}
        self.duty = float(cfg.get("duty_cycle", 1.0))
        self.max_temp = int(cfg.get("max_temp", 83))
        self.resume_temp = int(cfg.get("resume_temp", self.max_temp - 10))
        self.max_power = float(cfg.get("max_power_w", 1e9))
        self.h = None
        try:
            import pynvml
            pynvml.nvmlInit()
            self.nv = pynvml
            self.h = pynvml.nvmlDeviceGetHandleByIndex(device)
        except Exception as e:  # noqa: BLE001
            # sin lectura de temperatura (p.ej. driver actualizado sin reiniciar): ir más suave
            self.duty = min(self.duty, float(cfg.get("blind_duty_cycle", 0.5)))
            print(f"[guard] NVML no disponible ({e}); sin control térmico -> ciclo de trabajo "
                  f"{self.duty:.2f}. Reinicia el equipo para recuperar la lectura de temperatura.")
        self._over_power = 0

    def temp(self) -> int | None:
        if self.h is None:
            return None
        return self.nv.nvmlDeviceGetTemperature(self.h, self.nv.NVML_TEMPERATURE_GPU)

    def power(self) -> float | None:
        if self.h is None:
            return None
        return self.nv.nvmlDeviceGetPowerUsage(self.h) / 1000.0

    def status(self) -> str:
        t, p = self.temp(), self.power()
        return "" if t is None else f"{t}°C {p:.0f}W"

    def after_launch(self, launch_seconds: float, stop) -> bool:
        """Llamar tras cada lanzamiento. Devuelve True si hubo pausa térmica."""
        if self.duty < 1.0:
            rest = launch_seconds * (1.0 - self.duty) / self.duty
            end = time.time() + rest
            while not stop():
                left = end - time.time()  # se calcula UNA vez: antes podía salir negativo
                if left <= 0:
                    break
                time.sleep(min(0.1, left))
        t, p = self.temp(), self.power()
        if t is None:
            return False
        # potencia: si 5 lanzamientos seguidos superan el máximo, descansar más
        self._over_power = self._over_power + 1 if p > self.max_power else 0
        if self._over_power >= 5:
            self.duty = max(0.2, self.duty * 0.9)
            self._over_power = 0
            print(f"\n[guard] potencia {p:.0f}W > {self.max_power:.0f}W: ciclo de trabajo -> {self.duty:.2f}")
        if t >= self.max_temp:
            print(f"\n[guard] {t}°C >= {self.max_temp}°C: pausa hasta {self.resume_temp}°C")
            while not stop():
                time.sleep(2)
                t = self.temp()
                if t <= self.resume_temp:
                    print(f"[guard] {t}°C: reanudando")
                    break
            return True
        return False


def cpu_temp() -> int | None:
    """Temperatura de la CPU (°C) por hwmon, sin sudo: k10temp Tctl (AMD) o coretemp (Intel)."""
    from pathlib import Path
    for h in Path("/sys/class/hwmon").glob("hwmon*"):
        try:
            name = (h / "name").read_text().strip()
            if name in ("k10temp", "coretemp", "zenpower"):
                return int((h / "temp1_input").read_text()) // 1000
        except OSError:
            continue
    return None


class CpuGuard:
    """Guardián térmico del trabajador CPU (5900X: Tjmax 90 °C). Mismo protocolo que GpuGuard:
    a max_temp se pausa (con checkpoint) hasta bajar a resume_temp. Si no hay lectura, va al
    ciclo de trabajo de seguridad."""

    def __init__(self, cfg: dict | None, aux: bool = False):
        cfg = cfg or {}
        self.duty = float(cfg.get("duty_cycle", 1.0))
        self.max_temp = int(cfg.get("max_temp", 85))
        self.resume_temp = int(cfg.get("resume_temp", self.max_temp - 10))
        if aux:   # trabajos auxiliares encima del KL2: este los mantiene a ~77 °C y nunca bajarían a resume_temp (E95 atascado 2026-12-24)
            self.resume_temp = int(cfg.get("resume_temp_aux", self.resume_temp))
        if cpu_temp() is None:
            self.duty = min(self.duty, float(cfg.get("blind_duty_cycle", 0.5)))
            print(f"[cpu-guard] sin lectura de temperatura: ciclo de trabajo {self.duty:.2f}")

    def status(self) -> str:
        t = cpu_temp()
        return f"cpu {t}°C" if t is not None else "cpu"

    def after_launch(self, launch_seconds: float, stop) -> bool:
        if self.duty < 1.0:
            end = time.time() + launch_seconds * (1.0 - self.duty) / self.duty
            while not stop() and time.time() < end:
                time.sleep(0.1)
        t = cpu_temp()
        if t is None or t < self.max_temp:
            return False
        print(f"\n[cpu-guard] {t}°C >= {self.max_temp}°C: pausa hasta {self.resume_temp}°C")
        while not stop():
            time.sleep(2)
            t = cpu_temp()
            if t is None or t <= self.resume_temp:
                print(f"[cpu-guard] {t}°C: reanudando")
                break
        return True
