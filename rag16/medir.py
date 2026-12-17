"""Una pregunta, la comparación 3 contra 10, y el CSV con métricas de LocalScore."""

from __future__ import annotations

import csv
import socket
from pathlib import Path

from rag16.citar import dijo_que_no_esta, formatear_verificacion, verificar_citas
from rag16.hardware import describir_equipo
from rag16.ollama_cliente import Ollama
from rag16.recuperar import Indice

CAMPOS = [
    "hostname",
    "cpu_name",
    "cpu_arch",
    "ram_gb",
    "kernel",
    "accelerator_type",
    "gpu_detectada",
    "perfil_h",
    "runtime",
    "runtime_version",
    "modelo",
    "embedder",
    "k",
    "pregunta_id",
    "pregunta",
    "n_prompt",
    "n_gen",
    "prompt_tps",
    "gen_tps",
    "ttft_ms",
    "ttft_cliente_s",
    "total_s",
    "performance_score",
    "ram_pico_mb",
    "citas_emitidas",
    "citas_verificadas",
    "cita_en_top3",
    "pagina_esperada",
    "pagina_en_top3",
    "pagina_en_topk",
    "sin_respuesta_esperada",
    "dijo_no_esta",
    "error",
]

INSTRUCCIONES = (
    "Respondé únicamente con el texto de los pasajes. "
    "Cada afirmación lleva una frase textual entre comillas y el número de pasaje, "
    'así: "frase exacta del pasaje" (pasaje 2). '
    "Si la respuesta no está en los pasajes, respondé exactamente: No está en tus documentos."
)


def _sufijo(gpu: bool) -> str:
    return "-gpu" if gpu else ""


def ruta_csv(gpu: bool = False) -> Path:
    host = socket.gethostname().split(".")[0]
    return Path(f"corridas-{host}{_sufijo(gpu)}.csv")


def performance_score(prompt_tps: float, gen_tps: float, ttft_ms: float) -> float | None:
    """Misma fórmula que LocalScore, sobre esta corrida y no sobre sus nueve pruebas sintéticas."""
    if prompt_tps <= 0 or gen_tps <= 0 or ttft_ms <= 0:
        return None
    return 10.0 * (prompt_tps * gen_tps * (1000.0 / ttft_ms)) ** (1.0 / 3.0)


def _tps(tokens: int, nanos: int) -> float | None:
    if tokens <= 0 or nanos <= 0:
        return None
    return round(tokens / (nanos / 1e9), 3)


def _cubre(fragmento: dict, pagina: int) -> bool:
    return fragmento["pagina"] <= pagina <= fragmento["pagina_fin"]


def _pagina_en(candidatos: list[dict], pagina: int | None, hasta: int) -> bool | None:
    if pagina is None:
        return None
    return any(frag["rank"] <= hasta and _cubre(frag, pagina) for frag in candidatos)


def armar_prompt(pregunta: str, pasajes: list[dict]) -> tuple[str, list[dict]]:
    """El más relevante queda junto a la pregunta. `n` es el número que ve el modelo."""
    ordenados = list(reversed(pasajes))
    bloques = [f"Instrucciones:\n{INSTRUCCIONES}", ""]
    etiquetados = []
    for numero, pasaje in enumerate(ordenados, start=1):
        etiquetado = dict(pasaje)
        etiquetado["n"] = numero
        etiquetados.append(etiquetado)
        bloques.append(
            f"Pasaje {numero} ({pasaje['archivo']}, página {pasaje['pagina']}):\n{pasaje['texto']}"
        )
        bloques.append("")
    bloques.append(f"Pregunta:\n{pregunta}")
    return "\n".join(bloques), etiquetados


def _fila_base(equipo: dict, modelo: str, embedder: str, k: int, item: dict) -> dict:
    fila = {campo: "" for campo in CAMPOS}
    fila.update(equipo)
    fila.update(
        {
            "hostname": socket.gethostname().split(".")[0],
            "modelo": modelo,
            "embedder": embedder,
            "k": k,
            "pregunta_id": item.get("id", ""),
            "pregunta": item["pregunta"],
            "pagina_esperada": item.get("pagina") if item.get("pagina") is not None else "",
            "sin_respuesta_esperada": bool(item.get("sin_respuesta")),
        }
    )
    return fila


def _celda(valor):
    if isinstance(valor, bool):
        return "si" if valor else "no"
    if valor is None:
        return ""
    return valor


