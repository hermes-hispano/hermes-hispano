---
titulo: "Hermes frente a un bucle mínimo en ORGWorld: comentario al estudio y prueba de la búsqueda de herramientas"
etiqueta: probado
version_hermes: v1.0.7
modelo: modelo falso con guion fijo (sin coste) para medir lo que recibe el modelo; claude-sonnet-5-5 para 4 ejecuciones con petición en español
sistema: Linux (contenedor Docker, kernel 6.8)
fecha: 2026-12-18
autor: hermes-hispano
---

# Hermes frente a un bucle mínimo en ORGWorld: comentario al estudio y prueba de la búsqueda de herramientas

Comentamos [«ORGWorld: Benchmarking AI Agents as Collaborative Coworkers in Realistic Company Environments»](https://arxiv.org/abs/2612.04464), de Yingpeng Ma y otros trece autores, enviado a arXiv el 02-12-2026, junto con la [página de resultados en detalle](https://orgworld.2act.ai/blog/results-in-detail) del mismo equipo. Leímos ambos el 18-12-2026. El estudio no trata de Hermes, pero dedica un apartado a compararlo con un bucle de agente mínimo, y Hermes sale perdiendo con los tres modelos probados. Como el resultado ha circulado en resúmenes de segunda mano, explicamos qué se midió exactamente y hemos reproducido en el laboratorio la pieza de Hermes que el estudio señala: la búsqueda de herramientas. Scripts y datos en bruto: [`casos-2026-12-18-busqueda-herramientas`](../laboratorio/casos-2026-12-18-busqueda-herramientas/).

## Qué mide ORGWorld

ORGWorld simula 56 jornadas de oficina de nueve horas en una misma empresa ficticia. Cada jornada tiene nueve sistemas de negocio (correo, chat, CRM, documentos y otros), un manual interno de 29 documentos y unas 18.600 palabras, y 15 compañeros simulados que responden según un guion. El agente debe atender peticiones que llegan a lo largo del día sin decir qué procedimiento aplicar y, a la vez, coordinar un proyecto entre departamentos que vence a las 18:00. Una jornada cuenta como resuelta solo si se cumplen todas las comprobaciones obligatorias (unas 39 de media) y no se produce ninguna acción prohibida, como mandar datos confidenciales al canal equivocado o aprobar un gasto que el manual manda rechazar. La corrección la hace un programa que mira el estado final de los sistemas, nunca lo que el modelo dice haber hecho.

El experimento principal enfrenta a 18 modelos con un mismo bucle mínimo: un mensaje de sistema de seis líneas, 106 herramientas y el historial completo en cada turno, sin compresión. Claude Fable 5.2 resuelve 39 de 56 jornadas (69,6 %) y trece modelos se quedan por debajo del 20 %. Llama la atención la distancia entre cumplir casi todo y cumplirlo todo: la mediana de comprobaciones superadas es del 84,9 %, pero la de jornadas completas es del 9,8 %. Los propios autores atribuyen el 35 % de las causas de fallo de la parte de asistencia a trabajo que nadie anuncia, como una fila nueva en una hoja o una fecha de renovación que ya estaba en los registros.

## Lo que dice de Hermes

En el apartado 4.4 los autores toman 10 de las 56 jornadas y tres modelos de pesos abiertos (Kimi-K3.1-Pro, MiniMax-M3.1-Flash y DeepSeek-V4.1-Flash-1017) y repiten cada jornada tres veces con cinco configuraciones. Tres son variantes del bucle mínimo y dos son Hermes, con la búsqueda de herramientas activada (lo que trae por defecto) y desactivada. Usaron el commit `e2fb450` de Hermes, del 16-11-2026, anterior a la v1.0.0, con las 106 herramientas de ORGWorld, las herramientas propias de lista de tareas y delegación, un límite de contexto de un millón de tokens y compresión a partir de 500.000.

| Configuración | Kimi-K3.1-Pro | MiniMax-M3.1-Flash | DeepSeek-V4.1-Flash-1017 |
|---|---|---|---|
| Bucle mínimo | 18/30 · 96,8 % | 4/30 · 77,0 % | 3/30 · 82,8 % |
| Hermes con búsqueda (por defecto) | 10/30 · 88,7 % | 0/30 · 54,5 % | 0/30 · 82,4 % |
| Hermes sin búsqueda | 6/30 · 89,0 % | 0/30 · 68,8 % | 2/30 · 79,9 % |

*Jornadas resueltas de 30 y media de comprobaciones superadas. Datos de la tabla 7 del artículo.*

La conclusión de los autores es prudente: en ORGWorld, ni añadir un marco de agente ni reducir el número de herramientas mejora el resultado de forma fiable. Hermes no ayuda a ninguno de los tres modelos a resolver más jornadas.

## Cómo leer ese resultado

A nuestro juicio, el dato es serio y la dirección es coherente: con ningún modelo mejora Hermes al bucle mínimo. Pero la muestra es pequeña y conviene no estirarla. Las 30 ejecuciones de cada casilla son 10 jornadas repetidas tres veces, de modo que no son 30 observaciones independientes. Aun tratándolas como si lo fueran, el intervalo de Wilson al 95 % para 18 de 30 va del 42 % al 75 %, y el de 10 de 30, del 19 % al 51 %: se tocan. Con MiniMax y DeepSeek ambas configuraciones resuelven casi nada, y la diferencia útil está en las comprobaciones superadas.

Hay además diferencias de montaje que el artículo menciona sin medir su efecto. Una ejecución del bucle mínimo que llega al tope de llamadas se reanuda con un tope mayor; una de Hermes no puede reanudarse y empieza de cero. El artículo no dice cuántas ejecuciones de Hermes tuvieron que reiniciarse. Tampoco separa qué parte de la diferencia se debe a lo que Hermes añade al contexto (su propio mensaje de sistema y sus herramientas) y qué parte a la búsqueda de herramientas. Y la versión probada es anterior a la v1.0.0: desde ese commit, el archivo que implementa la búsqueda (`tools/deferral.py`) ha recibido 14 cambios, entre ellos uno del 04-12 que repara llamadas mal formadas a `tool_call` en vez de rechazarlas. Si eso cambia el resultado, no lo sabemos.

Por último, el estudio es solo en inglés y con una única empresa simulada, cosa que los autores declaran como límite.

## Lo que hemos medido

La búsqueda de herramientas es el mecanismo con el que Hermes oculta herramientas para no mandarlas todas al modelo en cada petición. Las herramientas MCP (las que llegan de servidores externos, como las 106 de ORGWorld) y unas pocas propias quedan detrás de tres herramientas puente: `tool_search` para buscarlas, `tool_describe` para ver sus parámetros y `tool_call` para invocarlas. Queríamos ver qué recibe el modelo en cada caso.

Montamos un servidor MCP con 106 herramientas inventadas en nueve sistemas de empresa, que no hacen nada salvo responder «REGISTRO_CREADO id=42», y un modelo falso con un guion fijo cuya única tarea es crear un registro en el CRM con `crm_create_record`. Si ve la herramienta, la llama; si solo ve los puentes, la busca y la invoca por `tool_call`. El modelo falso no cuesta nada y apunta cada petición que le manda Hermes. Probamos la v1.0.7 en tres configuraciones, con tres rondas cada una; las tres rondas dieron los mismos bytes.

| Configuración | Herramientas en cada petición | De ellas MCP | Bytes de definiciones | Peticiones hasta acabar | Bytes enviados en total |
|---|---|---|---|---|---|
| Por defecto (búsqueda activa) | 18 | 0 | 40.049 | 3 | 144.939 |
| Búsqueda desactivada | 127 | 106 | 102.410 | 2 | 211.953 |
| Búsqueda activa sin catálogo | 18 | 0 | 30.071 | 3 | 115.077 |

Con la configuración por defecto, ninguna de las 106 herramientas aparece en la lista que recibe el modelo. Recibe 15 herramientas propias de Hermes y los tres puentes, y las 112 ocultas (las 106 MCP y seis propias, entre ellas `todo_list`) figuran como un catálogo de texto dentro de la descripción de `tool_search`, con el nombre y la primera frase de cada una (10.973 bytes). Las definiciones pasan de 102.410 a 40.049 bytes, un 61 % menos; contando cuatro caracteres por token, que es la regla aproximada que usa el propio Hermes, son unos 25.600 tokens frente a unos 10.000 en cada petición.

El precio de ese ahorro es la indirección. Para usar una herramienta oculta la primera vez hacen falta dos pasos en lugar de uno, y la herramienta encontrada no se incorpora a la lista: durante toda la tarea el modelo siguió recibiendo las mismas 18, de modo que cada llamada posterior también tiene que ir envuelta en `tool_call` con el formato `{"calls": [{"name": ..., "arguments": ...}]}`. El resultado de la búsqueda trae el nombre, la descripción y los parámetros obligatorios, pero no el esquema completo, que exige otra llamada a `tool_describe`. En nuestra prueba, Claude Sonnet 5.5 lo manejó sin tropiezos (lo contamos más abajo); para un modelo más débil, cada envoltorio es una ocasión más de equivocarse. Que la peor cifra de ORGWorld sea la de MiniMax con la búsqueda activa (54,5 % frente a 68,8 % sin ella) encaja con esa explicación, pero es una inferencia nuestra y no la hemos medido.

Tampoco vale como explicación completa: sin búsqueda, Hermes también quedó por debajo del bucle mínimo con Kimi (6 de 30 frente a 18), así que parte de la diferencia tiene otro origen que el estudio no aísla.

Un detalle del commit que probó ORGWorld: allí `todo_list` ya estaba en la lista de herramientas propias que se ocultan por defecto. La lista de tareas de Hermes llegaba al modelo detrás del puente, salvo que los autores cambiaran esa opción, cosa que el artículo no dice.

## La búsqueda y el español

Al revisar el código del buscador (`tools/tool_search_catalog.py`) vimos que reduce las palabras con el lematizador inglés de Snowball y que solo devuelve una herramienta si la consulta cubre al menos el 34 % del peso de sus términos. Lo comprobamos con el modelo falso: las consultas «crear registro en el CRM», «dar de alta cliente Acme» y «registro» no encuentran nada, y Hermes responde «No match. Do not rephrase.». La respuesta marca como no encontradas todas las palabras de cada consulta. La misma petición en inglés, «crm create record», encuentra la herramienta en primer lugar.

Para ver si un modelo real llega a buscar en español, lanzamos cuatro veces a Claude Sonnet 5.5 con la petición en español «Crea en el CRM un registro para la empresa Acme en fase Lead». Con el catálogo visible (dos ejecuciones), no llegó a usar `tool_search`: leyó el nombre exacto en el catálogo y fue directo a `tool_describe`. Sin catálogo (otras dos), buscó en inglés («CRM create company record»). Las cuatro crearon el registro. Con este modelo, por tanto, el problema no apareció. Con otros modelos, y con herramientas que tengan nombres y descripciones en español, no lo hemos comprobado. El riesgo es real en un caso concreto: cuando hay tantas herramientas que el catálogo no cabe en su presupuesto (4.000 tokens como máximo por defecto) y Hermes lo reduce a nombres o lo quita, el modelo depende de la búsqueda.

## Qué recomendamos

Para quien conecte a Hermes muchos servidores MCP con un modelo modesto, la búsqueda de herramientas es lo primero que probaríamos a desactivar, midiendo con sus propias tareas:

```yaml
tools:
  tool_search:
    enabled: "off"
```

El coste es mandar todas las definiciones en cada petición; con caché de prompts parte de ese coste se abarata, pero no lo hemos medido. Con Kimi-K3.1-Pro, el modelo más capaz de los tres que ORGWorld probó con Hermes, la búsqueda activa salió algo mejor que desactivada (10 jornadas frente a 6), y Sonnet 5.5 la usó bien en nuestra prueba: con modelos de ese nivel no vemos motivo para cambiar la opción por defecto.

Si las herramientas MCP propias tienen nombres o descripciones en español, conviene añadir también los términos en inglés en la descripción, porque es lo que el buscador sabe emparejar. Y quien piense usar Hermes para trabajo largo de oficina guiado por un manual debería tomar ORGWorld como aviso y probar con sus propias tareas antes de confiar en que el marco añade fiabilidad.

Las cuatro ejecuciones con Claude costaron unos 0,16 $ a precio de API según Hermes, pagados con la cuenta de Claude del laboratorio; el resto se hizo con el modelo falso, sin coste.
