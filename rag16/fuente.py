"""Documento público de la corrida y su verificación."""

from __future__ import annotations

import hashlib
import urllib.request
from pathlib import Path

PDF_URL = "https://www.argentina.gob.ar/sites/default/files/guia_ai-final-2025.pdf"
PDF_SHA256 = "9640981d6563cfc6db1ad13b904a0e1a1cc33c31187032a72ef2cf49d19b49f4"
PDF_NOMBRE = "guia-aaip-ia-responsable.pdf"
PAGINA_FUENTE = "https://www.argentina.gob.ar/aaip/documentos-de-inteligencia-artificial"

TITULO = (
    "Guía para entidades públicas y privadas en materia de Transparencia "
    "y Protección de Datos Personales para una Inteligencia Artificial responsable"
)


def ruta_pdf(base: Path | None = None) -> Path:
    raiz = base or Path.cwd()
    return raiz / "datos" / PDF_NOMBRE


def sha256_archivo(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for bloque in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(bloque)
    return digest.hexdigest()


def asegurar_pdf(base: Path | None = None) -> Path:
    """Devuelve el PDF local. Lo descarga si falta y rechaza un archivo distinto."""
    destino = ruta_pdf(base)
    destino.parent.mkdir(parents=True, exist_ok=True)
    if not destino.exists():
        print(f"Descargando {PDF_URL}")
        urllib.request.urlretrieve(PDF_URL, destino)
    digest = sha256_archivo(destino)
    if digest != PDF_SHA256:
        raise SystemExit(
            f"El PDF en {destino} no coincide con la guía fijada.\n"
            f"Esperado {PDF_SHA256}\n"
            f"Obtenido {digest}"
        )
    return destino
