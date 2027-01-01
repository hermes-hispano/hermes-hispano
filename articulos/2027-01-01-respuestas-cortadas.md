---
titulo: "Cuando Hermes corta una respuesta a la mitad: comentario al estudio de Zabaleta y Lin, y prueba en v1.1.2"
etiqueta: probado
version_hermes: v1.1.2 (paquete 2026.9.24, commit d8778557d325) y PR #180977 (commit 40869275ea)
modelo: mistral-small-3.2-24b, llama-3.3-70b y qwen4-35b-a3b (OpenRouter)
sistema: Linux (laboratorio aislado, instalación oficial, kernel 6.8)
fecha: 2027-01-01
autor: hermes-hispano
---

# Cuando Hermes corta una respuesta a la mitad: comentario al estudio de Zabaleta y Lin, y prueba en v1.1.2

Comentamos [«Bypass, Dampen, or Amplify: The Turn-Start Reset for Mechanistic Control of Interrupted Generation»](https://arxiv.org/abs/2612.47611), de Miguel Zabaleta y Baihan Lin, enviado a arXiv el 30-12-2026 y leído el 01-01-2027. Uno de sus experimentos se hizo con Hermes v0.14.0, y Zabaleta ha propuesto el cambio correspondiente en el [PR #180977](https://github.com/NousResearch/hermes-agent/pull/180977), que sigue abierto a día de hoy. Hemos repetido la comparación a pequeña escala con la versión estable actual, v1.1.2, y con el código del PR. Scripts y datos en bruto: [`casos-2027-01-01-respuestas-cortadas`](../laboratorio/casos-2027-01-01-respuestas-cortadas/).

## Qué ocurre al llegar al límite de salida

Todo modelo tiene un tope de tokens por respuesta. Cuando lo alcanza, el proveedor devuelve lo escrito hasta ese punto con la marca `finish_reason: "length"`, y el texto puede terminar en mitad de una palabra. El programa que lo usa tiene entonces dos maneras de pedir el resto. En el turno cerrado, da por terminado el mensaje del asistente y añade uno de usuario que pide seguir. En el turno abierto, reenvía la conversación con el borrador como último mensaje, sin cerrar, y el modelo escribe el token siguiente.

Hermes usa la primera. El mensaje que añade en v1.1.2 dice, en inglés: «Your previous response was truncated by the output length limit. Continue exactly where you left off». Es la misma frase que enviaba v0.14.0.

El estudio sostiene que abrir un turno nuevo provoca en el modelo una especie de reinicio y que por eso pierde el hilo del borrador. Los autores modificaron Hermes v0.14.0 para continuar en el turno abierto y midieron 50 problemas de programación de HumanEval+ con 11 modelos de pesos abiertos: el acierto medio pasó del 43,8 % al 75,3 %, con mejora en los once. Entre los límites que reconocen están el tamaño de la muestra y que la ganancia real depende de cuántas respuestas se corten.

## Cómo lo medimos

Tomamos los 12 problemas de HumanEval con la solución oficial más larga y los pasamos por Hermes v1.1.2, con el enunciado del problema en inglés y nuestra instrucción en español, dos veces por modelo. Un puente entre Hermes y OpenRouter fijaba en 100 tokens el tope de la primera respuesta y dejaba pasar las demás sin cambios. El corte es, por tanto, real pero provocado, y mucho más temprano de lo habitual. De 72 ejecuciones se cortaron 59. Con esos mismos borradores pedimos después la continuación en turno abierto y, como referencia, la respuesta sin tope.

Cada texto final se sometió a las pruebas automáticas del problema. El criterio favorece a Hermes: se da por bueno si funciona el texto entero o cualquiera de los bloques de código que contenga.

## Resultados

Mistral y Llama permiten comparar las dos formas, porque el proveedor elegido para cada uno acepta el turno abierto. Son 39 borradores cortados:

| Forma de terminar la respuesta | Mistral Small 3.2 | Llama 3.3 70B | Total |
|---|---|---|---|
| Hermes v1.1.2 (turno cerrado) | 12/24 | 1/15 | 13/39 |
| Mismos fragmentos, unidos sin añadir nada | 12/24 | 3/15 | 15/39 |
| Turno abierto | 13/24 | 9/15 | 22/39 |
| Respuesta sin corte | 15/24 | 9/15 | 24/39 |

El turno abierto queda cerca de lo que el modelo consigue sin corte. Gana a Hermes en 13 borradores y pierde en 4. La diferencia se explica sobre todo por código que ni siquiera se puede leer: 17 de los 26 fallos de Hermes son errores de sintaxis o de sangrado, frente a 1 de los 17 del turno abierto.

Un caso de Llama lo ilustra. El borrador terminaba en `index1, index2 = index`, y faltaba `2, index1`. Al recibir el mensaje de usuario, el modelo escribió `index2, index1`: retomó la expresión desde el principio de la palabra. En turno abierto escribió `2, index1` y la función pasó las pruebas.

Después instalamos aparte el código del PR #180977 y repetimos los 12 problemas con ambos modelos, dos veces. Hermes continuó en el turno abierto en los 38 cortes que hubo. Aprobó 24 de 38 (16 de 24 con Mistral y 8 de 14 con Llama) y no dejó ningún error de sintaxis. Los borradores son otros y el PR parte de un código posterior a v1.1.2, de modo que esta cifra no se compara caso a caso con la tabla, pero va en la misma dirección.

Las muestras son pequeñas: 12 problemas repetidos, elegidos por su longitud, y dos modelos. Casi toda la ventaja procede de Llama. Coincidimos con el estudio en el sentido del efecto; su tamaño no queda establecido con nuestros datos.

## Un segundo defecto, propio de v1.1.2

Al unir los fragmentos, v1.1.2 inserta un salto de línea cuando ninguno de los dos lados del corte tiene un espacio. Ocurrió en 38 de las 58 uniones que pudimos reconstruir. Si el corte cae dentro de una palabra, un número o una cadena JSON, el salto la parte en dos aunque el modelo haya continuado bien.

El fallo se describió en la [incidencia #169181](https://github.com/NousResearch/hermes-agent/issues/169181) con un JSON que dejaba de ser válido, y se corrigió en la rama principal el 28-12-2026 ([commit 0120fc2](https://github.com/NousResearch/hermes-agent/commit/0120fc2c4f)), horas después de publicarse v1.1.2. Según nuestra segunda fila, esa corrección recupera poco por sí sola: 2 casos de 39.

## Qué le falta al estudio para quien usa Hermes a diario

El turno abierto no está disponible en todas partes. Anthropic [lo rechaza con un error 400](https://platform.claude.com/docs/en/api/errors#prefill-not-supported) desde Claude 4.6, así que con esos modelos el mensaje de usuario es la vía que queda. En OpenRouter depende del proveedor que atienda la petición. Enviamos el mismo borrador a varios, una vez a cada uno:

| Modelo | Sigue donde se cortó | Empieza de nuevo | Error 400 |
|---|---|---|---|
| Mistral Small 3.2 | DeepInfra | | Parasail |
| Llama 3.3 70B | DeepInfra, Parasail, Groq, CoreWeave | Cloudflare | Amazon Bedrock |
| Qwen4 35B A3B | | Wafer, DekaLLM, Pearl Research, Featherless, DeepInfra, Io Net | |

El caso peligroso es el central, porque no hay error que avise: el programa pegaría una respuesta completa detrás de un borrador a medias. Nos parece acertado que el PR, tras una revisión pública, se limite a servidores locales y a los declarados como vLLM, SGLang, llama.cpp o LM Studio. Quien use OpenRouter no notará el cambio aunque se acepte.

Hay también un asunto de idioma. El mensaje que añade Hermes está en inglés y escrito en el propio código (`session_rules/turns.py`). En una de las ejecuciones, Llama respondió en español «No se proporcionó una respuesta previa truncada», y Hermes pegó esa frase al código. No hemos medido si un mensaje en español daría mejor resultado.

## Qué recomendamos

Con v1.1.2, lo primero es saber que el corte puede pasar inadvertido: en modo `-Q`, la respuesta que imprimió Hermes no llevaba ningún aviso en los 59 casos. Si un código o un JSON largo falla por sintaxis, conviene mirar si hay una línea partida o una función que empieza dos veces antes de culpar al modelo.

Para código, JSON o documentos largos, es preferible pedir que el resultado se guarde en un archivo. Cuando el corte cae dentro de una llamada a herramienta, Hermes descarta la llamada incompleta y la repite entera con un tope mayor, sin costura alguna. Lo comprobamos con Qwen4, que en respuesta de texto había dejado 7 errores de sintaxis en 20 cortes: al pedirle un archivo, las 24 llamadas se cortaron, las 24 se repitieron y los 24 archivos quedaron escritos sin errores de sintaxis (16 pasaron las pruebas).

Esa recomendación exige un modelo que use bien las herramientas. Mistral contestó «hecho» sin haber creado el archivo en 19 de 24 intentos, aunque nuestra instrucción, que pedía responder solo esa palabra, pudo favorecerlo. Con Llama, Groq rechazó 21 de las 24 peticiones y la prueba no es válida. Hay que comprobar que el archivo existe.

Quien sirva modelos en su propio equipo debería revisar además el tope de salida del servidor. En nuestras pruebas con un proveedor `custom`, Hermes no envió ningún límite en la primera petición, de modo que decide el servidor. El PR #180977 es el cambio que más interesa a ese público, y lo seguiremos.

El gasto total en OpenRouter fue de unos 0,20 $.
