# Preguntar a un PDF en CPU

A small harness to test retrieval and question answering with small language models on CPU. The same question is run with 3 passages and with 10. Each row records tokens, time to the first token, tokens per second, and whether the quoted sentence is really in the passage that was sent.

Arnés para probar ideas de recuperación y de respuesta con modelos chicos, en CPU. La prueba concreta hace la misma pregunta dos veces: con 3 pasajes y con 10. Cada fila guarda los tokens, el tiempo hasta la primera palabra, los tokens por segundo y si la frase citada está en el pasaje enviado.

No es un producto. Tampoco es un [LocalScore](https://www.localscore.ai/) para publicar en esa base. El puntaje usa la misma fórmula, aplicada al prompt de la pregunta y no al promedio de las nueve pruebas sintéticas de LocalScore. El marco de medición viene del paper CACIC 2026, armado con 3.783 corridas de LocalScore. Actas: [SEDICI](https://sedici.unlp.edu.ar/handle/10915/201364) (pp. 289-293). Código de ese análisis: [localscore-analisis](https://github.com/mebordone/localscore-analisis).

## Qué se prueba

El corpus es la guía de la AAIP, *Transparencia y Protección de Datos Personales para una Inteligencia Artificial responsable* (62 páginas), publicada en [argentina.gob.ar](https://www.argentina.gob.ar/aaip/documentos-de-inteligencia-artificial). El programa la descarga y comprueba el sha256.

Cinco preguntas están en `preguntas.json`. Cuatro tienen una página esperada. La quinta no tiene respuesta en la guía: no recomienda un modelo para una notebook de 16 GB sin GPU. Con pocos pasajes el modelo puede citar una frase que sí está en el PDF y que no contesta la pregunta. Un ✓ solo dice que la frase está en el pasaje enviado.

La búsqueda es híbrida: BM25 con análisis para español, más embeddings. Toda corrida fuerza CPU (`num_gpu: 0`), aunque la máquina tenga GPU. `num_ctx` es 4096 en las dos condiciones. La generación corta a 400 tokens. Entre una condición y la otra se descarga el modelo, para no reutilizar el prompt. El tiempo de carga no entra en el reloj.

El perfil de hardware del CSV sigue los cortes del paper para CPU: H0 por debajo de 4 GB, H1 por debajo de 8, H2 por debajo de 16, H3 de 16 GB en adelante.

## Qué mide cada fila

- `n_prompt`, `n_gen`: tokens de consumo y de generación
- `prompt_tps`, `gen_tps`: tokens por segundo de prefill y de generación
- `ttft_ms`: prefill hasta el primer token, según Ollama
- `ttft_cliente_s`: reloj hasta la primera palabra visible, sin contar la carga del modelo
- `performance_score`: `10 * cbrt(prompt_tps * gen_tps * 1000 / ttft_ms)`
- citas verificadas sobre citas emitidas, si el pasaje citado estaba entre los 3 mejores, y si la página esperada entró en esos 3
- RAM pico del proceso que tiene el modelo

Hay tres corridas en `resultados/`: un escritorio Ryzen 9 con la GPU apagada, la misma máquina con la RTX 3090 (`*-gpu`), y una notebook i5-10210U con 15.4 GB de RAM (`*-notebook-tp`).

## Instalación

Python 3.10 o mayor, y [Ollama](https://ollama.com/).

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
ollama pull gemma3:4b
ollama pull bge-m3
```

`gemma3:4b` es el generador de las corridas que se comparan entre máquinas. Si `bge-m3` no está, se puede pasar `--embedder nomic-embed-text`. Alcanza para probar el flujo y es débil para español. El informe dice cuál se usó.

## Pruebas

No hace falta Ollama ni el PDF.

```bash
python -m unittest discover -s pruebas -v
```

## Corrida

La primera vez hace falta internet: baja el PDF y, si todavía no están, los modelos. Después puede correr sin red.

```bash
python -m rag16 lote preguntas.json
python -m rag16 informe
```

Sin `--gpu` la corrida queda en CPU. Con `--gpu` el modelo va a la placa y los archivos se llaman `corridas-<hostname>-gpu.csv` e `informe-<hostname>-gpu.md`.

```bash
python -m rag16 lote preguntas.json --gpu
python -m rag16 informe --gpu
```

El comando sin `--gpu` escribe `corridas-<hostname>.csv` e `informe-<hostname>.md` en la raíz. Otra computadora genera otros nombres y no pisa los archivos ajenos.

Una pregunta suelta:

```bash
python -m rag16 preguntar datos/guia-aaip-ia-responsable.pdf "¿En qué lugar y fecha dice la guía que debe citarse este documento?"
python -m rag16 comparar datos/guia-aaip-ia-responsable.pdf "¿En qué lugar y fecha dice la guía que debe citarse este documento?"
```

## Sumar una corrida

Copiá los dos archivos a `resultados/` y subilos. El nombre lleva el equipo, así que no pisa las corridas que ya están.

```bash
cp corridas-<hostname>.csv informe-<hostname>.md resultados/
```

## Límites

El indexado con `bge-m3` en CPU tarda la primera vez. Queda en `cache/` y no se versiona. Si el PDF no tiene texto seleccionable, el programa avisa y no hace OCR. Si la RAM no alcanza, la fila guarda el error. No se reintenta con GPU.

## Documentos

- [docs/apps-locales.md](docs/apps-locales.md): relevamiento de aplicaciones locales de chat con documentos, al 10 de diciembre de 2026, con resumen en inglés al inicio. / Survey of local apps for chatting with documents, as of 10 Dec 2026, with an English summary at the top.

## Licencia / License

El código es MIT (`LICENSE`). Los documentos de `docs/` son CC BY 4.0 (`docs/LICENSE-CC-BY-4.0.txt`). / The code is MIT (`LICENSE`). The documents in `docs/` are CC BY 4.0 (`docs/LICENSE-CC-BY-4.0.txt`).
