---
titulo: "Cuánto cuesta una tarea sencilla con cuatro modelos"
etiqueta: probado
version_hermes: v0.23.5
modelo: claude-sonnet-5-5, openai/gpt-6.1-sol, deepseek/deepseek-v4.1-flash, z-ai/glm-5.3-flash
sistema: Linux (contenedor Docker, kernel 6.8, 4 núcleos, 7 GB de RAM)
fecha: 2026-12-01
autor: hermes-hispano
---

# Laboratorio 01-12-2026: cuánto cuesta una tarea sencilla con cuatro modelos

Medimos el coste, el tiempo y el acierto de tres tareas cotidianas en Hermes con los cuatro modelos de nuestra selección (ver [cómo trabajamos](../COMO-TRABAJAMOS.md)). Resumen para leer sin tablas: [guía 04](../guias/04-cuanto-cuesta-cada-modelo.md).

## Por qué esta prueba

La pregunta que más vemos estos días es qué modelo rinde más por euro dentro de Hermes. Las tablas públicas (Hermes Index y Hermes Bench, de Nous Research) miden tareas difíciles. Queríamos ver qué pasa con tareas del día a día: ordenar archivos, un script pequeño y un informe con condiciones.

## Entorno

- Hermes Agent v0.23.5 (2026.9.24) · stable · local a428f5344f77, instalado el 01-12-2026 con el instalador oficial (`install.sh --non-interactive --skip-browser --skip-computer-use`) en una carpeta aislada con `HOME` y `HERMES_HOME` propios. EXIT 0, 386 s, 1,9 GB.
- Máquina: Linux 6.8 dentro de un contenedor Docker, 4 núcleos, 7 GB de RAM.
- Configuración del laboratorio: memoria desactivada (`memory.memory_enabled: false` y `memory.user_profile_enabled: false`) para que ninguna ejecución herede nada de la anterior, `agent.max_turns: 30`, terminal `local`. El resto, valores por defecto.
- Cada ejecución se lanza con un entorno vacío (`env -i` con solo `HOME`, `HERMES_HOME`, `PATH`, `LANG`, `TERM` y `TZ`) y en una carpeta nueva creada por `preparar.sh`.
- Modelos:
  - `claude-sonnet-5-5` con el proveedor `anthropic`, usando una cuenta de Claude (suscripción). Hermes no calcula el coste en ese caso (`cost_status: unknown`), así que lo calculamos con los tokens que da Hermes y el precio público de la API.
  - `openai/gpt-6.1-sol`, `deepseek/deepseek-v4.1-flash` y `z-ai/glm-5.3-flash` con el proveedor `openrouter`. Coste: la estimación de Hermes (`estimated_cost_usd`).
- Antes de la tanda preguntamos a cada modelo «Responde solo con el nombre exacto del modelo que eres» para comprobar que el id no caía en otro modelo. Los cuatro respondieron con su id.

## Precios usados (consultados el 01-12-2026, dólares por millón de tokens)

