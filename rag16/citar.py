"""Verificación de citas: la frase está en el pasaje, no que la respuesta sea correcta."""

from __future__ import annotations

import re
import unicodedata

_COMILLAS = re.compile(r"[«“\"](.+?)[»”\"]", re.DOTALL)
_PASAJE = re.compile(r"pasaje\s*(\d+)", re.IGNORECASE)


def normalizar(texto: str) -> str:
    texto = unicodedata.normalize("NFKC", texto)
    texto = texto.replace("\u00ad", "")
    texto = texto.lower()
    texto = re.sub(r"-\s*\n\s*", "", texto)
    texto = re.sub(r"\s+", " ", texto)
    return texto.strip()


def _palabras(texto: str) -> int:
    return len(normalizar(texto).split())


def extraer_citas(respuesta: str) -> list[dict]:
    """Citas de al menos 5 palabras. El número de pasaje es el que declara el modelo."""
    citas = []
    for match in _COMILLAS.finditer(respuesta):
        frase = match.group(1).strip()
        if _palabras(frase) < 5:
            continue
        ventana = respuesta[match.end() : match.end() + 40]
        numero = _PASAJE.search(ventana)
        citas.append(
            {
                "frase": frase,
                "pasaje_declarado": int(numero.group(1)) if numero else None,
            }
        )
    return citas


def _contiene(frase: str, texto: str) -> bool:
    return normalizar(frase) in normalizar(texto)


def verificar_citas(respuesta: str, pasajes: list[dict]) -> dict:
    """
    pasajes: n, archivo, pagina, texto, rank.
    Una cita vale si la frase completa aparece en algún pasaje enviado.
    """
    citas = extraer_citas(respuesta)
    if not citas:
        return {"citas": [], "resumen": "sin citas verificables"}

    por_numero = {p["n"]: p for p in pasajes}
    resultado = []
    for cita in citas:
        declarado = por_numero.get(cita["pasaje_declarado"])
        elegido = None
        if declarado and _contiene(cita["frase"], declarado["texto"]):
            elegido = declarado
        else:
            for pasaje in pasajes:
                if _contiene(cita["frase"], pasaje["texto"]):
                    elegido = pasaje
                    break
        if elegido:
            resultado.append(
                {
                    "ok": True,
                    "frase": cita["frase"],
                    "archivo": elegido["archivo"],
                    "pagina": elegido["pagina"],
                    "pasaje": elegido["n"],
                    "rank": elegido["rank"],
                }
            )
        else:
            resultado.append(
                {
                    "ok": False,
                    "frase": cita["frase"],
                    "archivo": None,
                    "pagina": None,
                    "pasaje": cita["pasaje_declarado"],
                    "rank": None,
                }
            )
    return {"citas": resultado, "resumen": None}


def formatear_verificacion(verificacion: dict) -> str:
    if verificacion["resumen"]:
        return verificacion["resumen"]
    lineas = []
    for cita in verificacion["citas"]:
        if cita["ok"]:
            lineas.append(
                f"✓ {cita['archivo']}, p. {cita['pagina']} (pasaje {cita['pasaje']}): \"{cita['frase']}\""
            )
        else:
            lineas.append(f"✗ \"{cita['frase']}\"")
    return "\n".join(lineas)


def dijo_que_no_esta(respuesta: str) -> bool:
    return "no está en tus documentos" in normalizar(respuesta)
