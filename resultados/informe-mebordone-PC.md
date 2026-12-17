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
- RAM: 31.2 GB. Perfil H3 con acelerador forzado a CPU.
- GPU detectada y no usada: NVIDIA GeForce RTX 3090
- Kernel: 6.8.0-149-generic
- Runtime: ollama 0.35.0
- Modelo: gemma3:4b. Embeddings: bge-m3.

Este equipo tiene 24 GB o más. No es una notebook de 16 GB: los tiempos no se comparan como si lo fueran.

`performance_score = 10 * cbrt(prompt_tps * gen_tps * 1000 / ttft_ms)`.
`ttft_ms` es el prefill que reporta Ollama. `ttft_cliente_s` es el reloj hasta la primera palabra, sin la carga del modelo.

## Corridas

| k | n_prompt | n_gen | prompt_tps | gen_tps | ttft_ms | ttft_cliente_s | total_s | score | citas_ok | citas | cita_en_top3 | pagina_en_top3 | ram_mb | no_esta | error |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 3 | 1147 | 57 | 121.196 | 10.962 | 9464.0 | 9.557 | 14.762 | 51.972 | 1 | 1 | si | si | 3865.4 | no |  |
| 10 | 3545 | 41 | 117.697 | 10.825 | 30119.8 | 30.226 | 34.056 | 34.843 | 1 | 1 | si | si | 3912.7 | no |  |
| 3 | 1060 | 82 | 116.597 | 10.72 | 9091.2 | 9.196 | 16.851 | 51.612 | 0 | 1 | no | si | 3855.2 | no |  |
| 10 | 3900 | 61 | 113.814 | 10.34 | 34266.4 | 34.374 | 40.285 | 32.505 | 1 | 1 | si | si | 3911.8 | no |  |
| 3 | 1005 | 18 | 124.659 | 11.434 | 8062.0 | 8.147 | 9.752 | 56.125 | 1 | 1 | si | si | 3846.3 | no |  |
| 10 | 3037 | 36 | 117.964 | 9.848 | 25745.2 | 25.841 | 29.51 | 35.601 | 0 | 0 | no | si | 3911.9 | no |  |
| 3 | 1008 | 61 | 122.59 | 10.523 | 8222.5 | 8.308 | 14.109 | 53.934 | 1 | 1 | si | si | 3845.1 | no |  |
| 10 | 3194 | 99 | 114.201 | 10.189 | 27968.2 | 28.066 | 37.846 | 34.651 | 1 | 1 | no | si | 3910.8 | no |  |
| 3 | 1052 | 48 | 124.416 | 11.268 | 8455.5 | 8.539 | 12.804 | 54.937 | 1 | 1 | si |  | 3852.5 | no |  |
| 10 | 3119 | 7 | 118.692 | 12.667 | 26278.2 | 26.374 | 26.94 | 38.533 | 0 | 0 | no |  | 3909.1 | si |  |

## Preguntas

- cita: ¿En qué lugar y fecha dice la guía que debe citarse este documento?
- unesco: Según la guía, ¿cómo define la UNESCO a las tecnologías de inteligencia artificial?
- sensores: Según la guía, ¿qué hacen los sensores en un sistema de inteligencia artificial?
- no-inferencia: ¿Qué derecho de no inferencia y revisión humana describe la guía en el proyecto de ley de la AAIP?
- modelo-16gb: ¿Qué modelo de lenguaje recomienda la guía para una notebook de 16 GB de RAM sin placa de video?
