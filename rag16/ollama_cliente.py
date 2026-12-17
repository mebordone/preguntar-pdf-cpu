"""Cliente HTTP de Ollama. Sin el paquete pip: la laptop solo necesita el servidor."""

from __future__ import annotations

import json
import threading
import time
import urllib.error
import urllib.request

import psutil


class ErrorOllama(RuntimeError):
    pass


def _post(url: str, payload: dict, timeout: int) -> urllib.request.addinfourl:
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json"},
    )
    try:
        return urllib.request.urlopen(req, timeout=timeout)
    except urllib.error.HTTPError as exc:
        detalle = exc.read().decode("utf-8", errors="replace")
        raise ErrorOllama(f"Ollama respondió {exc.code}: {detalle}") from exc
    except urllib.error.URLError as exc:
        raise ErrorOllama(
            "No hay un Ollama en 127.0.0.1:11434. Revisá que el servicio esté activo."
        ) from exc


def _ram_ollama() -> int:
    """El servidor `ollama` es chico. Los pesos están en `llama-server` de Ollama."""
    total = 0
    for proc in psutil.process_iter(["name", "cmdline", "memory_info"]):
        try:
            nombre = (proc.info["name"] or "").lower()
            comando = " ".join(proc.info["cmdline"] or []).lower()
            memoria = proc.info["memory_info"]
            if memoria and ("ollama" in nombre or "/ollama/" in comando or "ollama" in comando):
                total += memoria.rss
        except (psutil.Error, KeyError):
            continue
    return total


class MedidorRam:
    def __init__(self) -> None:
        self.pico = 0
        self._freno = threading.Event()
        self._hilo = threading.Thread(target=self._loop, daemon=True)

    def __enter__(self) -> "MedidorRam":
        self.pico = _ram_ollama()
        self._hilo.start()
        return self

    def __exit__(self, *_args) -> None:
        self._freno.set()
        self._hilo.join(timeout=2)

    def _loop(self) -> None:
        while not self._freno.is_set():
            self.pico = max(self.pico, _ram_ollama())
            self._freno.wait(0.4)

    @property
    def pico_mb(self) -> float:
        return round(self.pico / (1024 * 1024), 1)


# 0 deja todas las capas en CPU. Un número alto las sube todas a la GPU.
NUM_GPU_CPU = 0
NUM_GPU_TODAS = 999


class Ollama:
    def __init__(self, host: str = "http://127.0.0.1:11434", gpu: bool = False):
        self.host = host.rstrip("/")
        self.num_gpu = NUM_GPU_TODAS if gpu else NUM_GPU_CPU

    def version(self) -> str:
        try:
            with urllib.request.urlopen(f"{self.host}/api/version", timeout=10) as resp:
                return json.load(resp).get("version", "")
        except urllib.error.URLError as exc:
            raise ErrorOllama(
                "No hay un Ollama en 127.0.0.1:11434. Revisá que el servicio esté activo."
            ) from exc

    def modelos(self) -> list[str]:
        with urllib.request.urlopen(f"{self.host}/api/tags", timeout=20) as resp:
            data = json.load(resp)
        return [item.get("name", "") for item in data.get("models", [])]

    def esta(self, pedido: str) -> bool:
        def norm(nombre: str) -> str:
            return nombre if ":" in nombre else f"{nombre}:latest"

        objetivo = norm(pedido)
        return any(norm(nombre) == objetivo or nombre == pedido for nombre in self.modelos())

    def embed(self, modelo: str, textos: list[str], keep_alive: str | int = "10m") -> list[list[float]]:
        payload = {
            "model": modelo,
            "input": textos,
            "truncate": True,
            "keep_alive": keep_alive,
            "options": {"num_gpu": 0},
        }
        with _post(f"{self.host}/api/embed", payload, timeout=600) as resp:
            data = json.load(resp)
        vectores = data.get("embeddings")
        if not vectores:
            raise ErrorOllama(f"Ollama no devolvió embeddings de {modelo}.")
        return vectores

    def descargar(self, modelo: str) -> None:
        """Genera un token y descarga el modelo, para no reutilizar el prompt anterior."""
        payload = {
            "model": modelo,
            "prompt": "ok",
            "stream": False,
            "keep_alive": 0,
            "options": {"num_predict": 1, "num_gpu": self.num_gpu, "num_ctx": 512},
        }
        with _post(f"{self.host}/api/generate", payload, timeout=180) as resp:
            resp.read()

    def generar(
        self,
        modelo: str,
        prompt: str,
        *,
        num_predict: int,
        medir: bool,
    ) -> dict:
        payload = {
            "model": modelo,
            "prompt": prompt,
            "stream": True,
            "think": False,
            "keep_alive": "10m",
            "options": {
                "temperature": 0.1,
                "num_ctx": 4096,
                "num_gpu": self.num_gpu,
                "num_predict": num_predict,
            },
        }
        inicio = time.perf_counter()
        ttft = None
        partes: list[str] = []
        stats: dict = {}
        medidor = MedidorRam() if medir else None
        if medidor:
            medidor.__enter__()
        try:
            with _post(f"{self.host}/api/generate", payload, timeout=900) as resp:
                for cruda in resp:
                    if not cruda.strip():
                        continue
                    evento = json.loads(cruda.decode("utf-8"))
                    trozo = evento.get("response") or ""
                    if trozo and ttft is None:
                        ttft = time.perf_counter() - inicio
                    if trozo:
                        partes.append(trozo)
                    if evento.get("done"):
                        stats = evento
        finally:
            if medidor:
                medidor.__exit__()
        total = time.perf_counter() - inicio
        return {
            "texto": "".join(partes).strip(),
            "n_prompt": int(stats.get("prompt_eval_count") or 0),
            "n_gen": int(stats.get("eval_count") or 0),
            "prompt_eval_ns": int(stats.get("prompt_eval_duration") or 0),
            "eval_ns": int(stats.get("eval_duration") or 0),
            "ttft_cliente_s": round(ttft, 3) if ttft is not None else None,
            "total_s": round(total, 3),
            "ram_pico_mb": medidor.pico_mb if medidor else None,
        }
