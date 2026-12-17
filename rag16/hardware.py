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
    """CPU. Los cortes son los del paper: H0 <4, H1 <8, H2 <16, H3 ≥16."""
    if ram_gb < 4:
        return "H0"
    if ram_gb < 8:
        return "H1"
    if ram_gb < 16:
        return "H2"
    return "H3"


def _vram_gb() -> float:
    if not shutil.which("nvidia-smi"):
        return 0.0
    try:
        salida = subprocess.check_output(
            ["nvidia-smi", "--query-gpu=memory.total", "--format=csv,noheader,nounits"],
            text=True,
            timeout=10,
        )
    except (subprocess.SubprocessError, OSError):
        return 0.0
    primera = salida.splitlines()[0].strip() if salida.splitlines() else ""
    try:
        return round(float(primera) / 1024, 1)
    except ValueError:
        return 0.0


def perfil_gpu(nombre: str, vram_gb: float) -> str:
    """GPU. H4 <8, H5 <24, H6 ≥24. H7 si el nombre es de un acelerador de datacenter."""
    alto = nombre.upper()
    datacenter = ("A100", "H100", "H200", "V100", "L40", "MI300", "TESLA", "GAUDI")
    if any(marca in alto for marca in datacenter):
        return "H7"
    if vram_gb < 8:
        return "H4"
    if vram_gb < 24:
        return "H5"
    return "H6"


def describir_equipo(version_ollama: str, gpu: bool = False) -> dict:
    ram = _ram_gb()
    gpu_nombre = _gpu()
    if gpu:
        tipo = "GPU"
        perfil = perfil_gpu(gpu_nombre, _vram_gb())
    else:
        tipo = "CPU"
        perfil = perfil_h(ram)
    return {
        "cpu_name": _cpu(),
        "cpu_arch": platform.machine(),
        "ram_gb": ram,
        "kernel": platform.release(),
        "accelerator_type": tipo,
        "gpu_detectada": gpu_nombre,
        "perfil_h": perfil,
        "runtime": "ollama",
        "runtime_version": version_ollama,
    }
