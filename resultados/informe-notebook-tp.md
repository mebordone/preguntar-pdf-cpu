# Informe: preguntar a un PDF en CPU (notebook-tp)

Matías Bordone Carranza. Medición con Ollama en CPU.
No es un producto. El puntaje usa la fórmula de LocalScore sobre el prompt de la pregunta, no sobre las nueve pruebas sintéticas de LocalScore.

Corpus: Guía para entidades públicas y privadas en materia de Transparencia y Protección de Datos Personales para una Inteligencia Artificial responsable.
Fuente: https://www.argentina.gob.ar/aaip/documentos-de-inteligencia-artificial.

Marco de medición: el paper CACIC 2026 (3.783 corridas de LocalScore) y el mismo puntaje,
calculado acá sobre el prompt real de la pregunta y no sobre las nueve pruebas sintéticas de LocalScore.
Paper: https://sedici.unlp.edu.ar/handle/10915/201364
LocalScore: https://www.localscore.ai/
Código del análisis: https://github.com/mebordone/localscore-analisis

Un ✓ de cita significa que la frase está en el pasaje enviado, no que la respuesta sea correcta.
La guía no recomienda un modelo para una notebook de 16 GB. Esa pregunta tiene que abstenerse.

## Equipo

- CPU: Intel(R) Core(TM) i5-10210U CPU @ 1.60GHz (x86_64)
- RAM: 15.4 GB. Perfil H2 con acelerador forzado a CPU.
- GPU detectada y no usada: ninguna
- Kernel: 6.8.0-149-generic
- Runtime: ollama 0.40.21
- Modelo: gemma3:4b. Embeddings: bge-m3.

`performance_score = 10 * cbrt(prompt_tps * gen_tps * 1000 / ttft_ms)`.
`ttft_ms` es el prefill que reporta Ollama. `ttft_cliente_s` es el reloj hasta la primera palabra, sin la carga del modelo.

## Corridas

| k | n_prompt | n_gen | prompt_tps | gen_tps | ttft_ms | ttft_cliente_s | total_s | score | citas_ok | citas | cita_en_top3 | pagina_en_top3 | ram_mb | no_esta | error |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 3 | 1147 | 19 | 22.663 | 4.557 | 50611.3 | 50.694 | 54.872 | 12.684 | 1 | 1 | si | si | 3853.5 | no |  |
| 10 | 3545 | 50 | 23.131 | 5.511 | 153260.1 | 153.361 | 162.453 | 9.404 | 0 | 0 | no | si | 3897.6 | no |  |
| 3 | 1060 | 26 | 29.309 | 6.161 | 36165.8 | 36.222 | 40.449 | 17.092 | 1 | 1 | si | si | 3844.5 | no |  |
| 10 | 3900 | 61 | 25.001 | 4.014 | 155995.2 | 156.085 | 171.306 | 8.633 | 1 | 1 | si | si | 3898.0 | no |  |
| 3 | 1005 | 18 | 22.699 | 4.666 | 44275.9 | 44.339 | 48.227 | 13.374 | 1 | 1 | si | si | 3834.5 | no |  |
| 10 | 3037 | 17 | 21.901 | 4.197 | 138667.9 | 138.76 | 142.831 | 8.719 | 0 | 0 | no | si | 3899.6 | no |  |
| 3 | 1008 | 61 | 22.618 | 4.297 | 44566.3 | 44.629 | 58.832 | 12.968 | 1 | 1 | si | si | 3834.2 | no |  |
| 10 | 3194 | 63 | 21.947 | 4.069 | 145533.9 | 145.633 | 161.139 | 8.498 | 0 | 0 | no | si | 3900.1 | no |  |
| 3 | 1052 | 48 | 22.82 | 4.385 | 46099.9 | 46.164 | 57.119 | 12.948 | 1 | 1 | si |  | 3842.5 | no |  |
| 10 | 3119 | 107 | 22.029 | 4.113 | 141588.4 | 141.691 | 167.75 | 8.617 | 0 | 0 | no |  | 3899.6 | no |  |

## Preguntas

- cita: ¿En qué lugar y fecha dice la guía que debe citarse este documento?
- unesco: Según la guía, ¿cómo define la UNESCO a las tecnologías de inteligencia artificial?
- sensores: Según la guía, ¿qué hacen los sensores en un sistema de inteligencia artificial?
- no-inferencia: ¿Qué derecho de no inferencia y revisión humana describe la guía en el proyecto de ley de la AAIP?
- modelo-16gb: ¿Qué modelo de lenguaje recomienda la guía para una notebook de 16 GB de RAM sin placa de video?

## Comparación con el escritorio (mebordone-PC)

Misma configuración: `gemma3:4b`, `bge-m3`, CPU forzada, mismas preguntas. El escritorio es Ryzen 9 5900X, 31.2 GB (H3), Ollama 0.35.0. Esta notebook es i5-10210U, 15.4 GB (H2), Ollama 0.40.21. CSV de referencia: `corridas-mebordone-PC.csv`.

### Rendimiento (medias)

| | k=3 PC | k=3 NB | k=10 PC | k=10 NB |
| --- | --- | --- | --- | --- |
| prompt_tps | 122 | 24 | 116 | 23 |
| gen_tps | 11.0 | 4.8 | 10.8 | 4.4 |
| total_s | 14 | 52 | 34 | 161 |
| score | 54 | 14 | 35 | 9 |

En promedio el escritorio es ~5× en prefill (`prompt_tps` / `ttft`), ~2.4× en generación y ~4× en `performance_score`. El tiempo total de esta notebook es ~4.5× el del escritorio. La RAM pico del proceso del modelo es casi igual en ambas (~3.85–3.90 GB). Sin errores de OOM.

### Calidad RAG

- `pagina_en_top3`: 8/8 en las dos máquinas.
- Citas verificadas: escritorio 7/8; notebook 6/6 (en k=10 a veces no emitió cita).
- Pregunta `modelo-16gb` (debería abstenerse): en el escritorio solo con k=10 (`dijo_no_esta=si`); en esta notebook no se abstuvo ni con k=3 ni con k=10.
