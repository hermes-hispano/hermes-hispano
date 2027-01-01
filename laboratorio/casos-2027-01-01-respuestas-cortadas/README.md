---
titulo: "Datos en bruto: respuestas cortadas por el límite de salida en Hermes v1.1.2"
etiqueta: probado
version_hermes: v1.1.2 (paquete 2026.9.24, commit d8778557d325) y PR #180977 (commit 40869275ea)
modelo: mistral-small-3.2-24b-instruct (DeepInfra), llama-3.3-70b-instruct (Groq) y qwen4-35b-a3b (Wafer), por OpenRouter
sistema: Linux (laboratorio aislado, instalación oficial, kernel 6.8)
fecha: 2027-01-01
autor: hermes-hispano
---

# Datos en bruto: respuestas cortadas por el límite de salida en Hermes v1.1.2

Material del artículo [«Cuando Hermes corta una respuesta a la mitad»](../../articulos/2027-01-01-respuestas-cortadas.md).

## Archivos

- `problemas.jsonl`: los 12 problemas de [HumanEval](https://github.com/openai/human-eval) (OpenAI, licencia MIT) con la solución oficial más larga.
- `puente.py`: servidor local entre Hermes y OpenRouter. Pone `max_tokens=100` a la primera petición de cada conversación y registra todo.
- `correr.py`: lanza Hermes con cada problema, 2 veces. Con la variable `HERMES` se elige el ejecutable (v1.1.2 o el PR).
- `correr_archivo.py`: la variante que pide guardar el código en un archivo.
- `continuar.py`: con los mismos borradores, pide la continuación en turno abierto y la respuesta sin corte.
- `abierto.py` y `abierto.jsonl`: qué hace cada proveedor con un borrador sin cerrar, con y sin `continue_final_message` y `add_generation_prompt`. Estos dos campos no cambiaron ningún resultado en OpenRouter.
- `evaluar.py`, `resumir.py`: pruebas automáticas y recuento. La solución oficial pasa 12 de 12 y una función vacía, 0 de 12.
- `peticiones*.jsonl`: lo que envió Hermes y lo que recibió. Se ha quitado el mensaje de sistema y la definición de herramientas por tamaño, así que `continuar.py` necesita un registro nuevo para volver a ejecutarse.
- `hermes-*.jsonl`, `archivo-*.jsonl`: salida de Hermes y archivos creados. `continuaciones.jsonl`: turno abierto y sin corte.
- `resultados*.jsonl`: veredicto por ejecución.

## Resultados

Solo respuestas cortadas:

| Modelo | Hermes v1.1.2 | Unión literal | Turno abierto | Sin corte |
|---|---|---|---|---|
| Mistral | 12/24 | 12/24 | 13/24 | 15/24 |
| Llama | 1/15 | 3/15 | 9/15 | 9/15 |
| Qwen4 | 11/20 | 9/19 | no lo admite | 15/20 |

Con el PR #180977: Mistral 16/24 y Llama 8/14. Pidiendo un archivo: Qwen4 16/24, Mistral 3/24 (19 sin archivo), Llama no válida (21 peticiones rechazadas por el proveedor).

## Límites

- El corte a 100 tokens es artificial y temprano.
- Son 12 problemas repetidos 2 veces; las ejecuciones no son independientes.
- «Unión literal» se reconstruye con los fragmentos registrados; no es una ejecución de otra versión. En Qwen4 sale peor que v1.1.2 en dos casos porque el modelo empezó de nuevo y el salto de línea separaba las dos copias.
- El PR se ejecutó con las dependencias instaladas para v1.1.2.
- `evaluar.py` ejecuta código generado como usuario sin privilegios y con una lista corta de módulos permitidos, pero no corta la red.
