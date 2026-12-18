# Informe de Cambios y Evolución del Proyecto — Octubre de 2026 (`vd_procesamiento`)

Este documento consolida todas las mejoras arquitectónicas, optimizaciones de rendimiento, integraciones de motores de Inteligencia Artificial, herramientas analíticas y documentación incorporadas al proyecto **`vd_procesamiento`** durante el mes de **Octubre de 2026**.

---

## 1. Resumen Ejecutivo

Durante octubre de 2026, el proyecto evolucionó desde un esquema de inferencia local único hacia una **arquitectura híbrida y multimodal de clasificación semántica de PQRS**, logrando:

1. **Soporte Dual de Clasificación (`OLLAMA` / `JEV`):** Integración del motor Cloud **TypeSafe System One (Jev)** junto al motor local **Ollama**, con conmutación transparente mediante variables de entorno.
2. **Culminación del Dominio de Maltrato Animal:** Procesamiento del **100% del histórico (3,881,396 PQRS)**, identificando **19,974 casos positivos** (`0.51%`) y generando su serie histórica mensual (2019–2026).
3. **Optimización de Inferencia Local y Base de Datos:** Migración del modelo local por defecto a **`llama3.2:3b`**, automatización del paralelismo multihilo en macOS (`OLLAMA_NUM_PARALLEL=4`) y commits transaccionales cada **10 registros** (`COMMIT_BATCH_SIZE = 10`).
4. **Benchmark Experimental con Laya (System 1 Local):** Evaluación comparativa del modelo open-source `convaiinnovations/laya` sobre una muestra estratificada de 1,000 PQRS reales, alcanzando **43.3 req/s** (`23.09 ms` de latencia media).
5. **Documentación Arquitectónica y Resiliencia en Ingesta:** Formalización de la arquitectura en [`ARQUITECTURA_SISTEMA.md`](file:///Users/macbookpro/Documents/vd_procesamiento/ARQUITECTURA_SISTEMA.md) y validación de existencia física local del archivo CSV en [`download_azure.py`](file:///Users/macbookpro/Documents/vd_procesamiento/download_azure.py).

---

## 2. Línea de Tiempo de Commits y Entregas (Octubre 2026)

| Fecha | Commit | Tipo | Descripción del Cambio |
| :--- | :---: | :---: | :--- |
| **2026-10-01** | `da43e89` | `feat` | Instalación de la skill `typesafe-ai` en el workspace (`.agents/skills/typesafe-ai/`). |
| **2026-10-01** | `5ea9225` | `feat` | Implementación de soporte dual de clasificación con **TypeSafe Jev** u **Ollama** vía `.env`. |
| **2026-10-01** | `46586d4` | `docs` | Actualización de [`tools/reporte_metricas_pqrs.md`](file:///Users/macbookpro/Documents/vd_procesamiento/tools/reporte_metricas_pqrs.md) con el 100% de avance en **Maltrato Animal**. |
| **2026-10-01** | `c89be26` | `perf` | Escalado de paralelismo a **20 hilos** y lote de **200** para TypeSafe Jev con *backoff* ante errores `HTTP 429`. |
| **2026-10-15** | `c7864a8` | `feat` | Optimización con `llama3.2:3b`, paralelismo automático en Ollama (`num_parallel=4`), commits cada 10 registros, exportación mensual de Maltrato Animal, benchmark **Laya** y documentación de arquitectura. |

---

## 3. Detalle Técnico de los Cambios por Componente

### 3.1. Motor Dual de Clasificación IA y Optimización de Inferencia
**Archivos modificados:** [`classify.py`](file:///Users/macbookpro/Documents/vd_procesamiento/classify.py), [`config.py`](file:///Users/macbookpro/Documents/vd_procesamiento/config.py), [`.env.example`](file:///Users/macbookpro/Documents/vd_procesamiento/.env.example), [`main.py`](file:///Users/macbookpro/Documents/vd_procesamiento/main.py)

* **Conmutador de Motor (`CLASSIFIER_ENGINE`):**
  * Soporte en [`config.py`](file:///Users/macbookpro/Documents/vd_procesamiento/config.py#L42-L52) y [`.env.example`](file:///Users/macbookpro/Documents/vd_procesamiento/.env.example#L14-L26) para seleccionar dinámicamente entre `OLLAMA` (inferencia local en GPU Metal) y `JEV` (inferencia Cloud con TypeSafe System One).
  * Diferenciación en la trazabilidad de la base de datos: la columna `metodo_clasificacion` registra `'IA'` cuando opera con Ollama y `'JEV'` cuando opera con TypeSafe Jev ([`classify.py`](file:///Users/macbookpro/Documents/vd_procesamiento/classify.py#L533)).
* **Integración con TypeSafe System One (Jev):**
  * Creación de [`build_jev_criteria()`](file:///Users/macbookpro/Documents/vd_procesamiento/classify.py#L105-L143) para transformar las taxonomías de `salud`, `ruido` y `maltrato_animal` en criterios semánticos estructurados de tipo `choice` (incluyendo reglas explícitas de descarte `NO_APLICA`).
  * Implementación de [`call_jev()`](file:///Users/macbookpro/Documents/vd_procesamiento/classify.py#L145-L197) con manejo resiliente de límites de tasa (`HTTP 429`), respetando la cabecera `Retry-After` y aplicando *backoff* progresivo.
  * Creación de [`check_jev_connection()`](file:///Users/macbookpro/Documents/vd_procesamiento/classify.py#L199-L230) para validar credenciales (`JEV_TOKEN` / `TYPESAFE_API_KEY`) mediante un ping tipo `noul` antes de iniciar la Fase 3 en [`main.py`](file:///Users/macbookpro/Documents/vd_procesamiento/main.py#L49-L60).
  * Ajuste de concurrencia para la nube con `JEV_MAX_WORKERS=20`, `JEV_BATCH_SIZE=200` y ampliación del pool HTTP (`pool_connections=150`, `pool_maxsize=150`).
* **Migración a `llama3.2:3b` y Paralelismo Forzado en Ollama:**
  * Actualización del modelo local por defecto de `qwen3:32b` a **`llama3.2:3b`** en [`config.py`](file:///Users/macbookpro/Documents/vd_procesamiento/config.py#L30) y [`.env.example`](file:///Users/macbookpro/Documents/vd_procesamiento/.env.example#L12), optimizando la velocidad de respuesta y reduciendo la huella de memoria VRAM en Apple Silicon.
  * Nueva función [`ensure_ollama_parallel(num_parallel=4)`](file:///Users/macbookpro/Documents/vd_procesamiento/classify.py#L280-L343): inspecciona los procesos del sistema (`ps aux`), detecta si `llama-server` se inició en modo secuencial mono-hilo (`-np 1`) y reinicia automáticamente el demonio de Ollama inyectando `OLLAMA_NUM_PARALLEL=4` tanto en el entorno del proceso como en `launchctl`.
* **Commits Transaccionales por Lote (`COMMIT_BATCH_SIZE = 10`):**
  * En [`process_single_class()`](file:///Users/macbookpro/Documents/vd_procesamiento/classify.py#L543-L598), se reemplazó el esquema de commit por cada registro individual por un **commit agrupado cada 10 registros actualizados** (con un commit de cierre para los registros remanentes del lote). Esto reduce la contención de escritura en PostgreSQL manteniendo alta tolerancia a fallos.

---

### 3.2. Resiliencia en la Descarga desde Azure Blob Storage
**Archivo modificado:** [`download_azure.py`](file:///Users/macbookpro/Documents/vd_procesamiento/download_azure.py)

* **Verificación de Existencia Local del CSV:**
  * En [`download_blob_file()`](file:///Users/macbookpro/Documents/vd_procesamiento/download_azure.py#L79-L89), se reforzó la condición de omisión de descarga (`Early Exit`): ahora comprueba no solo que `last_size == blob_size`, sino también que el archivo exista físicamente en disco (`os.path.exists(CSV_FILE)`).
  * Si el archivo CSV fue purgado tras una corrida previa y se requiere re-ejecutar la ingesta, el sistema detecta su ausencia local y procede a descargarlo automáticamente.

---

### 3.3. Analítica y Métricas del Dominio de Maltrato Animal
**Archivos creados/modificados:** [`tools/export_maltrato_animal_mensual.py`](file:///Users/macbookpro/Documents/vd_procesamiento/tools/export_maltrato_animal_mensual.py), [`pqrs_maltrato_animal_por_mes.csv`](file:///Users/macbookpro/Documents/vd_procesamiento/pqrs_maltrato_animal_por_mes.csv), [`tools/reporte_metricas_pqrs.md`](file:///Users/macbookpro/Documents/vd_procesamiento/tools/reporte_metricas_pqrs.md)

* **Cierre del Clasificador de Maltrato Animal:**
  * Se completó la clasificación de los **3,881,396 registros** en la tabla `PQRS.tcc_registradas_maltrato_animal` (`0` pendientes).
  * Resultado consolidado en [`tools/reporte_metricas_pqrs.md`](file:///Users/macbookpro/Documents/vd_procesamiento/tools/reporte_metricas_pqrs.md#L143-L153): **19,974 PQRS clasificadas como Maltrato Animal** (`0.51%` del total histórico) frente a `3,861,422` descartadas (`99.49%`).
* **Exportador de Serie Mensual:**
  * Se desarrolló el script [`tools/export_maltrato_animal_mensual.py`](file:///Users/macbookpro/Documents/vd_procesamiento/tools/export_maltrato_animal_mensual.py) que cruza `tcc_registradas_maltrato_animal` con `tcc_registradas` agrupando por `YYYY-MM` (`fecha_ingreso`).
  * Se generó el dataset [`pqrs_maltrato_animal_por_mes.csv`](file:///Users/macbookpro/Documents/vd_procesamiento/pqrs_maltrato_animal_por_mes.csv) con 92 periodos mensuales desde `2019-01` hasta `2026-08`, detallando año, mes, cantidad de casos de maltrato animal, total de PQRS del mes y porcentaje relativo.

---

### 3.4. Laboratorio y Benchmark con el Motor Laya (`laya/`)
**Archivos creados:** [`laya/extract_samples.py`](file:///Users/macbookpro/Documents/vd_procesamiento/laya/extract_samples.py), [`laya/run_laya_test.py`](file:///Users/macbookpro/Documents/vd_procesamiento/laya/run_laya_test.py), [`laya/INFORME_CLASIFICACION_LAYA.md`](file:///Users/macbookpro/Documents/vd_procesamiento/laya/INFORME_CLASIFICACION_LAYA.md), [`laya/matriz_confusion_y_metricas.json`](file:///Users/macbookpro/Documents/vd_procesamiento/laya/matriz_confusion_y_metricas.json), `laya/dataset_muestra_1000.*`, `laya/resultados_clasificacion_laya.*`

* **Diseño del Experimento:**
  * Extracción estratificada de **1,000 peticiones reales** ya clasificadas en la base de datos (`350` de `RUIDO`, `350` de `SALUD` y `300` de `MALTRATO_ANIMAL`) mediante [`laya/extract_samples.py`](file:///Users/macbookpro/Documents/vd_procesamiento/laya/extract_samples.py).
  * Ejecución de pruebas de reclasificación sin alterar la base de datos mediante [`laya/run_laya_test.py`](file:///Users/macbookpro/Documents/vd_procesamiento/laya/run_laya_test.py) utilizando el modelo `convaiinnovations/laya` (System 1 no autorregresivo multilingüe).
* **Resultados Obtenidos:**
  * **Velocidad y Rendimiento:** Procesó las 1,000 peticiones en **23.09 segundos** (**43.3 req/s**, latencia promedio de **23.09 ms** por petición y `<1.5 GB` de RAM/VRAM).
  * **Concordancia por Dominio:**
    * `MALTRATO_ANIMAL`: **100.0%** de acuerdo (`300/300`) con `100%` de confianza promedio.
    * `SALUD`: **39.43%** de acuerdo (`138/350`), destacando un `80.0%` de coincidencia en *Fallas en la prestación del servicio/humanización del servicio*.
    * `RUIDO`: **17.71%** de acuerdo (`62/350`), observándose una alta tendencia del modelo a concentrar predicciones en *Ruido por actividades lúdicas* (`94.29%` de acierto en esa subcategoría).

---

### 3.5. Documentación de Arquitectura y Skills de Agente
**Archivos creados:** [`ARQUITECTURA_SISTEMA.md`](file:///Users/macbookpro/Documents/vd_procesamiento/ARQUITECTURA_SISTEMA.md), [`.agents/skills/typesafe-ai/SKILL.md`](file:///Users/macbookpro/Documents/vd_procesamiento/.agents/skills/typesafe-ai/SKILL.md)

* **Documentación Integral del Sistema ([`ARQUITECTURA_SISTEMA.md`](file:///Users/macbookpro/Documents/vd_procesamiento/ARQUITECTURA_SISTEMA.md)):**
  * Diagrama arquitectónico en Mermaid con las 8 capas del sistema (Configuración 12-Factor, Orquestador, Ingesta Azure, ETL, Cluster PostgreSQL, Motor Dual IA, Respaldo MinIO S3 y Suite de Herramientas).
  * Diagrama de secuencia completo de las 5 fases operativas del pipeline y matriz funcional de responsabilidades por módulo.
* **Skill `typesafe-ai` ([`.agents/skills/typesafe-ai/SKILL.md`](file:///Users/macbookpro/Documents/vd_procesamiento/.agents/skills/typesafe-ai/SKILL.md)):**
  * Incorporación de la guía de desarrollo y primitivas (`noul`, `choice`, `scalar`) de TypeSafe System One en el directorio `.agents/skills/` del proyecto.

---

## 4. Resumen de Archivos Impactados en Octubre de 2026

| Archivo / Ruta | Acción | Propósito Principal |
| :--- | :---: | :--- |
| [`.env.example`](file:///Users/macbookpro/Documents/vd_procesamiento/.env.example) | Modificado | Nuevas variables para `CLASSIFIER_ENGINE`, `JEV_*` y cambio de modelo por defecto a `llama3.2:3b`. |
| [`config.py`](file:///Users/macbookpro/Documents/vd_procesamiento/config.py) | Modificado | Carga de parámetros de TypeSafe Jev y actualización de `OLLAMA_MODEL="llama3.2:3b"`. |
| [`classify.py`](file:///Users/macbookpro/Documents/vd_procesamiento/classify.py) | Modificado | Soporte dual Ollama/Jev, `ensure_ollama_parallel(4)`, backoff HTTP 429 y commits cada 10 registros. |
| [`main.py`](file:///Users/macbookpro/Documents/vd_procesamiento/main.py) | Modificado | Validación de arranque dual en Fase 3 según el motor configurado (`OLLAMA` o `JEV`). |
| [`download_azure.py`](file:///Users/macbookpro/Documents/vd_procesamiento/download_azure.py) | Modificado | Verificación de existencia física del CSV local antes de omitir la descarga desde Azure. |
| [`ARQUITECTURA_SISTEMA.md`](file:///Users/macbookpro/Documents/vd_procesamiento/ARQUITECTURA_SISTEMA.md) | Creado | Documentación técnica de la arquitectura del sistema, diagramas de flujo/secuencia y matriz de módulos. |
| [`tools/export_maltrato_animal_mensual.py`](file:///Users/macbookpro/Documents/vd_procesamiento/tools/export_maltrato_animal_mensual.py) | Creado | Script de agregación y exportación mensual de métricas de Maltrato Animal a CSV. |
| [`pqrs_maltrato_animal_por_mes.csv`](file:///Users/macbookpro/Documents/vd_procesamiento/pqrs_maltrato_animal_por_mes.csv) | Creado | Reporte CSV con la serie mensual (2019–2026) de peticiones de Maltrato Animal. |
| [`tools/reporte_metricas_pqrs.md`](file:///Users/macbookpro/Documents/vd_procesamiento/tools/reporte_metricas_pqrs.md) | Modificado | Actualización de métricas globales tras completar los 3.88M de registros de Maltrato Animal. |
| [`laya/extract_samples.py`](file:///Users/macbookpro/Documents/vd_procesamiento/laya/extract_samples.py) | Creado | Extractor de muestra estratificada de 1,000 PQRS para evaluación de modelos. |
| [`laya/run_laya_test.py`](file:///Users/macbookpro/Documents/vd_procesamiento/laya/run_laya_test.py) | Creado | Script de evaluación, cálculo de matriz de confusión y generación de informe para Laya. |
| [`laya/INFORME_CLASIFICACION_LAYA.md`](file:///Users/macbookpro/Documents/vd_procesamiento/laya/INFORME_CLASIFICACION_LAYA.md) | Creado | Informe ejecutivo con métricas de latencia, acuerdo por subcategoría y análisis de discrepancias de Laya. |
| [`.agents/skills/typesafe-ai/SKILL.md`](file:///Users/macbookpro/Documents/vd_procesamiento/.agents/skills/typesafe-ai/SKILL.md) | Creado | Skill de referencia para integración de primitivas de decisión con TypeSafe System One (Jev). |

