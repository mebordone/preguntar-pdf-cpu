# Relevamiento de aplicaciones locales de chat con documentos

**Fecha de consulta:** 10 de diciembre de 2026 (todas las URLs y el código se consultaron ese día). Es una foto de esa fecha: estos proyectos cambian rápido.

**Summary (English).** A survey of local desktop and self-hosted apps for chatting with documents (Ollama, LM Studio, Jan, AnythingLLM, Open WebUI, Kotaemon, PrivateGPT, llama.cpp, Khoj, and shorter notes on Onyx, RAGFlow, LocalGPT, Msty, Reor and Verba), with GPT4All as the baseline (section 2.11). It is based on documentation and source code read on 10 Dec 2026, with commits listed in section 4. Values marked "no relevado" were not reviewed, and of RAGFlow only the README was read. Findings: several apps already cover single features (paragraph-level citations, literal quote checks, hardware tiers, OCR, local speech-to-text), but they are broad platforms. In what was reviewed, none combines checked citations, Spanish defaults and a CPU-first recommender in a light app for 16 GB laptops without a GPU. Section 3.4 states the scope criterion (stay light, add only what the community needs); its measurements are still pending. Language: Spanish. License: CC BY 4.0.

**Método.** Para cada aplicación se leyeron la documentación oficial, los términos de licencia y, cuando el código es abierto, el código fuente del repositorio clonado ese día (`git clone --depth 1` de la rama por defecto; el commit leído figura en la lista de fuentes). Las licencias, fechas de último release y fecha del último push se obtuvieron de la API pública de GitHub. Los valores por defecto (tamaño de chunk, modelo de embeddings, umbrales, plantillas de prompt) se tomaron directamente del código, porque la documentación suele estar desactualizada. Cuando un dato no aparece ni en la documentación ni en el código revisado, se indica "no documentado" o "no relevado". Las versiones, fechas de release y de último push corresponden al 10 de diciembre de 2026. Limitaciones conocidas: de RAGFlow se leyó solo el README (el clon del repositorio falló); LM Studio es propietaria, por lo que solo se revisó su SDK, su CLI y su documentación; Msty también es propietaria y se revisó solo su documentación; de GPT4All, Msty, Reor, Verba y Onyx se relevó menos que de las demás (ver las celdas "no relevado").

**Tipo de fuentes.** Este documento no se basa en papers. Cada dato está marcado con su tipo de fuente: **[docs]** documentación oficial o términos legales del proyecto; **[repo]** código fuente o README del repositorio; **[blog]** artículos de terceros o del proyecto que no son documentación formal (se usan sólo cuando no hay fuente oficial y se aclara). Las afirmaciones [blog] deben tomarse como menos confiables.

**Alcance y base de comparación.** Se compara qué hace cada aplicación con los documentos de una persona (ingesta, chunking, búsqueda, citas, recomendación de modelo, privacidad e instalación), con la mirada puesta en equipos de 16 GB de RAM sin GPU, personas no técnicas y español como idioma de uso. GPT4All (MIT) se incluye como línea base (sección 2.11) porque es la aplicación sobre la que se prepara el trabajo que motiva este relevamiento.

---

## 1. Tabla comparativa resumida

