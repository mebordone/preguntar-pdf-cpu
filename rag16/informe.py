"""Informe en markdown a partir del CSV de una máquina."""

from __future__ import annotations

import csv
import socket
from pathlib import Path

from rag16.fuente import PAGINA_FUENTE, TITULO

COLUMNAS = [
    ("k", "k"),
    ("n_prompt", "n_prompt"),
    ("n_gen", "n_gen"),
    ("prompt_tps", "prompt_tps"),
    ("gen_tps", "gen_tps"),
    ("ttft_ms", "ttft_ms"),
    ("ttft_cliente_s", "ttft_cliente_s"),
    ("total_s", "total_s"),
    ("performance_score", "score"),
    ("citas_verificadas", "citas_ok"),
    ("citas_emitidas", "citas"),
    ("cita_en_top3", "cita_en_top3"),
    ("pagina_en_top3", "pagina_en_top3"),
    ("ram_pico_mb", "ram_mb"),
    ("dijo_no_esta", "no_esta"),
    ("error", "error"),
]


def ruta_informe(gpu: bool = False) -> Path:
    host = socket.gethostname().split(".")[0]
    sufijo = "-gpu" if gpu else ""
    return Path(f"informe-{host}{sufijo}.md")


def _leer(path: Path) -> list[dict]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def _linea_perfil(equipo: dict) -> str:
    perfil = equipo.get("perfil_h", "")
    ram = equipo.get("ram_gb", "")
    if equipo.get("accelerator_type") == "GPU":
        return f"- RAM: {ram} GB. Perfil {perfil} con la GPU."
    return f"- RAM: {ram} GB. Perfil {perfil} con acelerador forzado a CPU."


def _linea_gpu(equipo: dict) -> str:
    nombre = equipo.get("gpu_detectada", "")
    if equipo.get("accelerator_type") == "GPU":
        return f"- GPU usada: {nombre}"
    return f"- GPU detectada y no usada: {nombre}"


def escribir_informe(csv_path: Path, salida: Path) -> None:
    filas = _leer(csv_path)
    if not filas:
        raise SystemExit(f"{csv_path} no tiene corridas.")
    equipo = filas[0]
    lineas = [
        f"# Informe: preguntar a un PDF en CPU ({equipo.get('hostname', '')})",
        "",
        "Matías Bordone Carranza. Medición con Ollama en CPU.",
        "No es un producto. El puntaje usa la fórmula de LocalScore sobre el prompt de la pregunta, no sobre las nueve pruebas sintéticas de LocalScore.",
        "",
        f"Corpus: {TITULO}.",
        f"Fuente: {PAGINA_FUENTE}.",
        "",
        "Marco de medición: el paper CACIC 2026 (3.783 corridas de LocalScore) y el mismo puntaje,",
        "calculado acá sobre el prompt real de la pregunta y no sobre las nueve pruebas sintéticas de LocalScore.",
        "Paper: https://sedici.unlp.edu.ar/handle/10915/201364",
        "LocalScore: https://www.localscore.ai/",
        "Código del análisis: https://github.com/mebordone/localscore-analisis",
        "",
        "Un ✓ de cita significa que la frase está en el pasaje enviado, no que la respuesta sea correcta.",
        "La guía no recomienda un modelo para una notebook de 16 GB. Esa pregunta tiene que abstenerse.",
        "",
        "## Equipo",
        "",
        f"- CPU: {equipo.get('cpu_name', '')} ({equipo.get('cpu_arch', '')})",
        _linea_perfil(equipo),
        _linea_gpu(equipo),
        f"- Kernel: {equipo.get('kernel', '')}",
        f"- Runtime: {equipo.get('runtime', '')} {equipo.get('runtime_version', '')}",
        f"- Modelo: {equipo.get('modelo', '')}. Embeddings: {equipo.get('embedder', '')}.",
        "",
    ]
    try:
        ram = float(equipo.get("ram_gb") or 0)
    except ValueError:
        ram = 0
    if ram >= 24:
        lineas.append(
            "Este equipo tiene 24 GB o más. No es una notebook de 16 GB: los tiempos no se comparan como si lo fueran."
        )
        lineas.append("")
    lineas.extend(
        [
            "`performance_score = 10 * cbrt(prompt_tps * gen_tps * 1000 / ttft_ms)`.",
            "`ttft_ms` es el prefill que reporta Ollama. `ttft_cliente_s` es el reloj hasta la primera palabra, sin la carga del modelo.",
            "",
            "## Corridas",
            "",
            "| " + " | ".join(titulo for _clave, titulo in COLUMNAS) + " |",
            "| " + " | ".join("---" for _ in COLUMNAS) + " |",
        ]
    )
    for fila in filas:
        celdas = []
        for clave, _titulo in COLUMNAS:
            valor = (fila.get(clave) or "").replace("\n", " ")
            if clave == "error" and len(valor) > 80:
                valor = valor[:77] + "..."
            celdas.append(valor)
        lineas.append("| " + " | ".join(celdas) + " |")
    lineas.extend(["", "## Preguntas", ""])
    vistas = []
    for fila in filas:
        ident = fila.get("pregunta_id") or fila.get("pregunta")
        if ident not in vistas:
            vistas.append(ident)
            lineas.append(f"- {fila.get('pregunta_id', '')}: {fila.get('pregunta', '')}")
    lineas.append("")
    salida.write_text("\n".join(lineas), encoding="utf-8")
