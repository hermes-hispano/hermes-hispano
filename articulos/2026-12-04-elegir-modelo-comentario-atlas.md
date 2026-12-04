---
titulo: "Elegir modelo en Hermes: comentario al capítulo 5 de la guía de Hermes Atlas"
etiqueta: probado
version_hermes: v0.23.6
modelo: servidor local simulado (compatible con OpenAI), sin modelo de pago
sistema: Linux (contenedor Docker, kernel 6.8, 4 núcleos, 7 GB de RAM)
fecha: 2026-12-04
autor: hermes-hispano
---

# Elegir modelo en Hermes: comentario al capítulo 5 de la guía de Hermes Atlas

Comentamos el capítulo 5, «Pick your model», de [Hermes Agent: The Complete Beginner's Guide](https://hermesatlas.com/guide), de Kevin Simback (Hermes Atlas), en la versión actualizada el 04-12-2026 y leída ese mismo día. Hemos reproducido en nuestro laboratorio la parte que se puede medir sin gastar: lo que hace Hermes v0.23.6 cuando el servidor local ofrece una ventana de contexto pequeña. Lo demás lo contrastamos con el Hermes Index de Nous Research y con nuestra prueba de coste del 01-12.

## Qué dice el capítulo

La tesis es sencilla y, a nuestro juicio, correcta en lo esencial. Hermes delega en el modelo la llamada a herramientas, la planificación y la escritura de habilidades, de modo que, si la primera sesión parece torpe o lenta, la causa suele ser el modelo elegido. El autor desaconseja los modelos locales pequeños (8.000 millones de parámetros o menos) y los modelos antiguos para trabajo con herramientas, y recoge lo que llama el consenso de la comunidad: modelo de primera línea para el trabajo real y modelo local para experimentar. Acompaña una tabla que clasifica cada familia por nivel de precio (de «$» a «$$$») y por calidad de llamada a herramientas con adjetivos («Excellent», «Good», «Poor»). Para quien use Ollama advierte de una trampa: Hermes necesita una ventana de 64.000 tokens, Ollama arranca con 4.000 y, si no se sube, las llamadas a herramientas fallan «en silencio». Cierra recomendando la suscripción de Nous Portal como la vía más cómoda.

## Lo que hemos medido: la ventana de contexto

La ventana de contexto es la cantidad máxima de tokens (entrada y salida juntas) que el modelo puede atender en una llamada. Para comprobar qué hace Hermes con ventanas pequeñas sin depender de una tarjeta gráfica, montamos un servidor mínimo compatible con la API de OpenAI que anuncia la ventana que le indicamos, responde «OK» y anota qué le llega. Lanzamos `hermes -z "Responde solo OK"` con Hermes v0.23.6 recién instalado, una carpeta de configuración nueva por ejecución y la memoria desactivada. Scripts y salidas en bruto: [`casos-2026-12-04-contexto`](../laboratorio/casos-2026-12-04-contexto/).

| Ventana anunciada | ¿Llega alguna petición al modelo? | Lo que ve el usuario | Código de salida |
|---|---|---|---|
| 4.096 | No | «This conversation has grown too long for me to read all at once. Use /compress…» | 2 |
| 32.768 | No | El mismo mensaje | 2 |
| 63.999 | No | El mismo mensaje | 2 |
| 64.000 | Sí | OK | 0 |
| 65.536 | Sí | OK | 0 |
| 4.096 con `model.ollama_num_ctx: 65536` en la configuración | Sí, con `options.num_ctx: 65536` | OK | 0 |

De la tabla salen tres matices al texto de Atlas.

El primero es que en v0.23.6 Hermes avisa del fallo, aunque con un mensaje que despista. Por debajo de 64.000 tokens, el límite exacto que da la [documentación de proveedores de Hermes](https://hermes-agent.nousresearch.com/docs/integrations/providers), Hermes se niega a enviar nada. Lo que aparece en pantalla habla de una conversación demasiado larga y sugiere `/compress`, cuando el usuario solo ha escrito una frase. La explicación completa, con la ventana detectada, el mínimo y cómo arreglarlo en llama.cpp, vLLM y Ollama, queda en `~/.hermes/logs/errors.log`. La documentación oficial dice que el rechazo nombra la ventana servida; en el modo `-z` que probamos, eso solo ocurre en el registro. Quien se encuentre ese aviso en su primer mensaje con un modelo local debería mirar primero ese archivo.

El segundo matiz es que Ollama no arranca siempre con 4.000 tokens. Según su [documentación](https://docs.ollama.com/context-length) (consultada el 04-12-2026), el valor por defecto depende de la memoria de la tarjeta gráfica: 4.000 tokens por debajo de 24 GB, 32.000 entre 24 y 48 GB y 256.000 a partir de 48 GB. Nuestra fila de 32.768 muestra que el tramo intermedio también queda por debajo del mínimo de Hermes, de modo que el aviso de Atlas se queda corto: afecta también a quien tiene una tarjeta de 24 a 48 GB.

El tercero es el único caso en que sí puede haber un fallo silencioso. Si en la configuración se declara `model.ollama_num_ctx` con 64.000 tokens o más, Hermes da por buena la cifra aunque el servidor anuncie 4.096, y envía la petición a la ruta compatible con OpenAI (`/v1/chat/completions`) con el campo `options.num_ctx`. La propia documentación de Hermes advierte de que en Ollama la ventana no se puede cambiar por esa API, solo al arrancar el servidor o en un Modelfile. Si el servidor ignora ese campo, el usuario habrá apagado la comprobación sin ampliar la ventana. No lo hemos comprobado con un Ollama real, así que lo dejamos como inferencia a partir de dos textos oficiales.

Queda la pregunta de por qué hace falta tanto contexto. La primera petición de nuestra prueba pesó 34.104 bytes antes de que el modelo dijera nada: 7.293 caracteres de instrucciones de sistema y 17 herramientas cuya descripción ocupa 27.332 bytes, el 80 % del total. Con la regla aproximada de cuatro caracteres por token son unos 8.500 tokens (no lo tokenizamos). En nuestra [prueba de coste del 01-12](../laboratorio/2026-12-01-coste-por-tarea-4-modelos.md), una tarea sencilla consumió entre 25.000 y 53.000 tokens de entrada repartidos en tres a cinco llamadas. Con 4.000 tokens no cabe ni la primera llamada, y con 32.000 la sesión se queda sin sitio a las pocas vueltas.

## Lo que dicen los datos públicos sobre la tabla de modelos

La tabla de Atlas ordena por precio del token, y ese criterio engaña cuando lo que se paga es la tarea. El [Hermes Index](https://benchlm.ai/benchmarks/hermesindex) de Nous Research (instantánea del 02-12-2026, copia de BenchLM consultada el 04-12-2026) mide la puntuación media en cuatro baterías ejecutadas dentro de Hermes y el coste medio por tarea. GLM-5.3, de la familia que Atlas marca como la opción barata de primera línea, saca 39,23 puntos a 3,78 $ por tarea, mientras que GPT-6.1 Sol saca 57,09 a 1,19 $. La diferencia sale de los tokens que necesita cada modelo para terminar la tarea. En la parte baja del índice, DeepSeek V4.1 Flash (36,91 a 0,26 $), Hy4 preview (41,03 a 0,27 $) y Haiku 5.5 (37,00 a 0,49 $) dan una relación entre puntuación y coste que la tabla de Atlas no permite ver.

Tampoco los adjetivos sobre llamada a herramientas se sostienen sin matices. En Hermes Bench, la batería propia de Nous, los modelos citados quedan entre 68,9 (GLM-5.3-Flash) y 76,7 puntos (Claude Opus 5.5). Las distancias grandes aparecen en TerminalBench 4, con tareas largas de terminal, donde Opus 5.5 saca 54,0 y DeepSeek V4.1 Flash 17,5. En nuestra prueba del 01-12, con tres tareas cotidianas (ordenar una carpeta, un script pequeño y un informe con seis condiciones), las 24 ejecuciones de los cuatro modelos pasaron la comprobación automática, con un coste por tarea entre 0,0011 $ (GLM 5.3 Flash) y 0,0304 $ (GPT-6.1 Sol). La recomendación de usar un modelo de primera línea para el trabajo real es razonable para tareas largas y abiertas; para tareas cortas y bien definidas, nuestros datos no la justifican.

Sobre Nous Portal no tenemos nada que añadir: no hemos podido consultar sus precios (la página devolvió un error 429 el 04-12-2026) y la afirmación de que la mayoría acaba usándolo no viene acompañada de datos.

## Qué cambia para quien usa Hermes en español

El Hermes Index y Hermes Bench se ejecutan con tareas en inglés, y no conocemos ninguna medición publicada en español. Nuestras pruebas del 01-12 se hicieron con instrucciones en español y no vimos diferencias de acierto entre modelos, pero tres tareas no permiten generalizar. Hasta que haya más datos, conviene leer las clasificaciones públicas como una referencia de capacidad general y comprobar el modelo elegido con dos o tres tareas propias antes de dejarlo trabajando solo.

## Qué recomendamos

Con un modelo local, lo primero es mirar la columna CONTEXT de `ollama ps` antes de conectar Hermes y, si no llega a 64.000, arrancar Ollama con `OLLAMA_CONTEXT_LENGTH=64000`. Si el primer mensaje devuelve el aviso de conversación demasiado larga, la causa está en `~/.hermes/logs/errors.log`. El ajuste `model.ollama_num_ctx` solo debe usarse cuando el servidor sirve de verdad esa ventana.

Para elegir un modelo de pago, la cifra útil es el coste por tarea y no el precio por millón de tokens. Lo explicamos con nuestras mediciones en la [guía 04](../guias/04-cuanto-cuesta-cada-modelo.md).

## Lo que no hemos comprobado

- El comportamiento con un Ollama real, en particular si su API compatible con OpenAI respeta `options.num_ctx`.
- Si el mensaje en pantalla es más claro en el modo interactivo o en el escritorio; solo probamos `hermes -z`.
- Los precios y planes de Nous Portal.