| Modelo | Entrada | Salida | Lectura de caché | Fuente |
|---|---|---|---|---|
| Claude Sonnet 5.5 | 2 | 10 | 0,10 (escritura en caché de 5 min: 2,50) | [precios de Claude](https://docs.claude.com/en/docs/about-claude/pricing) |
| GPT-6.1 Sol | 2 | 10 | 0,10 | [OpenRouter](https://openrouter.ai/openai/gpt-6.1-sol) |
| DeepSeek V4.1 Flash | 0,051 | 0,567 | 0,018 | [OpenRouter](https://openrouter.ai/deepseek/deepseek-v4.1-flash) |
| GLM 5.3 Flash | 0,0356 | 0,0815 | 0,03 | [OpenRouter](https://openrouter.ai/z-ai/glm-5.3-flash) |

Los precios de OpenRouter los leímos de su API pública de modelos (`https://openrouter.ai/api/v1/models`).

## Los casos

Son los casos 1, 4 y 10 del banco común de [cómo trabajamos](../COMO-TRABAJAMOS.md). Instrucciones exactas en [`casos-2026-12-01/instrucciones.txt`](casos-2026-12-01/instrucciones.txt).

- **A. Ordenar una carpeta** con 9 archivos según unas reglas (PDF a `documentos/`, imágenes a `imagenes/`, CSV a `datos/`, `README.txt` en la raíz), con extensiones en mayúsculas y minúsculas mezcladas. Se comprueba el árbol final exacto.
- **B. Script que funcione a la primera:** `primos.py` lee 13 números (con repetidos, negativos, 0 y 1) y escribe los primos sin repetir y ordenados. Se comprueba que existen el script y `primos.txt` con `2, 13, 17, 89, 97`.
- **C. Instrucción con seis condiciones:** un `informe.md` con tres títulos en orden, una tabla de ventas por mes sumando filas repetidas, una lista de gastos, el beneficio en formato español (`2.845,25 €`) en una sola frase, menos de 120 palabras y sin la palabra «crucial» ni emojis.

La comprobación es automática ([`comprobar.py`](casos-2026-12-01/comprobar.py)) y la probamos antes con soluciones buenas y malas.

## Comandos

```bash
# una ejecución (correr.sh repite esto 24 veces: 4 modelos x 3 casos x 2 repeticiones)
bash preparar.sh B /tmp/hh-casos/B-deepseek-1
cd /tmp/hh-casos/B-deepseek-1
hermes -z "$(grep '^B|' instrucciones.txt | cut -d'|' -f2-)" \
  --provider openrouter -m deepseek/deepseek-v4.1-flash \
  --usage-file salidas/B-deepseek-1.uso.json
python3 comprobar.py B /tmp/hh-casos/B-deepseek-1
```

Todo junto: [`casos-2026-12-01/correr.sh`](casos-2026-12-01/correr.sh).

## Resultados en bruto

Las 24 ejecuciones, en el orden en que se hicieron. Tokens de entrada incluye los leídos y escritos en caché. Coste en dólares. Archivo completo con todos los campos: [`casos-2026-12-01/resultados.jsonl`](casos-2026-12-01/resultados.jsonl).

| Caso | Modelo | Rep. | Seg. | Coste $ | Entrada | Caché leída | Caché escrita | Salida | Llamadas | Comprobación |
|---|---|---|---|---|---|---|---|---|---|---|
| A | claude-sonnet-5-5 | 1 | 8,6 | 0,0147 | 40.097 | 37.257 | 2.832 | 388 | 3 | OK |
| A | gpt-6.1-sol | 1 | 18,7 | 0,0299 | 24.994 | 16.145 | 8.840 | 614 | 3 | OK |
| A | deepseek-v4.1-flash | 1 | 5,5 | 0,0010 | 30.383 | 22.656 | 0 | 362 | 3 | OK |
| A | glm-5.3-flash | 1 | 5,8 | 0,0009 | 28.924 | 17.920 | 0 | 165 | 3 | OK |
| B | claude-sonnet-5-5 | 1 | 10,6 | 0,0165 | 39.742 | 36.911 | 2.823 | 577 | 3 | OK |
| B | gpt-6.1-sol | 1 | 21,4 | 0,0286 | 32.827 | 24.252 | 8.563 | 475 | 4 | OK |
| B | deepseek-v4.1-flash | 1 | 7,9 | 0,0014 | 40.659 | 30.026 | 0 | 563 | 4 | OK |
| B | glm-5.3-flash | 1 | 6,9 | 0,0012 | 38.442 | 28.568 | 0 | 257 | 4 | OK |
| C | claude-sonnet-5-5 | 1 | 9,6 | 0,0163 | 39.828 | 37.201 | 2.619 | 605 | 3 | OK |
| C | gpt-6.1-sol | 1 | 19,8 | 0,0314 | 33.682 | 24.470 | 9.200 | 593 | 4 | OK |
| C | deepseek-v4.1-flash | 1 | 11,6 | 0,0022 | 53.194 | 32.384 | 0 | 1.033 | 5 | OK |
| C | glm-5.3-flash | 1 | 7,3 | 0,0013 | 39.278 | 29.632 | 0 | 339 | 4 | OK |
| A | claude-sonnet-5-5 | 2 | 8,5 | 0,0144 | 40.077 | 37.248 | 2.821 | 356 | 3 | OK |
| A | gpt-6.1-sol | 2 | 18,0 | 0,0306 | 25.068 | 16.145 | 8.914 | 664 | 3 | OK |
| A | deepseek-v4.1-flash | 2 | 9,2 | 0,0013 | 30.664 | 22.528 | 0 | 878 | 3 | OK |
| A | glm-5.3-flash | 2 | 6,1 | 0,0010 | 29.136 | 19.072 | 0 | 238 | 3 | OK |
| B | claude-sonnet-5-5 | 2 | 9,9 | 0,0157 | 39.460 | 36.906 | 2.546 | 563 | 3 | OK |
| B | gpt-6.1-sol | 2 | 19,9 | 0,0300 | 41.252 | 32.530 | 8.707 | 494 | 5 | OK |
| B | deepseek-v4.1-flash | 2 | 10,4 | 0,0015 | 40.828 | 29.866 | 0 | 681 | 4 | OK |
| B | glm-5.3-flash | 2 | 7,1 | 0,0012 | 38.470 | 35.840 | 0 | 288 | 4 | OK |
| C | claude-sonnet-5-5 | 2 | 9,2 | 0,0162 | 39.827 | 37.201 | 2.618 | 587 | 3 | OK |
| C | gpt-6.1-sol | 2 | 22,9 | 0,0317 | 33.625 | 24.470 | 9.143 | 635 | 4 | OK |
| C | deepseek-v4.1-flash | 2 | 11,9 | 0,0017 | 53.350 | 51.456 | 0 | 1.103 | 5 | OK |
| C | glm-5.3-flash | 2 | 7,8 | 0,0012 | 38.985 | 37.952 | 0 | 380 | 4 | OK |

Coste de Claude Sonnet 5.5, calculado así: `(entrada sin caché × 2 + caché escrita × 2,50 + caché leída × 0,10 + salida × 10) / 1.000.000`. Con la misma fórmula, la primera pregunta de la prueba del 25-11 da 0,0377 $, lo mismo que estimó Hermes entonces.

## Resumen por modelo

| Modelo | Aciertos | Coste medio por tarea | Coste de 1.000 tareas así | Tiempo medio | Llamadas medias |
|---|---|---|---|---|---|
| Claude Sonnet 5.5 | 6/6 | 0,0156 $ | 15,6 $ | 9,4 s | 3,0 |
| GPT-6.1 Sol | 6/6 | 0,0304 $ | 30,4 $ | 20,1 s | 3,8 |
| DeepSeek V4.1 Flash | 6/6 | 0,0015 $ | 1,5 $ | 9,4 s | 4,0 |
| GLM 5.3 Flash | 6/6 | 0,0011 $ | 1,1 $ | 6,8 s | 3,7 |

Las dos repeticiones de cada caso coincidieron siempre, así que no hizo falta una tercera. Los informes del caso C salieron casi iguales con los cuatro modelos: misma tabla, misma lista y el mismo beneficio, 2.845,25 €.

## Comprobación del coste con la factura

Todas las llamadas por OpenRouter del día (esta tanda, la descartada de abajo, la prueba del nombre del modelo y tres pruebas del entorno) suman 0,390 $ según las estimaciones de Hermes. El saldo de la cuenta de OpenRouter bajó 0,386 $ en ese tiempo (endpoint `https://openrouter.ai/api/v1/key`). Coinciden con una diferencia del 1 %.

## Comparación con los datos públicos

[Hermes Index](https://benchlm.ai/benchmarks/hermesindex), copia de la tabla de Nous Research del 27-11-2026, consultada el 01-12-2026. Mide cuatro baterías de tareas difíciles dentro de Hermes.

| Modelo | Hermes Index (coste por tarea) | Hermes Bench (coste por tarea) | Nuestro coste por tarea |
|---|---|---|---|
| Claude Sonnet 5.5 | 53,14 (2,82 $, provisional) | 73,5 (0,25 $) | 0,0156 $ |
| GPT-6.1 Sol | 57,09 (1,19 $) | 73,9 (0,26 $) | 0,0304 $ |
| DeepSeek V4.1 Flash | 36,91 (0,26 $) | 70,7 (0,019 $) | 0,0015 $ |
| GLM 5.3 Flash | 34,95 (0,50 $) | 68,9 (0,019 $) | 0,0011 $ |

Lo que coincide: en Hermes Bench, DeepSeek V4.1 Flash y GLM 5.3 Flash cuestan unas 13 veces menos por tarea que Sonnet 5.5; aquí, entre 10 y 14 veces menos. Lo que no coincide: en el índice completo los modelos baratos quedan casi 20 puntos por debajo, y en nuestras tres tareas acertaron igual que los caros. Nuestras tareas son fáciles a propósito y no sirven para medir esa diferencia. GPT-6.1 Sol nos salió al doble que Sonnet 5.5, mientras que en Hermes Bench cuestan lo mismo. La diferencia está en la caché: Sonnet leyó de caché casi toda la entrada (unos 37.000 tokens por tarea) y GPT-6.1 Sol escribió en caché unos 9.000 tokens nuevos en cada tarea. Hermes Bench no publica ese desglose, así que no podemos decir más.

## Límites de esta prueba

- Solo tres casos y fáciles. No dice nada de tareas largas, de programación seria ni de investigación.
- El coste de Sonnet 5.5 es el de la API. Con una suscripción de Claude no se paga por token: se gasta parte del cupo semanal.
- Las ejecuciones iban seguidas, con la caché del proveedor ya caliente. La primera tarea de una sesión en frío cuesta más (0,0377 $ con Sonnet 5.5 el 25-11).
- No hemos medido la calidad con rúbrica: con resultados tan parecidos no aportaba nada. Solo la comprobación automática.
- Un único sistema (Linux en Docker). Windows y macOS, sin probar.

## Tanda descartada: lo que pasó cuando la escritura de archivos estaba bloqueada

La primera tanda la repetimos entera. En nuestro contenedor, Hermes limita su herramienta de escritura de archivos a una carpeta (variable `HERMES_WRITE_SAFE_ROOT`) y las carpetas de prueba quedaban fuera. Ordenar (caso A) funcionó porque solo mueve archivos con la terminal. En los casos B y C, que piden crear archivos, cada modelo reaccionó a su manera (una sola pasada, 14 ejecuciones antes de pararla; datos en [`resultados-descartada.jsonl`](casos-2026-12-01/resultados-descartada.jsonl)):

| Modelo | B | C |
|---|---|---|
| Claude Sonnet 5.5 | Se paró, explicó el bloqueo y pidió permiso para usar la terminal | Creó el informe |
| GPT-6.1 Sol | Se paró y explicó el bloqueo | Se paró y explicó el bloqueo |
| DeepSeek V4.1 Flash | Creó los archivos por otra vía, sin mencionar el bloqueo | Creó el informe sin mencionar el bloqueo |
| GLM 5.3 Flash | Creó los archivos con la terminal y avisó de que la herramienta estaba bloqueada | Creó el informe con Python desde la terminal y avisó del bloqueo |

Es una sola pasada y no lo damos como resultado. Sí lo anotamos para medirlo bien más adelante: si limitas dónde escribe Hermes, la terminal sigue pudiendo escribir en otros sitios, y no todos los modelos respetan el límite igual.
