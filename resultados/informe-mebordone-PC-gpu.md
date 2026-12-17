# Informe: preguntar a un PDF en CPU (mebordone-PC)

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

- CPU: AMD Ryzen 9 5900X 12-Core Processor (x86_64)
- RAM: 31.2 GB. Perfil H6 con la GPU.
- GPU usada: NVIDIA GeForce RTX 3090
- Kernel: 6.8.0-149-generic
- Runtime: ollama 0.35.0
- Modelo: gemma3:4b. Embeddings: bge-m3.

Este equipo tiene 24 GB o más. No es una notebook de 16 GB: los tiempos no se comparan como si lo fueran.

`performance_score = 10 * cbrt(prompt_tps * gen_tps * 1000 / ttft_ms)`.
`ttft_ms` es el prefill que reporta Ollama. `ttft_cliente_s` es el reloj hasta la primera palabra, sin la carga del modelo.

## Corridas

| k | n_prompt | n_gen | prompt_tps | gen_tps | ttft_ms | ttft_cliente_s | total_s | score | citas_ok | citas | cita_en_top3 | pagina_en_top3 | ram_mb | no_esta | error |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 3 | 1147 | 57 | 5106.584 | 175.053 | 224.6 | 0.328 | 0.659 | 1584.76 | 1 | 1 | si | si | 1351.2 | no |  |
| 10 | 3545 | 41 | 7558.49 | 166.869 | 469.0 | 0.569 | 0.828 | 1390.633 | 1 | 1 | si | si | 1263.3 | no |  |
| 3 | 1060 | 26 | 5097.919 | 180.443 | 207.9 | 0.283 | 0.433 | 1641.696 | 1 | 1 | si | si | 1028.6 | no |  |
| 10 | 3900 | 61 | 7572.345 | 174.563 | 515.0 | 0.618 | 0.978 | 1369.173 | 1 | 1 | si | si | 1253.9 | no |  |
| 3 | 1005 | 18 | 6195.94 | 184.703 | 162.2 | 0.254 | 0.355 | 1917.977 | 1 | 1 | si | si | 1082.6 | no |  |
| 10 | 3037 | 16 | 7397.502 | 180.105 | 410.5 | 0.501 | 0.601 | 1480.582 | 0 | 0 | no | si | 1263.4 | no |  |
| 3 | 1008 | 61 | 5989.056 | 177.772 | 168.3 | 0.245 | 0.597 | 1849.464 | 1 | 1 | si | si | 1199.4 | no |  |
| 10 | 3194 | 69 | 6988.524 | 173.409 | 457.0 | 0.549 | 0.959 | 1384.141 | 0 | 0 | no | si | 1263.1 | no |  |
| 3 | 1052 | 48 | 5065.461 | 176.827 | 207.7 | 0.283 | 0.583 | 1627.71 | 1 | 1 | si |  | 1207.6 | no |  |
| 10 | 3119 | 7 | 6671.572 | 170.923 | 467.5 | 0.558 | 0.609 | 1346.116 | 0 | 0 | no |  | 1264.5 | si |  |

## Preguntas

- cita: ¿En qué lugar y fecha dice la guía que debe citarse este documento?
- unesco: Según la guía, ¿cómo define la UNESCO a las tecnologías de inteligencia artificial?
- sensores: Según la guía, ¿qué hacen los sensores en un sistema de inteligencia artificial?
- no-inferencia: ¿Qué derecho de no inferencia y revisión humana describe la guía en el proyecto de ley de la AAIP?
- modelo-16gb: ¿Qué modelo de lenguaje recomienda la guía para una notebook de 16 GB de RAM sin placa de video?
