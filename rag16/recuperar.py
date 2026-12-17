"""Búsqueda híbrida: BM25 en español más embeddings, con caché en disco."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from rag16.bm25 import BM25, tokenizar
from rag16.ollama_cliente import Ollama
from rag16.pdf_texto import extraer_paginas, fragmentar, tiene_texto

_RRF_K = 60
_SOLAPE = 0.85


def _coseno(a: list[float], b: list[float]) -> float:
    dot = norma_a = norma_b = 0.0
    for x, y in zip(a, b):
        dot += x * y
        norma_a += x * x
        norma_b += y * y
    if norma_a == 0 or norma_b == 0:
        return 0.0
    return dot / ((norma_a ** 0.5) * (norma_b ** 0.5))


def _ranks(puntajes: list[float]) -> list[int]:
    orden = sorted(range(len(puntajes)), key=lambda i: puntajes[i], reverse=True)
    rango = [0] * len(puntajes)
    for puesto, indice in enumerate(orden, start=1):
        rango[indice] = puesto
    return rango


def _jaccard(a: set[str], b: set[str]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


class Indice:
    def __init__(self, fragmentos: list[dict], vectores: list[list[float]]):
        self.fragmentos = fragmentos
        self.vectores = vectores
        self.bm25 = BM25([frag["texto"] for frag in fragmentos])

    def buscar(self, consulta: str, vector: list[float], k: int) -> list[dict]:
        if not self.fragmentos:
            return []
        lexical = self.bm25.puntajes(consulta)
        denso = [_coseno(vector, vec) for vec in self.vectores]
        rango_lex = _ranks(lexical)
        rango_den = _ranks(denso)
        combinado = [
            1 / (_RRF_K + rango_lex[i]) + 1 / (_RRF_K + rango_den[i])
            for i in range(len(self.fragmentos))
        ]
        orden = sorted(range(len(combinado)), key=lambda i: combinado[i], reverse=True)
        elegidos = []
        vistos: list[set[str]] = []
        cupo = max(k, 10)
        for indice in orden:
            tokens = set(tokenizar(self.fragmentos[indice]["texto"]))
            if any(_jaccard(tokens, previo) > _SOLAPE for previo in vistos):
                continue
            vistos.append(tokens)
            copia = dict(self.fragmentos[indice])
            copia["rank"] = len(elegidos) + 1
            elegidos.append(copia)
            if len(elegidos) >= cupo:
                break
        return elegidos


def _clave(path: Path, embedder: str, tokens: int) -> str:
    digest = hashlib.sha256(path.read_bytes()).hexdigest()[:16]
    return f"{digest}-{embedder.replace('/', '-')}-t{tokens}"


def indexar(path: Path, ollama: Ollama, embedder: str, tokens: int = 256) -> Indice:
    paginas = extraer_paginas(path)
    if not tiene_texto(paginas):
        raise SystemExit(
            f"El PDF {path.name} no tiene texto seleccionable. "
            "Este prototipo no hace OCR."
        )
    fragmentos = fragmentar(paginas, path.name, tokens=tokens)
    cache = Path.cwd() / "cache" / f"{_clave(path, embedder, tokens)}.json"
    if cache.exists():
        data = json.loads(cache.read_text(encoding="utf-8"))
        if data.get("n") == len(fragmentos) and data.get("embedder") == embedder:
            print(f"Índice en caché: {len(fragmentos)} fragmentos.")
            return Indice(fragmentos, data["vectores"])

    print(f"Indexando {len(fragmentos)} fragmentos con {embedder} (CPU).")
    vectores: list[list[float]] = []
    paso = 8
    for inicio in range(0, len(fragmentos), paso):
        bloque = fragmentos[inicio : inicio + paso]
        print(f"  embeddings {inicio + 1}-{inicio + len(bloque)} de {len(fragmentos)}")
        es_ultimo = inicio + paso >= len(fragmentos)
        vectores.extend(
            ollama.embed(
                embedder,
                [frag["texto"] for frag in bloque],
                keep_alive=0 if es_ultimo else "10m",
            )
        )
    cache.parent.mkdir(parents=True, exist_ok=True)
    cache.write_text(
        json.dumps({"embedder": embedder, "n": len(fragmentos), "vectores": vectores}),
        encoding="utf-8",
    )
    return Indice(fragmentos, vectores)
