"""Comandos: preguntar, comparar, lote, informe."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from rag16.fuente import PDF_NOMBRE, asegurar_pdf
from rag16.informe import escribir_informe, ruta_informe
from rag16.medir import anexar_fila, correr_pregunta, imprimir_resultado, ruta_csv
from rag16.ollama_cliente import Ollama
from rag16.hardware import describir_equipo
from rag16.recuperar import indexar

MODELO = "gemma3:4b"
EMBEDDER = "bge-m3"


def _exigir_modelos(ollama: Ollama, modelo: str, embedder: str) -> None:
    for nombre in (modelo, embedder):
        if not ollama.esta(nombre):
            raise SystemExit(f"Falta {nombre}. En esta máquina: ollama pull {nombre}")


def _indice(pdf: Path, modelo: str, embedder: str, gpu: bool):
    ollama = Ollama(gpu=gpu)
    _exigir_modelos(ollama, modelo, embedder)
    indice = indexar(pdf, ollama, embedder)
    equipo = describir_equipo(ollama.version(), gpu=gpu)
    return ollama, indice, equipo


def _item(pregunta: str, ident: str = "manual") -> dict:
    return {"id": ident, "pregunta": pregunta}


def cmd_preguntar(args: argparse.Namespace) -> int:
    pdf = Path(args.pdf)
    ollama, indice, equipo = _indice(pdf, args.modelo, args.embedder, args.gpu)
    fila = correr_pregunta(
        ollama,
        indice,
        _item(args.pregunta),
        modelo=args.modelo,
        embedder=args.embedder,
        k=args.k,
        equipo=equipo,
    )
    imprimir_resultado(fila)
    return 1 if fila.get("error") else 0


def cmd_comparar(args: argparse.Namespace, item: dict | None = None, contexto=None) -> int:
    pdf = Path(args.pdf)
    if contexto is None:
        contexto = _indice(pdf, args.modelo, args.embedder, args.gpu)
    ollama, indice, equipo = contexto
    item = item or _item(args.pregunta)
    print(f"\n== {item.get('id', '')}: {item['pregunta']}")
    fallo = False
    for k in (3, 10):
        fila = correr_pregunta(
            ollama,
            indice,
            item,
            modelo=args.modelo,
            embedder=args.embedder,
            k=k,
            equipo=equipo,
        )
        imprimir_resultado(fila)
        anexar_fila(ruta_csv(args.gpu), fila)
        fallo = fallo or bool(fila.get("error"))
    return 1 if fallo else 0


def cmd_lote(args: argparse.Namespace) -> int:
    data = json.loads(Path(args.preguntas).read_text(encoding="utf-8"))
    pdf = Path(data["pdf"])
    if pdf.name == PDF_NOMBRE:
        pdf = asegurar_pdf()
    if not pdf.exists():
        raise SystemExit(f"No está el PDF {pdf}")
    ruta = ruta_csv(args.gpu)
    if ruta.exists():
        ruta.unlink()
    contexto = _indice(pdf, args.modelo, args.embedder, args.gpu)
    ns = argparse.Namespace(
        pdf=str(pdf),
        modelo=args.modelo,
        embedder=args.embedder,
        pregunta="",
        gpu=args.gpu,
    )
    fallo = 0
    for item in data["preguntas"]:
        fallo = max(fallo, cmd_comparar(ns, item=item, contexto=contexto))
    print(f"\nCSV: {ruta.resolve()}")
    return fallo


def cmd_informe(args: argparse.Namespace) -> int:
    origen = Path(args.csv) if args.csv else ruta_csv(args.gpu)
    if not origen.exists():
        raise SystemExit(f"No está {origen}. Corré antes: python -m rag16 lote preguntas.json")
    destino = Path(args.salida) if args.salida else ruta_informe(args.gpu)
    escribir_informe(origen, destino)
    print(destino.resolve())
    return 0


def main(argv: list[str] | None = None) -> int:
    comun = argparse.ArgumentParser(add_help=False)
    comun.add_argument("--modelo", default=MODELO)
    comun.add_argument("--embedder", default=EMBEDDER)
    comun.add_argument("--gpu", action="store_true", help="corre el modelo en la GPU")

    parser = argparse.ArgumentParser(prog="rag16")
    sub = parser.add_subparsers(dest="cmd", required=True)

    preguntar = sub.add_parser("preguntar", parents=[comun])
    preguntar.add_argument("pdf")
    preguntar.add_argument("pregunta")
    preguntar.add_argument("--k", type=int, default=3)
    preguntar.set_defaults(func=cmd_preguntar)

    comparar = sub.add_parser("comparar", parents=[comun])
    comparar.add_argument("pdf")
    comparar.add_argument("pregunta")
    comparar.set_defaults(func=cmd_comparar)

    lote = sub.add_parser("lote", parents=[comun])
    lote.add_argument("preguntas")
    lote.set_defaults(func=cmd_lote)

    informe = sub.add_parser("informe", parents=[comun])
    informe.add_argument("csv", nargs="?")
    informe.add_argument("--salida")
    informe.set_defaults(func=cmd_informe)

    args = parser.parse_args(argv)
    return args.func(args)
