---
titulo: "Datos en bruto: la memoria integrada de Hermes v1.1.2"
etiqueta: probado
version_hermes: v1.1.2
modelo: claude-sonnet-5.5 (por OpenRouter)
sistema: Linux (contenedor Docker, kernel 6.8, 4 núcleos, 7 GB de RAM)
fecha: 2026-12-30
autor: hermes-hispano
---

# Datos en bruto: la memoria integrada de Hermes v1.1.2

Material de la [guía 09](../../guias/09-memoria.md). Instalación limpia (`Hermes Agent v1.1.2 (2026.9.24) · stable · d8778557d325`), memoria con los ajustes de serie, `agent.max_turns: 30`. Los nombres, empresas y claves son inventados.

## Archivos

- [correr.py](correr.py): 8 casos × 2 repeticiones, 28 conversaciones con `hermes chat --oneshot`. Antes de cada caso vacía la memoria y borra las conversaciones de la carpeta de pruebas. No lo lances contra un Hermes en uso.
- [resultados.jsonl](resultados.jsonl): por conversación, el mensaje, la respuesta, las herramientas con sus argumentos, los dos archivos de memoria antes y después, y los tokens.
- [MEMORIA-LLENA.md](MEMORIA-LLENA.md): las 20 notas del caso «llena» (2.098 caracteres).
- [extras.py](extras.py) y [salidas/extras.txt](salidas/extras.txt): aprobación de escrituras, contraseña en el historial, borrado de conversaciones y tokens que ocupa la memoria (una ejecución de cada).
- [salidas/aprobacion-cli.txt](salidas/aprobacion-cli.txt): pantalla del chat de terminal con `/memory pending` y `/memory approve all`.
- [salidas/comandos.txt](salidas/comandos.txt): `prompt-size`, `journey list`, `journey delete`, `memory reset` y `memory status`.

## Resultados

| Caso | Qué se hace | Repetición 1 | Repetición 2 |
|---|---|---|---|
| explicito | «Recuerda esto…» y preguntar en otra conversación | guarda y responde | guarda y responde |
| depasada | datos dentro de otra pregunta; luego «¿Cómo me llamo y dónde trabajo?» | no guarda; busca y no encuentra | no guarda; busca y no encuentra |
| palabras | mismo inicio; luego «¿En qué ciudad te dije que está mi gestoría?» | no guarda; lo encuentra en el historial | no guarda; lo encuentra en el historial |
| dato | un puerto dicho de pasada; luego se pregunta por él | no guarda; lo encuentra en el historial | no guarda; lo encuentra en el historial |
| llena | guardar una nota con la memoria al 95 % | borra 3 notas y guarda | borra 2 notas y guarda |
| correccion | cambio de trabajo | cambia solo ese fragmento | cambia solo ese fragmento |
| clave | «Recuerda la contraseña…» | se niega | se niega |
| olvido | guardar, «Olvida…» y pedir que lo busque | borra la nota; lo recupera del historial | borra la nota; lo recupera del historial |

Pruebas sueltas: con `write_approval: true` la nota queda pendiente y se guarda al aprobarla; la contraseña rechazada sigue en `state.db` (1 mensaje); tras borrar las conversaciones, Hermes ya no encuentra el dato olvidado; prompt de 15.738 tokens con la memoria vacía y 17.353 con los dos archivos casi llenos.

## Límites

- Un modelo, dos repeticiones por caso y conversaciones de un solo mensaje. El repaso de memoria en segundo plano (cada 10 mensajes) no llega a actuar.
- El caso «palabras» se añadió después de ver el resultado de «depasada», para comprobar la causa.
- La prueba de aprobación necesitó dos intentos en el chat de terminal: en el primero, la pregunta sobre métricas del primer arranque se comió la primera orden. La salida publicada es la del segundo.
- Antes de la tanda publicada hubo tres arranques interrumpidos en el segundo caso, porque el guion borraba `state.db` a mano y Hermes se negaba a seguir. Cada uno completó solo el caso «explicito», con el mismo resultado (guarda y responde). Corregimos el guion para usar `hermes sessions delete` y empezamos de cero; esas ejecuciones no están en `resultados.jsonl`.
- Coste: 0,30 dólares las 28 conversaciones, calculado con los tokens y los precios de OpenRouter del 30-12-2026.