def anexar_fila(path: Path, fila: dict) -> None:
    nueva = not path.exists() or path.stat().st_size == 0
    with path.open("a", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=CAMPOS)
        if nueva:
            writer.writeheader()
        writer.writerow({campo: _celda(fila.get(campo, "")) for campo in CAMPOS})


def _calentar(ollama: Ollama, modelo: str) -> None:
    print("  descargando el modelo para no reutilizar el prompt anterior")
    ollama.descargar(modelo)
    print("  cargando el modelo (este tiempo no se cuenta)")
    ollama.generar(modelo, "Respondé ok.", num_predict=1, medir=False)


def correr_pregunta(
    ollama: Ollama,
    indice: Indice,
    item: dict,
    *,
    modelo: str,
    embedder: str,
    k: int,
    equipo: dict,
) -> dict:
    fila = _fila_base(equipo, modelo, embedder, k, item)
    try:
        vector = ollama.embed(embedder, [item["pregunta"]], keep_alive=0)[0]
        candidatos = indice.buscar(item["pregunta"], vector, k)
        enviados = candidatos[:k]
        pagina = item.get("pagina")
        fila["pagina_en_top3"] = _pagina_en(candidatos, pagina, 3)
        fila["pagina_en_topk"] = _pagina_en(enviados, pagina, k)
        prompt, etiquetados = armar_prompt(item["pregunta"], enviados)
        _calentar(ollama, modelo)
        print(f"  generando con {k} pasajes")
        gen = ollama.generar(modelo, prompt, num_predict=400, medir=True)
        ollama.descargar(modelo)
        prompt_tps = _tps(gen["n_prompt"], gen["prompt_eval_ns"])
        gen_tps = _tps(gen["n_gen"], gen["eval_ns"])
        ttft_ms = round(gen["prompt_eval_ns"] / 1e6, 1) if gen["prompt_eval_ns"] else None
        score = None
        if prompt_tps and gen_tps and ttft_ms:
            score = round(performance_score(prompt_tps, gen_tps, ttft_ms) or 0, 3)
        verificacion = verificar_citas(gen["texto"], etiquetados)
        verificadas = [c for c in verificacion["citas"] if c["ok"]]
        fila.update(
            {
                "n_prompt": gen["n_prompt"],
                "n_gen": gen["n_gen"],
                "prompt_tps": "" if prompt_tps is None else prompt_tps,
                "gen_tps": "" if gen_tps is None else gen_tps,
                "ttft_ms": "" if ttft_ms is None else ttft_ms,
                "ttft_cliente_s": "" if gen["ttft_cliente_s"] is None else gen["ttft_cliente_s"],
                "total_s": gen["total_s"],
                "performance_score": "" if score is None else score,
                "ram_pico_mb": gen["ram_pico_mb"],
                "citas_emitidas": len(verificacion["citas"]),
                "citas_verificadas": len(verificadas),
                "cita_en_top3": any(c["rank"] is not None and c["rank"] <= 3 for c in verificadas),
                "dijo_no_esta": dijo_que_no_esta(gen["texto"]),
                "error": "",
            }
        )
        fila["_texto"] = gen["texto"]
        fila["_verificacion"] = formatear_verificacion(verificacion)
    except Exception as exc:  # noqa: BLE001 - la corrida sigue y el informe muestra el fallo
        fila["error"] = str(exc)
        fila["_texto"] = ""
        fila["_verificacion"] = ""
        print(f"  error: {exc}")
    return fila


def imprimir_resultado(fila: dict) -> None:
    if fila.get("error"):
        print(f"Error: {fila['error']}")
        return
    print(fila.get("_texto", ""))
    print()
    print(fila.get("_verificacion", ""))
    print()
    print(
        f"k={fila['k']}  n_prompt={fila['n_prompt']}  n_gen={fila['n_gen']}  "
        f"prompt_tps={fila['prompt_tps']}  gen_tps={fila['gen_tps']}  "
        f"ttft_ms={fila['ttft_ms']}  ttft_cliente_s={fila['ttft_cliente_s']}  "
        f"total_s={fila['total_s']}  score={fila['performance_score']}  "
        f"citas={fila['citas_verificadas']}/{fila['citas_emitidas']}  "
        f"ram_mb={fila['ram_pico_mb']}"
    )