| App | Licencia | Motor | Ingesta / OCR | Chunking + embeddings | Híbrido / reranker | Citas | Recomendador de hardware | Telemetría por defecto | Instalación |
|---|---|---|---|---|---|---|---|---|---|
| Ollama | MIT | llama.cpp fijado por versión + runner MLX | No tiene ingesta (sólo API de embeddings) | No aplica | No aplica | No aplica | No; contexto por defecto según VRAM | Sin telemetría de prompts; funciones cloud desactivables | Instalador nativo (Windows ~1,9 GB) |
| LM Studio | Propietaria (SDK y CLI MIT) | llama.cpp y MLX como "runtimes" descargables | .pdf, .docx, .txt; OCR no documentado | 512/100 en el SDK; nomic-embed-text-v1.5 fijo en el plugin | No documentado | Fragmentos numerados como "citations" | Sí: etiquetas de ajuste a memoria y "guardrails" | Sin telemetría; sólo chequeo de updates y búsqueda de modelos | Instalador nativo; requiere AVX2 |
| Jan | Apache-2.0 | llama.cpp empaquetado + servidor MLX | PDF con texto, DOCX, XLSX, CSV; rechaza PDF escaneados | 512/64 caracteres; fallback all-MiniLM-L6-v2 | No para documentos (BM25 sólo para "memoria") | No relevado | Sí: RED/YELLOW/GREEN centrado en VRAM | Pide consentimiento al inicio | Instalador nativo (Windows ~545 MB) |
| AnythingLLM | MIT | Lemonade (llama.cpp) integrado en escritorio + muchos proveedores | PDF, DOCX, XLSX, EPUB, imágenes, audio, web; OCR tesseract.js; Whisper local | 1000/20 caracteres; all-MiniLM-L6-v2 | Sin BM25; reranker opcional ms-marco-MiniLM | Documento + texto del chunk + puntaje | Sí: 3 modelos por nivel de RAM/VRAM | PostHog activado (opt-out) | Instalador nativo (Windows ~378 MB) |
| Open WebUI | "Open WebUI License" (BSD-3 + cláusula de marca) | Ninguno (se conecta a Ollama/OpenAI) | pypdf, DOCX, XLSX, CSV, PPTX, HTML; OCR vía motores externos | 1024/100; all-MiniLM-L6-v2; Chroma | BM25 opcional (apagado); reranker opcional | [N] y párrafo [N#P] con pasaje mostrado | No | Desactivada en la imagen Docker | pip/uv o Docker; app de escritorio AGPL |
| Kotaemon | Apache-2.0 | Ninguno (Ollama u APIs) | PDF (normal/OCR/multimodal), XLSX, DOCX, HTML, imágenes | 1024/256 tokens; según proveedor | Híbrido por defecto; reranker Cohere (nube) | Visor PDF en la página con resaltado; verificación difusa de frases | No | No documentado | ZIP con scripts o Docker; login admin/admin |
| PrivateGPT (Zylon) | Apache-2.0 | Ninguno (servidor compatible con OpenAI) | Lectores propios + Unstructured opcional | Ventana de oraciones; 0,9 × contexto del embedder, sin solapamiento | Qdrant híbrido opcional (apagado) | Generación de citas activada | No | Observabilidad apagada | brew / uv; orientado a API |
| llama.cpp server | MIT | llama.cpp | Adjuntos en la web UI (PDF como texto o imagen) | No aplica (sin biblioteca) | Endpoint de rerank opcional | No | `--fit` ajusta parámetros a la memoria | No documentado | Binarios; sin instalador para no técnicos |
| Khoj | AGPL-3.0 | Ninguno propio (proveedores) | PDF (PyMuPDF), DOCX, Markdown, Org, imágenes con RapidOCR | 256 tokens sin solapamiento; gte-small; pgvector | Reranker mxbai-rerank-xsmall | No relevado | No | Activada (opt-out) | pip / Docker; Postgres |
| Onyx | MIT fuera de `ee/` + licencia Enterprise | Ninguno | Conectores empresariales | 512 tokens; granite-embedding-97m-multilingual | Híbrido (alfa 0,5); reranker opcional | No relevado | No | No relevado | Docker |
| RAGFlow (solo README; el clon falló) | Apache-2.0 | Ninguno | DeepDoc: layout, OCR y tablas en CPU | Por plantilla | Recall múltiple + reranking | Citas "trazables" con chunk | No | No relevado | Docker; 16 GB RAM recomendados |
| LocalGPT | MIT | Ollama | Docling | 1500 por defecto; harrier-oss-v1-0.6b | Híbrido; reranker Qwen3-Reranker-4B | Verificación de grounding opcional (apagada) | No | No relevado | Docker / scripts |
| Msty | Propietaria (gratis uso personal no comercial) | No relevado | "Knowledge Stacks" | Embedder local a elección | No relevado | No relevado | No relevado | Sin telemetría | Instalador nativo |
| Reor | AGPL-3.0 (archivado) | Ollama/transformers.js | Notas Markdown | 1000; UAE-Large-V1 | No | No | No | No relevado | Instalador nativo |
| Verba | BSD-3 (archivado) | Proveedores | Varios | No relevado | No relevado | No relevado | No | No relevado | pip / Docker |
| GPT4All (línea base) | MIT | llama.cpp | No relevado | 512 tokens; nomic-embed-text-v1.5 | BM25 (FTS5) + fusión RRF en SQLite | No relevado | No relevado | No relevado | No relevado |

---

## 2. Detalle por aplicación

### 2.1 Ollama

1. **Licencia y mantenimiento.** MIT. Último release v0.40.21, publicado el 4 dic 2026; último push el 10 dic 2026 [repo: https://github.com/ollama/ollama, API de releases]. Las funciones "cloud" (modelos alojados, búsqueda web) son servicios de ollama.com que requieren cuenta [docs: https://github.com/ollama/ollama/blob/main/docs/faq.mdx].
2. **Motor.** El archivo `LLAMA_CPP_VERSION` fija la versión de llama.cpp (b13085 al día de consulta) y `llama/compat/` aplica parches propios; el README de `llama/` describe un procedimiento manual de actualización y validación del diff aguas arriba [repo: https://github.com/ollama/ollama/blob/main/llama/README.md]. Además existe un runner MLX con versión fijada en `MLX_VERSION` [repo].
3. **Ingesta.** No tiene ingesta de documentos ni RAG propio; expone un endpoint de embeddings [docs: https://github.com/ollama/ollama/blob/main/docs/capabilities/embeddings.mdx].
4. **Chunking/embeddings/almacén.** No aplica.
5. **Citas.** No aplica.
6. **Biblioteca.** No aplica.
7. **Hardware.** No hay recomendador de modelos. El contexto por defecto depende de la VRAM: menos de 24 GiB de VRAM implica 4k tokens; de 24 a 48 GiB, 32k; 48 GiB o más, 256k [docs: https://github.com/ollama/ollama/blob/main/docs/context-length.mdx]. La FAQ dice, en cambio, que el valor por defecto es 4096 tokens y se cambia con `OLLAMA_CONTEXT_LENGTH` [docs: faq.mdx]. `ollama ps` muestra el reparto CPU/GPU [docs: context-length.mdx].
8. **Parámetros por defecto.** Contexto según el punto anterior; la plantilla de chat viene del Modelfile/GGUF [docs: https://github.com/ollama/ollama/blob/main/docs/template.mdx]. Temperatura por defecto no relevada.
9. **Privacidad y servidor.** "Ollama runs locally. We don't see your prompts or data when you run locally." El servidor escucha en 127.0.0.1:11434 por defecto; CORS permitido para 127.0.0.1 y 0.0.0.0. Las funciones cloud se desactivan con `"disable_ollama_cloud": true` en `~/.ollama/server.json` o `OLLAMA_NO_CLOUD=1` [docs: faq.mdx]. La FAQ no documenta autenticación para el servidor local.
10. **Instalación.** `OllamaSetup.exe` pesa ~1,9 GB y `Ollama.dmg` ~224 MB; en Windows y macOS se registra como ítem de inicio de sesión [repo: release v0.40.21; docs: faq.mdx].
11. **Búsqueda web.** API `POST https://ollama.com/api/web_search` y `web_fetch`, con clave de API de una cuenta de ollama.com [docs: https://github.com/ollama/ollama/blob/main/docs/capabilities/web-search.mdx]. No se documenta protección contra inyección de prompts.

### 2.2 LM Studio

1. **Licencia y mantenimiento.** La aplicación de escritorio es propietaria: los términos prohíben modificar, crear obras derivadas e ingeniería inversa, y califican el código como secreto comercial (versión del 23 ago 2026) [docs: https://lmstudio.ai/app-terms]. El SDK `lmstudio-js` es MIT (último push 9 dic 2026) [repo: https://github.com/lmstudio-ai/lmstudio-js] y la CLI `lms` es MIT (último push 3 dic 2026) [repo: https://github.com/lmstudio-ai/lms]. Los términos ya incluyen "Paid Features" (modelos en la nube, búsqueda web) [docs: app-terms; https://lmstudio.ai/privacy].
2. **Motor.** "LM Runtimes" son paquetes de motores (por ejemplo llama.cpp; MLX en Mac) que se descargan e intercambian sin actualizar la app [docs: https://lmstudio.ai/docs/app/offline]. Existe un daemon sin interfaz llamado `llmster` [docs: https://lmstudio.ai/docs/app/api/headless].
3. **Ingesta.** Acepta `.docx`, `.pdf` y `.txt` adjuntos al chat. Si el documento entra en el contexto, lo inserta completo; si no, usa RAG [docs: https://lmstudio.ai/docs/app/basics/rag]. OCR y tablas: no documentado.
4. **Chunking/embeddings.** En el SDK, la recuperación usa por defecto `recursive-v1` con `chunkSize: 512` y `chunkOverlap: 100`, y `limit: 5` [repo: https://github.com/lmstudio-ai/lmstudio-js/blob/main/packages/lms-kv-config/src/schema.ts]. El plugin de documentos incorporado `rag-v1` carga fijo `nomic-ai/nomic-embed-text-v1.5-GGUF` y filtra por un umbral de afinidad [docs/código publicado en el Hub: https://lmstudio.ai/lmstudio/rag-v1/files/src/promptPreprocessor.ts]. Según artículos que leyeron ese código, el límite por defecto es 3 fragmentos y el umbral 0,5 [blog: https://forgepc.co.uk/how-to/how-to-chat-with-documents-lm-studio; https://freakyjolly.com/lm-studio-rag-chat-with-documents/]. Almacén vectorial, BM25 y reranker: no documentado.
5. **Citas.** El plugin inserta los fragmentos en el prompt como "citations" numeradas con la instrucción de usarlas sólo si son relevantes [docs/Hub: promptPreprocessor.ts]. No hay número de página ni resaltado documentados; no verifica nada.
6. **Biblioteca.** El RAG es por conversación (archivos adjuntos); no hay biblioteca persistente documentada.
7. **Hardware.** Es el recomendador más visible: cada archivo de modelo muestra "Full GPU Offload Possible", "Partial GPU Offload Possible" o "Likely too large for this machine", y hay "Model Loading Guardrails" (Off, Relaxed, Balanced, Strict, Custom) que bloquean la carga de modelos que no entran [blog: https://www.fulltextmedia.se/en/running-llms-locally-lm-studio/; https://buildwithaitoday.com/track/local-llms/learn/finding-models-lm-studio]. No encontré una página de documentación oficial vigente que describa la fórmula. Requisitos: AVX2 en x64, 16 GB de RAM recomendados [docs: https://lmstudio.ai/docs/app/system-requirements].
8. **Parámetros por defecto.** No documentados en las páginas consultadas.
9. **Privacidad y servidor.** La política dice que, usando modelos locales, ningún mensaje, historial ni documento sale del equipo; los únicos contactos son el chequeo de actualizaciones y la búsqueda/descarga de modelos (consultas anonimizadas), y que la aplicación "does not include telemetry" [docs: https://lmstudio.ai/privacy]. Servidor local compatible con OpenAI en localhost o red local [docs: offline]. Autenticación del servidor: no relevada.
10. **Instalación.** Instalador nativo; en Linux, AppImage; Mac sólo Apple Silicon [docs: system-requirements].
11. **Búsqueda web.** Es una función paga en la nube con "Zero Data Retention" declarada [docs: privacy]. Protección contra inyección: no documentada.

### 2.3 Jan

1. **Licencia y mantenimiento.** Apache-2.0 con un pedido de atribución en la documentación para usuarios (Menlo Research) [repo: https://github.com/janhq/jan/blob/main/LICENSE]. Último release v0.8.8 (28 oct 2026); último push 23 nov 2026 [repo].
2. **Motor.** Empaqueta llama.cpp (`llamacpp-extension`, "The bundled llama.cpp") y un servidor MLX (`mlx-extension`, `mlx-server`) [repo: https://github.com/janhq/jan/tree/main/extensions].
3. **Ingesta.** El parser en Rust usa `pdf-extract` para PDF y rechaza los PDF sin texto con el mensaje "OCR is not supported yet"; también lee DOCX, XLSX/ODS (calamine) y CSV [repo: https://github.com/janhq/jan/blob/main/src-tauri/plugins/tauri-plugin-rag/src/parser.rs].
4. **Chunking/embeddings/almacén.** Valores por defecto: `chunkSizeChars: 512`, `overlapChars: 64`, `retrievalLimit: 3`, `retrievalThreshold: 0.3`, `parseMode: 'auto'` y `autoInlineContextRatio: 0.75` (inserta el archivo completo si entra) [repo: https://github.com/janhq/jan/blob/main/extensions/rag-extension/src/index.ts]. El tamaño de chunk se recorta al contexto real del modelo de embeddings [repo: extensions/vector-db-extension/src/index.ts]. Modelo de embeddings de respaldo: all-MiniLM-L6-v2 en GGUF [repo: extensions/llamacpp-extension/src/index.ts]. Almacén: SQLite con la extensión `sqlite-vec` (modos `auto`, `ann`, `linear`) [repo: src-tauri/plugins/tauri-plugin-vector-db/src/db.rs].
5. **Híbrido/reranker.** El código usa BM25 con FTS5 sólo para la "memoria" de proyecto, no para documentos; no encontré reranker [repo: db.rs].
6. **Citas.** No relevado en esta revisión.
7. **Biblioteca.** Colecciones por proyecto y por conversación; listado, borrado y reemplazo de archivos [repo: vector-db-extension/src/index.ts]. Reindexado incremental y deduplicación: no relevados.
8. **Hardware.** `isModelSupported` devuelve RED (los pesos no entran en la memoria total), YELLOW (necesita RAM del sistema o la caché KV no entra) o GREEN (pesos y caché KV entran en VRAM) [repo: extensions/llamacpp-extension/src/index.ts]. Con este criterio, una notebook sin GPU nunca llega a GREEN.
9. **Parámetros por defecto.** No relevados.
10. **Privacidad.** Pregunta al inicio si se acepta analítica de producto (`productAnalyticPrompt`) [repo: web-app/src/hooks/useAnalytic.ts].
11. **Instalación.** Instalador Windows x64 ~545 MB, DMG universal ~110 MB, AppImage ~679 MB [repo: release v0.8.8].
12. **Búsqueda web.** Por defecto usa el endpoint MCP alojado de Exa sin clave; alternativa SearXNG [repo: src-tauri/plugins/tauri-plugin-websearch/src/provider.rs]. Protección contra inyección: no relevada.

### 2.4 AnythingLLM (Mintplex Labs)

1. **Licencia y mantenimiento.** MIT. Último release v1.20.0 (17 nov 2026); último push 10 dic 2026 [repo: https://github.com/Mintplex-Labs/anything-llm].
2. **Motor.** La app de escritorio trae un motor propio (`anythingllm_lemond`, una compilación del servidor Lemonade que descarga backends de llama.cpp); en Docker existe `embedded_lemonade` opcional con versiones fijadas (`LEMOND_VERSION = "2026.40.0"`, `LLAMACPP_VERSION = "b11425"`) y contexto por defecto de 16384 tokens [repo: https://github.com/Mintplex-Labs/anything-llm/blob/master/server/utils/AiProviders/embeddedLemonade/config.js]. También admite decenas de proveedores (Ollama, LM Studio, OpenAI, etc.) [repo: server/utils/AiProviders].
3. **Ingesta.** Conversores para PDF, DOCX, XLSX, EPUB, mbox, imágenes, audio y texto [repo: collector/processSingleFile/convert/]. PDF: extracción por página con pdf.js/pdf-parse y, si no hay texto, OCR con tesseract.js [repo: collector/processSingleFile/convert/asPDF/index.js; collector/utils/OCRLoader/index.js]. Audio: Whisper local `Xenova/whisper-small` (250 MB) [repo: collector/utils/WhisperProviders/localWhisper.js]. Páginas web con puppeteer [repo: collector/utils/puppeteer].
4. **Chunking/embeddings/almacén.** Chunk de 1000 caracteres con solapamiento de 20 [repo: server/utils/TextSplitter/index.js]. Embedder por defecto `Xenova/all-MiniLM-L6-v2` (23 MB, inglés); alternativas incorporadas `nomic-embed-text-v1` y `multilingual-e5-small` [repo: server/utils/EmbeddingEngines/native/constants.js]. Almacén LanceDB por defecto [repo: server/utils/helpers/index.js]. Por espacio de trabajo: `topN` 4 y umbral de similitud 0,25 [repo: server/models/workspace.js].
5. **Híbrido/reranker.** No encontré BM25. Modo `rerank` opcional (por defecto `default`) con `Xenova/ms-marco-MiniLM-L-6-v2` en CPU; recupera el 10 % del espacio (mínimo 10) para reordenar; el código registra ~5,2 s para 20 documentos en un Intel Mac [repo: server/utils/EmbeddingRerankers/native/index.js; server/utils/vectorDbProviders/lance/index.js].
6. **Citas.** Agrupa las fuentes por documento y muestra el texto de cada chunk con el puntaje de similitud; no muestra página ni resalta en el original, y no verifica [repo: frontend/src/components/WorkspaceChat/ChatContainer/ChatHistory/Citation/index.jsx].
7. **Biblioteca.** Espacios de trabajo ("workspaces"); caché de vectores por archivo para no reincrustar lo ya procesado; cola de sincronización de documentos [repo: server/utils/files/index.js; server/models/documentSyncQueue.js]. Modo `query` que responde "There is no relevant information in this workspace..." si no hay contexto; el modo por defecto es `automatic` [repo: server/models/workspace.js; server/utils/chats/stream.js].
8. **Hardware.** Recomienda tres modelos (más rápido, equilibrado, más capaz) según RAM o VRAM. Para CPU con 8 a 24 GB de RAM (caso de 16 GB) sugiere Qwen3.5-2B, Llama-3.2-3B y Qwen3.5-4B; con 24 GB o más de RAM agrega Qwen3.5-9B [repo: server/utils/AiProviders/embeddedLemonade/recommendations.js]. El comentario indica que replica los tamaños del "ModelSuggestion" de la app de escritorio.
9. **Parámetros por defecto.** Prompt de sistema: "Given the following conversation, relevant context, and a follow up question, reply with an answer to the current question the user is asking. The current date and time is {datetime}. Return only your response..." [repo: server/models/systemSettings.js]. Historial: 20 mensajes [repo: workspace.js]. Temperatura: depende del proveedor (null por defecto en el workspace).
10. **Privacidad.** Telemetría con PostHog activada salvo `DISABLE_TELEMETRY=true` [repo: server/models/telemetry.js].
11. **Instalación.** Instaladores nativos: Windows ~378 MB, macOS ~525-576 MB, AppImage ~906 MB [repo: release v1.20.0].
12. **Búsqueda web.** Agente `web-browsing` con muchos proveedores (DuckDuckGo, SearXNG, Brave, Tavily, Serper, etc.) [repo: server/utils/agents/aibitat/plugins/web-browsing.js]. Protección contra inyección: no relevada.

### 2.5 Open WebUI

1. **Licencia y mantenimiento.** "Open WebUI License": BSD-3 más una cláusula que prohíbe alterar la marca "Open WebUI" salvo despliegues de hasta 50 usuarios en 30 días, permiso escrito o licencia enterprise; exige CLA a contribuyentes [repo: https://github.com/open-webui/open-webui/blob/main/LICENSE]. La app de escritorio está en otro repositorio con licencia AGPL-3.0 [repo: https://github.com/open-webui/desktop]. Último release v0.14.0 (7 dic 2026) [repo].
2. **Motor.** No incluye motor; se conecta a Ollama o APIs compatibles con OpenAI [repo: README.md].
3. **Ingesta.** Por defecto: `PDFLoader` propio sobre `pypdf` en modo página (`PDF_LOADER_MODE='page'`), extracción de imágenes opcional; DOCX, XLSX/XLSM (`ExcelLoader`), CSV con resumen automático, PPTX, HTML, EPUB, ODT, MSG [repo: backend/open_webui/retrieval/loaders/main.py; loaders/pdf.py]. Motores externos opcionales: Tika, Docling, Datalab Marker, MinerU, Mistral OCR, PaddleOCR-VL, Azure Document Intelligence [repo: loaders/main.py].
4. **Chunking/embeddings/almacén.** `CHUNK_SIZE=1024`, `CHUNK_OVERLAP=100`; separador por encabezados Markdown activado; `EMBEDDING_MODEL='sentence-transformers/all-MiniLM-L6-v2'`; `VECTOR_DB='chroma'`; `RETRIEVAL_TOP_K=10` [repo: backend/open_webui/config.py].
5. **Híbrido/reranker.** BM25 híbrido desactivado por defecto (`ENABLE_HYBRID_SEARCH` vacío, peso BM25 0,5); reranker sin modelo por defecto; modo "contexto completo" opcional [repo: config.py].
6. **Citas.** Es la implementación más cercana a "cita al pasaje" entre las abiertas: el backend divide cada fuente en párrafos numerados y los presenta al modelo como `[1#4]`; la plantilla pide citar el párrafo copiando el marcador y "Use only ids and markers that appear in the context" [repo: backend/open_webui/utils/middleware.py; config.py, `DEFAULT_RETRIEVAL_PROMPT_TEMPLATE`]. La interfaz muestra los pasajes citados (por párrafo) al abrir la fuente [repo: src/lib/components/chat/Messages/Citations.svelte; Markdown/SourceToken.svelte]. No hay verificación semántica de que el párrafo respalde la afirmación; sólo se resuelven identificadores existentes.
7. **Biblioteca.** "Knowledge" (colecciones). Deduplicación por hash de contenido [repo: backend/open_webui/routers/retrieval.py]. Sincronización incremental de carpetas mediante una herramienta aparte (`oikb`) [repo: README.md].
8. **Hardware.** No hay recomendador.
9. **Parámetros por defecto.** Plantilla RAG citada en el punto 6; pide responder en el idioma de la persona y decir si las fuentes no contienen la respuesta [repo: config.py].
10. **Privacidad y servidor.** La imagen Docker fija `SCARF_NO_ANALYTICS=true`, `DO_NOT_TRACK=true`, `ANONYMIZED_TELEMETRY=false` [repo: Dockerfile]. Autenticación activada por defecto (`WEBUI_AUTH=True`) [repo: backend/open_webui/env.py].
11. **Instalación.** `pip install open-webui`, uv o Docker; app de escritorio aparte [repo: README.md].
12. **Búsqueda web.** Desactivada por defecto, sin motor configurado [repo: config.py]. Protección contra inyección: no relevada.

### 2.6 Kotaemon (Cinnamon)

1. **Licencia y mantenimiento.** Apache-2.0. Último release v0.12.0 (31 may 2026); último push 14 jul 2026; último commit en la rama principal del 30 may 2026 [repo: https://github.com/Cinnamon/kotaemon]. Actividad baja en el segundo semestre de 2026.
2. **Motor.** No incluye motor. Opción local por Ollama con `qwen2.5:7b` y `num_ctx: 8192`; embeddings locales `nomic-embed-text` (Ollama) o FastEmbed `BAAI/bge-base-en-v1.5` [repo: https://github.com/Cinnamon/kotaemon/blob/main/flowsettings.py].
3. **Ingesta.** PDF en modos `normal`, `ocr`, `multimodal` (Adobe) o `mathpix`; XLSX con `PandasExcelReader`; DOCX e imágenes con Unstructured; HTML [repo: libs/kotaemon/kotaemon/indices/ingests/files.py]. Opción "Prioritize table" en la recuperación [repo: libs/ktem/ktem/index/file/pipelines.py].
4. **Chunking/embeddings/almacén.** `TokenSplitter` con `chunk_size=1024`, `chunk_overlap=256`, separador por párrafo [repo: files.py]. Vectores en Chroma y documentos en LanceDB (búsqueda de texto completo) [repo: flowsettings.py].
5. **Híbrido/reranker.** Modo de recuperación `hybrid` por defecto, 10 chunks, reranking activado; el reranker por defecto es Cohere `rerank-v4.0-fast`, un servicio en la nube; también hay puntaje de relevancia por LLM [repo: flowsettings.py; pipelines.py].
6. **Citas.** Abre un visor PDF en el navegador en la página del fragmento y busca y resalta el texto citado [repo: libs/ktem/ktem/utils/render.py]. En el modo de citas en línea, el prompt pide al modelo copiar "EXACTLY from the CONTEXT" una frase de inicio y una de fin (`START_PHRASE`/`END_PHRASE`) de unas 6 palabras para cada cita, y el código las busca en los chunks con `difflib.SequenceMatcher` antes de enlazarlas [repo: libs/kotaemon/kotaemon/indices/qa/citation_qa_inline.py; utils.py]. Es la única de la lista que hace una comprobación (aunque sólo textual y difusa) de que el pasaje existe.
7. **Biblioteca.** Hash SHA-256 de cada archivo para detectar si ya fue indexado, con opción de reindexar; colecciones de archivos [repo: pipelines.py].
8. **Hardware.** No hay recomendador.
9. **Parámetros por defecto.** Plantilla de citas en línea con "Use the same language as the question to response" y "If you don't know the answer, just say that you don't know" [repo: citation_qa_inline.py].
10. **Privacidad.** Telemetría: no documentado. Login por defecto `admin/admin` [docs: https://cinnamon.github.io/kotaemon/].
11. **Instalación.** `kotaemon-app.zip` con scripts `run_windows.bat`, `run_macos.sh`, `run_linux.sh` que instalan dependencias y abren la UI en el navegador; también Docker [docs: https://cinnamon.github.io/kotaemon/].
12. **Búsqueda web.** Tavily o Jina [repo: flowsettings.py]. Protección contra inyección: no relevada.

### 2.7 PrivateGPT (Zylon)

1. **Licencia y mantenimiento.** Apache-2.0. Release v1.0.1 (18 jun 2026); último push 8 dic 2026 [repo: https://github.com/zylon-ai/private-gpt]. La versión 1.x cambió de foco: "the open-source API layer that turns local models into production AI applications"; la interfaz web es una "workbench" para pruebas [repo: README.md].
2. **Motor.** "PrivateGPT does not run models itself"; requiere un servidor compatible con OpenAI (Ollama, llama.cpp, vLLM) [repo: README.md].
3. **Ingesta.** Lectores propios con modo `auto`, Unstructured opcional y descripción de imágenes en preprocesamiento [repo: settings.yaml]. Formatos y OCR por defecto: no relevados en detalle.
4. **Chunking/embeddings/almacén.** Parser por oraciones ("SentenceWindow"/árbol de oraciones) con divisor de respaldo de 0,9 × el contexto del modelo de embeddings y solapamiento 0, justificado como "to avoid overlapping chunks" [repo: private_gpt/components/ingest/transformations/sentence_tree_node_parser.py]. Modelo de embeddings: autodescubierto del servidor, sin valor fijo [repo: settings.yaml]. Qdrant local por defecto; `top_k: 32` [repo: settings.yaml].
5. **Híbrido/reranker.** `qdrant.hybrid_search: false` por defecto [repo: settings.yaml]. Reranker: no relevado.
6. **Citas.** `allow_generate_citations: true`, `return_missing_citations: false` [repo: settings.yaml]. Forma de presentación: no relevada.
7. **Biblioteca.** Multitenencia lógica por colecciones [repo: settings.yaml].
8. **Hardware.** No hay recomendador.
9. **Privacidad y servidor.** Autenticación desactivada por defecto y CORS abierto a todos los orígenes; observabilidad `none` [repo: settings.yaml].
10. **Instalación.** `brew install private-gpt` en macOS; `uv tool install` en Linux y Windows [repo: README.md]. No apunta a personas no técnicas.
11. **Herramientas.** Búsqueda web, web fetch y ejecución de código que imitan la API de Claude; la ejecución de código tiene internet desactivado por defecto y "interceptores" que limpian la salida (incluido el filtrado de secretos) [repo: README.md; settings.yaml].

### 2.8 llama.cpp server y web UI

1. **Licencia y mantenimiento.** MIT. Release más reciente según la API de GitHub: etiqueta v1.1.1 (4 dic 2026); push del 10 dic 2026 [repo: https://github.com/ggml-org/llama.cpp].
2. **Motor.** Es el motor de referencia que reutilizan GPT4All, Ollama, LM Studio, Jan y AnythingLLM.
3. **Ingesta.** La web UI (llamada ahora "Llama Chat") permite adjuntar archivos y procesar PDF como texto o como imágenes (`pdfAsImage`, `pdfDpi` 108 por defecto, sugerido 216 "for dense tables") [docs: https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md]. No hay biblioteca persistente ni RAG.
4. **Embeddings y rerank.** Endpoints opcionales `--embedding` y `--rerank` [docs: tools/server/README.md].
5. **Hardware.** `--fit on` por defecto ajusta los parámetros no fijados para que entren en la memoria del dispositivo, con margen de 1024 MiB y contexto mínimo de 4096 [docs: tools/server/README.md].
6. **Parámetros por defecto.** `--ctx-size 0` (toma el contexto del modelo), `--temp 0.80`, plantillas Jinja activadas [docs: tools/server/README.md].
7. **Servidor.** Escucha en 127.0.0.1; `--api-key` opcional [docs: tools/server/README.md].
8. **Instalación.** Binarios precompilados; no hay instalador para no técnicos.

### 2.9 Khoj

1. **Licencia y mantenimiento.** AGPL-3.0. Último release 2.0.0-beta.28 (26 mar 2026); último push 1 ago 2026 [repo: https://github.com/khoj-ai/khoj]. El README promociona ahora "Pipali", otro producto del equipo [repo: README.md].
2. **Motor.** Usa proveedores externos u Ollama; no relevado en detalle.
3. **Ingesta.** PDF con PyMuPDF; DOCX; Markdown; Org; imágenes con RapidOCR; Notion y GitHub [repo: src/khoj/processor/content/; pyproject.toml].
4. **Chunking/embeddings/almacén.** División recursiva por párrafos, oraciones y palabras en 256 tokens sin solapamiento [repo: src/khoj/processor/content/text_to_entries.py]. Bi-encoder `thenlper/gte-small` y cross-encoder `mixedbread-ai/mxbai-rerank-xsmall-v1` [repo: src/khoj/database/models/__init__.py]. PostgreSQL con pgvector [repo: pyproject.toml].
5. **Citas.** No relevado.
6. **Privacidad.** Telemetría activada salvo `KHOJ_TELEMETRY_DISABLE` [repo: src/khoj/utils/state.py; configure.py].
7. **Búsqueda web.** Serper, Exa, Firecrawl, Google o SearXNG local [repo: src/khoj/processor/tools/online_search.py].
8. **Licencia y reutilización.** La AGPL impide incorporar su código en un producto MIT sin relicenciar el conjunto.

### 2.10 Otras apps relevantes (breve)

- **Onyx (ex Danswer).** MIT para todo lo que está fuera de los directorios `ee/`, que tienen la "Onyx Enterprise License" [repo: https://github.com/onyx-dot-app/onyx/blob/main/LICENSE]. Release v5.2.0 (3 dic 2026). Embedder por defecto `ibm-granite/granite-embedding-97m-multilingual-r2` (antes `nomic-embed-text-v1` y `gte-small`), contexto de embedding 512 tokens, híbrido con alfa 0,5, reranker sin valor por defecto [repo: backend/shared_configs/configs.py; backend/onyx/configs/model_configs.py; chat_configs.py]. Es la única de la lista que cambió a un embedder multilingüe por defecto. Orientada a empresas, con Docker.
- **RAGFlow (InfiniFlow).** Apache-2.0; v1.1.0 (7 dic 2026). DeepDoc hace análisis de layout, OCR y reconocimiento de tablas en CPU; chunking por plantillas con visualización y edición manual de los chunks; "grounded citations" y "traceable citations"; recuperación múltiple con reranking fusionado. Requiere Docker, 4 núcleos, 16 GB de RAM y 50 GB de disco; la imagen Docker no soporta macOS [repo: https://github.com/infiniflow/ragflow/blob/main/README.md]. Valores por defecto de chunk: no relevados (el clon falló y se usó sólo el README).
- **LocalGPT.** MIT; sin releases; último push 26 ago 2026 [repo: https://github.com/PromtEngineer/localGPT]. Usa Docling, LanceDB y búsqueda híbrida; embedder `microsoft/harrier-oss-v1-0.6b`; reranker `Qwen/Qwen3-Reranker-4B` (el bloque del perfil `default` figura con `enabled: True`, aunque un comentario del mismo archivo dice lo contrario); chunk por defecto 1500 [repo: rag_system/main.py; rag_system/pipelines/indexing_pipeline.py]. Tiene un verificador de grounding (LLM o modelo NLI local configurable) desactivado por defecto (`"verification": {"enabled": False}`) [repo: rag_system/agent/verifier.py; main.py].
- **Msty Studio.** Propietaria; gratis sólo para uso personal no comercial, licencia paga para uso laboral [docs: https://msty.ai/terms/]. "Knowledge Stacks" con embedder local a elección y limpieza de datos personales (PII) con un modelo local [docs: https://docs.msty.ai/studio/v2/knowledge-stacks/overview]. Declara no incluir analítica ni telemetría [docs: https://msty.ai/privacy/].
- **Reor.** AGPL-3.0; repositorio archivado (último release 5 abr 2025). Chunk de 1000; embedder `Xenova/UAE-Large-V1` [repo: https://github.com/reorproject/reor].
- **Verba (Weaviate).** BSD-3; archivado y "no longer in active development" [repo: https://github.com/weaviate/Verba/blob/main/README.md].

### 2.11 GPT4All (línea base)

1. **Licencia y mantenimiento.** MIT. Último release v3.10.0 (25 feb 2025); último push al repositorio el 27 may 2025 [repo: https://github.com/nomic-ai/gpt4all].
2. **Motor.** llama.cpp (sección 2.8).
3. **LocalDocs.** Chunks de 512 tokens, embeddings `nomic-embed-text-v1.5`, búsqueda por palabras clave con BM25 sobre FTS5 y fusión de rankings RRF, todo en SQLite [repo: https://github.com/nomic-ai/gpt4all].
4. **No relevado.** Ingesta y OCR, formato de las citas, recomendador de hardware, telemetría por defecto e instalación. Se relevarán junto con la medición de la sección 3.4.

---

## 3. Decisiones de diseño observadas, riesgos y huecos

### 3.1 Decisiones de diseño observadas

Prácticas de las aplicaciones relevadas que resultan útiles para el trabajo con documentos en equipos modestos. Se describen como observaciones; la licencia de cada proyecto condiciona si se puede reutilizar su código o solo la idea.

1. **Citas por párrafo numerado** (Open WebUI). Los párrafos de cada fragmento recuperado se numeran como `[N#P]`, el modelo copia el marcador y la interfaz muestra el párrafo citado. Es implementable sin dependencias adicionales sobre un pipeline de recuperación como el de LocalDocs. La licencia de Open WebUI no es MIT pura (BSD-3 con cláusula de marca), por lo que reutilizar la idea no implica reutilizar el código.
2. **Verificación textual de la cita** (Kotaemon, Apache-2.0). Se piden frases de inicio y fin copiadas literalmente y se comprueban contra el chunk con coincidencia difusa (`SequenceMatcher`) antes de mostrar la cita; las que no aparecen se descartan o se marcan. Apache-2.0 es compatible con un proyecto MIT si se conservan los avisos.
3. **Visor del documento en la página con resaltado** (Kotaemon). Se abre el PDF en la página del pasaje y se resalta el texto citado.
4. **Recomendador por niveles con tres opciones** (AnythingLLM, MIT). Detecta RAM y VRAM, asigna un nivel y ofrece "más rápido / equilibrado / más capaz", con listas mantenidas a mano que priorizan modelos que "run comfortably". El nivel de 16 GB sin GPU sugiere modelos de 2 a 4B.
5. **Etiquetas de ajuste a memoria y guardrails** (LM Studio; la aplicación es propietaria y solo se describe la idea). Muestra si el modelo entra en memoria contando pesos más caché KV al contexto elegido y bloquea la carga si no entra, con una opción explícita para forzarla.
6. **Inserción del documento completo cuando entra en el contexto** (LM Studio y Jan; Jan usa el 75 % del contexto como umbral). Evita errores de recuperación en documentos cortos.
7. **OCR solo como respaldo** (AnythingLLM). Intenta primero la capa de texto del PDF y recurre a OCR solo si no hay texto.
8. **Respuesta de rechazo explícita** (AnythingLLM, modo `query`). Si no hay contexto relevante, responde que la biblioteca no contiene la información, en lugar de inventar.
9. **Deduplicación por hash de contenido** (Open WebUI y Kotaemon) y caché de embeddings por archivo (AnythingLLM).
10. **Embedder multilingüe por defecto** (Onyx usa `granite-embedding-97m-multilingual-r2`; AnythingLLM ofrece `multilingual-e5-small`). Para textos en español es un cambio de valor por defecto de bajo costo.
11. **Ajuste automático a la memoria** (`--fit` de llama.cpp). Delega en el motor el cálculo del contexto máximo seguro.
12. **Proceso documentado para actualizar llama.cpp** (Ollama). La versión se fija en un archivo, los parches viven en un directorio separado y el diff se valida antes de subir de versión. Es relevante para proyectos que dependen de llama.cpp y quedaron sin mantenimiento, como GPT4All (sección 2.11).

### 3.2 Riesgos y decisiones que se evitan

Decisiones por defecto observadas que pueden perjudicar a personas no técnicas en equipos modestos. Son observaciones al 10 dic 2026, hechas sobre las versiones y commits de la sección 4, y pueden haber cambiado desde entonces.

1. **Valores por defecto pensados para inglés.** `all-MiniLM-L6-v2` es el embedder por defecto en AnythingLLM y Open WebUI, y el de respaldo en Jan; su ficha lo describe como un modelo para inglés.
2. **Recomendadores que solo miran la VRAM** (Jan: GREEN exige que todo entre en VRAM; Ollama fija el contexto según VRAM). En una notebook sin GPU el resultado queda en "amarillo" o en 4k de contexto, sin orientación adicional.
3. **Valores por defecto que usan servicios externos.** Kotaemon trae el reranker de Cohere como predeterminado; Jan usa el endpoint alojado de Exa, sin clave, para la búsqueda web. Un servicio externo apagado por defecto y activado con aprobación explícita evita enviar datos sin que la persona lo sepa.
4. **Telemetría activada por defecto** (AnythingLLM y Khoj, con opción de desactivar). Jan pide consentimiento al inicio; LM Studio y Msty declaran no tener telemetría.
5. **Instalación con Docker, Postgres o servicios auxiliares** (RAGFlow, Onyx, Khoj, PrivateGPT 1.x). Requiere conocimientos técnicos que muchas organizaciones no tienen.
6. **Credenciales por defecto** (Kotaemon `admin/admin`) y servidores sin autenticación con CORS abierto (PrivateGPT). En una app de escritorio, el servidor local debería estar apagado o limitado a localhost.
7. **Citas como lista de chunks con puntaje** (AnythingLLM muestra documento, texto del chunk y puntaje de similitud). El puntaje no indica página ni permite abrir el pasaje en el documento.
8. **Licencias que limitan la reutilización de código en un proyecto MIT:** AGPL (Khoj, Reor, app de escritorio de Open WebUI), licencia con cláusula de marca y CLA (Open WebUI), licencia Enterprise en `ee/` (Onyx) y software propietario (LM Studio, Msty).
9. **Dependencia de proyectos con poca actividad o archivados** (Reor y Verba archivados; Kotaemon sin commits en la rama principal desde mayo de 2026; Khoj sin release estable desde marzo de 2026).

### 3.3 Huecos observados

Lo que no se encontró en la documentación ni en el código revisado de las aplicaciones relevadas. Que algo no aparezca aquí no prueba que no exista fuera de lo revisado.

1. **Cita verificada al pasaje, en español y en CPU.** Open WebUI cita por párrafo pero no verifica; Kotaemon verifica la existencia textual de la frase pero no si respalda la afirmación; LocalGPT tiene un verificador de grounding, pero está apagado por defecto y depende de modelos grandes. No se encontró ninguna que combine cita por párrafo, comprobación literal y comprobación de respaldo con modelos chicos que corran en 16 GB sin GPU.
2. **Recomendador de modelos medido en CPU con 16 GB.** El único con niveles explícitos para CPU es AnythingLLM, y es una lista fija sin medición de velocidad. No se encontró ninguno que estime tokens por segundo esperables en CPU ni que explique en lenguaje llano qué se pierde al elegir un modelo más chico.
3. **Valores por defecto para español.** Ninguna de las apps de escritorio trae un embedder multilingüe como predeterminado (solo Onyx, que es de servidor). Tampoco se encontraron evaluaciones publicadas de esos valores en español.
4. **PDF escaneados y planillas para no técnicos sin servicios externos.** Jan rechaza los PDF escaneados; Open WebUI delega el OCR de calidad en servicios externos; RAGFlow tiene buen OCR y tablas pero requiere Docker. El tratamiento de planillas se reduce, en general, a convertir filas a texto (Open WebUI agrega un resumen del CSV; Kotaemon permite priorizar tablas).
5. **Biblioteca persistente con actualización incremental pensada para no técnicos.** LM Studio y Jan trabajan por conversación o proyecto; las apps con biblioteca persistente (Open WebUI, Onyx, RAGFlow) son de servidor. No se encontró una interfaz clara de "este documento cambió, se reindexó, estas citas viejas ya no valen".
6. **Búsqueda web aprobada por la persona y con defensa contra inyección.** Ninguna documenta protección contra inyección de prompts en los resultados web; la mayoría usa proveedores en la nube por defecto o pagos.

### 3.4 Criterio de alcance: una app liviana, no una plataforma

Esta sección explica por qué la base elegida para el trabajo que motiva este relevamiento es GPT4All y no AnythingLLM. Es una decisión de diseño del autor, no un juicio sobre la calidad de ninguna de las dos aplicaciones.

**El criterio.** Una app minimalista y liviana, optimizada para equipos con pocos recursos, que solo suma las funciones que pide la comunidad que la usa. Una función entra si (a) la piden las organizaciones piloto y (b) no agrega un servicio, un runtime ni una dependencia pesada. Cada versión se mide contra el mismo equipo de referencia (notebook de 16 GB sin GPU).

**Amplitud de AnythingLLM** (la aplicación más cercana en funciones, según este relevamiento): decenas de proveedores de modelos; ingesta de PDF, DOCX, XLSX, EPUB, mbox, imágenes, audio y web; páginas web con puppeteer; OCR con tesseract.js; Whisper local de 250 MB; agentes y espacios de trabajo (sección 2). Es una plataforma amplia, una decisión de diseño legítima que no coincide con la de un producto mínimo para equipos modestos.

**Por qué no un fork liviano de AnythingLLM.** Quitarle funciones a un proyecto que otras personas siguen ampliando obliga a resolver conflictos con cada actualización, y con un equipo pequeño ese costo no se sostiene. GPT4All, en cambio, casi no cambia (último release 25 feb 2025), lo que baja el costo de mantener un fork pero obliga a asumir el mantenimiento completo.

**Costos que se asumen.** Un código base en C++ y Qt es más difícil para quien quiere contribuir que uno en JavaScript o Python, y un proyecto sin releases desde 2025 no recibe mejoras de terceros. La regla de alcance busca mantener el código chico para compensar ambas cosas.

**Trabajo en curso: medición pendiente.** El tamaño del instalador no distingue a las apps (AnythingLLM ~378 MB en Windows, Jan ~545 MB, Ollama ~1,9 GB), así que la comparación de ligereza tiene que usar otras medidas, tomadas en el mismo equipo (i5-10210U, 15 GB, sin GPU) y con el mismo modelo. Las celdas dicen "pendiente" porque todavía no se midieron; no hay estimaciones.

| Medida | AnythingLLM | GPT4All | Jan |
|---|---|---|---|
| RAM en reposo con la app abierta | pendiente | pendiente | pendiente |
| RAM al indexar un PDF de 50 páginas | pendiente | pendiente | pendiente |
| Disco instalado | pendiente | pendiente | pendiente |
| Tiempo desde el clic hasta la ventana lista | pendiente | pendiente | pendiente |
| Lenguajes y cantidad de dependencias directas | pendiente | pendiente | pendiente |

Hasta completar la tabla, la ligereza es un criterio de diseño y no un resultado medido. Si GPT4All no resulta claramente más liviano que AnythingLLM, el argumento de elegir esta base se debilita y hay que revisarlo.

---

## 4. Fuentes

Todas consultadas el 10 dic 2026. Los commits indican la versión del código leída.

**Repositorios [repo]** (licencia, releases y fechas por la API pública de GitHub, `https://api.github.com/repos/<owner>/<repo>`):

- Ollama: https://github.com/ollama/ollama (commit ffc796e). Archivos: `docs/faq.mdx`, `docs/context-length.mdx`, `docs/capabilities/web-search.mdx`, `llama/README.md`, `LLAMA_CPP_VERSION`, `MLX_VERSION`.
- LM Studio SDK: https://github.com/lmstudio-ai/lmstudio-js (commit f5a38fe), `packages/lms-kv-config/src/schema.ts`. CLI: https://github.com/lmstudio-ai/lms.
- Jan: https://github.com/janhq/jan (commit 49a84bd). Archivos: `LICENSE`, `extensions/rag-extension/src/index.ts`, `extensions/vector-db-extension/src/index.ts`, `extensions/llamacpp-extension/src/index.ts`, `src-tauri/plugins/tauri-plugin-rag/src/parser.rs`, `src-tauri/plugins/tauri-plugin-vector-db/src/db.rs`, `src-tauri/plugins/tauri-plugin-websearch/src/provider.rs`, `web-app/src/hooks/useAnalytic.ts`.
- AnythingLLM: https://github.com/Mintplex-Labs/anything-llm (commit aa8fc8d). Archivos: `server/utils/TextSplitter/index.js`, `server/utils/EmbeddingEngines/native/constants.js`, `server/utils/EmbeddingRerankers/native/index.js`, `server/utils/vectorDbProviders/lance/index.js`, `server/models/workspace.js`, `server/models/systemSettings.js`, `server/models/telemetry.js`, `server/utils/AiProviders/embeddedLemonade/config.js`, `server/utils/AiProviders/embeddedLemonade/recommendations.js`, `collector/processSingleFile/convert/asPDF/index.js`, `collector/utils/OCRLoader/index.js`, `collector/utils/WhisperProviders/localWhisper.js`, `frontend/src/components/WorkspaceChat/ChatContainer/ChatHistory/Citation/index.jsx`, `server/utils/agents/aibitat/plugins/web-browsing.js`.
- Open WebUI: https://github.com/open-webui/open-webui (commit f8e9e6c). Archivos: `LICENSE`, `backend/open_webui/config.py`, `backend/open_webui/env.py`, `backend/open_webui/utils/middleware.py`, `backend/open_webui/retrieval/loaders/main.py`, `backend/open_webui/retrieval/loaders/pdf.py`, `backend/open_webui/routers/retrieval.py`, `src/lib/components/chat/Messages/Citations.svelte`, `Dockerfile`, `README.md`. App de escritorio: https://github.com/open-webui/desktop.
- Kotaemon: https://github.com/Cinnamon/kotaemon (commit 9ad3e4e). Archivos: `flowsettings.py`, `libs/kotaemon/kotaemon/indices/ingests/files.py`, `libs/kotaemon/kotaemon/indices/qa/citation_qa_inline.py`, `libs/kotaemon/kotaemon/indices/qa/utils.py`, `libs/ktem/ktem/index/file/pipelines.py`, `libs/ktem/ktem/utils/render.py`.
- PrivateGPT: https://github.com/zylon-ai/private-gpt (commit 80be96c). Archivos: `README.md`, `settings.yaml`, `private_gpt/components/ingest/transformations/sentence_tree_node_parser.py`.
- llama.cpp: https://github.com/ggml-org/llama.cpp (commit b03a763), `tools/server/README.md`.
- Khoj: https://github.com/khoj-ai/khoj (commit ae229ca). Archivos: `src/khoj/processor/content/text_to_entries.py`, `src/khoj/database/models/__init__.py`, `src/khoj/utils/state.py`, `src/khoj/processor/tools/online_search.py`, `pyproject.toml`.
- Onyx: https://github.com/onyx-dot-app/onyx (commit 2473904). Archivos: `LICENSE`, `backend/shared_configs/configs.py`, `backend/onyx/configs/model_configs.py`, `backend/onyx/configs/chat_configs.py`.
- RAGFlow: https://github.com/infiniflow/ragflow, `README.md` (leído vía raw.githubusercontent.com).
- LocalGPT: https://github.com/PromtEngineer/localGPT (commit 34f3107). Archivos: `rag_system/main.py`, `rag_system/agent/verifier.py`, `rag_system/pipelines/indexing_pipeline.py`.
- Reor: https://github.com/reorproject/reor (commit 9b47fca).
- Verba: https://github.com/weaviate/Verba (commit 70b6cfb).
- GPT4All (línea base): https://github.com/nomic-ai/gpt4all.

**Documentación oficial [docs]:**

- LM Studio, Chat with Documents: https://lmstudio.ai/docs/app/basics/rag
- LM Studio, Offline Operation: https://lmstudio.ai/docs/app/offline
- LM Studio, System Requirements: https://lmstudio.ai/docs/app/system-requirements
- LM Studio, Headless: https://lmstudio.ai/docs/app/api/headless
- LM Studio, términos (versión 23 ago 2026): https://lmstudio.ai/app-terms
- LM Studio, política de privacidad (actualizada 19 oct 2026): https://lmstudio.ai/privacy
- LM Studio Hub, código del plugin rag-v1: https://lmstudio.ai/lmstudio/rag-v1/files/src/promptPreprocessor.ts
- Kotaemon, Quick Start: https://cinnamon.github.io/kotaemon/
- Msty, Knowledge Stacks: https://docs.msty.ai/studio/v2/knowledge-stacks/overview
- Msty, términos: https://msty.ai/terms/ ; privacidad: https://msty.ai/privacy/

**Artículos de terceros [blog]** (usados sólo para el recomendador de LM Studio y los valores del plugin rag-v1, a falta de página oficial vigente):

- https://www.fulltextmedia.se/en/running-llms-locally-lm-studio/
- https://buildwithaitoday.com/track/local-llms/learn/finding-models-lm-studio
- https://forgepc.co.uk/how-to/how-to-chat-with-documents-lm-studio
- https://freakyjolly.com/lm-studio-rag-chat-with-documents/
