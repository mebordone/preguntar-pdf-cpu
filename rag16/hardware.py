"""Datos de la máquina, en las mismas columnas que el análisis de LocalScore."""

from __future__ import annotations

import platform
import shutil
import subprocess


def _cpu() -> str:
    try:
        with open("/proc/cpuinfo", encoding="utf-8") as handle:
            for linea in handle:
                if linea.lower().startswith("model name"):
                    return linea.split(":", 1)[1].strip()
    except OSError:
        pass
    return platform.processor() or platform.machine()


def _ram_gb() -> float:
    try:
        with open("/proc/meminfo", encoding="utf-8") as handle:
            for linea in handle:
                if linea.startswith("MemTotal"):
                    kb = float(linea.split()[1])
                    return round(kb / (1024 * 1024), 1)
    except OSError:
        pass
    return 0.0


def _gpu() -> str:
    if not shutil.which("nvidia-smi"):
        return "ninguna"
    try:
        salida = subprocess.check_output(
            ["nvidia-smi", "--query-gpu=name", "--format=csv,noheader"],
            text=True,
            timeout=10,
        )
    except (subprocess.SubprocessError, OSError):
        return "ninguna"
    nombres = [linea.strip() for linea in salida.splitlines() if linea.strip()]
    return "; ".join(nombres) if nombres else "ninguna"


def perfil_h(ram_gb: float) -> str:
    """CPU forzada. Los cortes son los del paper: H0 <4, H1 <8, H2 <16, H3 ≥16."""
    if ram_gb < 4:
        return "H0"
    if ram_gb < 8:
        return "H1"
    if ram_gb < 16:
        return "H2"
    return "H3"


def describir_equipo(version_ollama: str) -> dict:
    ram = _ram_gb()
    return {
        "cpu_name": _cpu(),
        "cpu_arch": platform.machine(),
        "ram_gb": ram,
        "kernel": platform.release(),
        "accelerator_type": "CPU",
        "gpu_detectada": _gpu(),
        "perfil_h": perfil_h(ram),
        "runtime": "ollama",
        "runtime_version": version_ollama,
    }
