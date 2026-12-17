"""Texto del PDF, partido en fragmentos con archivo y página."""

from __future__ import annotations

from pathlib import Path

from pypdf import PdfReader


def estimar_tokens(texto: str) -> int:
    """El español ronda 1,3 tokens por palabra. El CSV usa el conteo real de Ollama."""
    palabras = len(texto.split())
    return max(1, int(palabras * 1.3)) if palabras else 0


def extraer_paginas(path: Path) -> list[dict]:
    reader = PdfReader(str(path))
    paginas = []
    for numero, pagina in enumerate(reader.pages, start=1):
        paginas.append({"pagina": numero, "texto": pagina.extract_text() or ""})
    return paginas


def tiene_texto(paginas: list[dict]) -> bool:
    return any(pagina["texto"].strip() for pagina in paginas)


def fragmentar(
    paginas: list[dict],
    archivo: str,
    tokens: int = 256,
    solape_palabras: int = 30,
) -> list[dict]:
    palabras: list[tuple[str, int]] = []
    for pagina in paginas:
        for palabra in pagina["texto"].split():
            palabras.append((palabra, pagina["pagina"]))
    if not palabras:
        return []

    fragmentos = []
    inicio = 0
    while inicio < len(palabras):
        fin = inicio + 1
        while fin < len(palabras):
            texto = " ".join(palabra for palabra, _ in palabras[inicio:fin])
            if estimar_tokens(texto) >= tokens:
                break
            fin += 1
        bloque = palabras[inicio:fin]
        texto = " ".join(palabra for palabra, _ in bloque).strip()
        if texto:
            fragmentos.append(
                {
                    "archivo": archivo,
                    "pagina": bloque[0][1],
                    "pagina_fin": bloque[-1][1],
                    "texto": texto,
                }
            )
        if fin >= len(palabras):
            break
        inicio = inicio + max(1, len(bloque) - solape_palabras)
    for indice, fragmento in enumerate(fragmentos):
        fragmento["id"] = indice
    return fragmentos
