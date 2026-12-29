---
titulo: "Preguntar por un fallo en Hermes v1.1.2: cuándo toca los archivos y cuándo no"
etiqueta: probado
version_hermes: v1.1.2
modelo: claude-sonnet-5-5
sistema: Linux (contenedor Docker, kernel 6.8, 4 núcleos)
fecha: 2026-12-29
autor: hermes-hispano
---

# Laboratorio 29-12-2026: preguntar por un fallo en Hermes v1.1.2

Desde la v1.1.2, las instrucciones internas de Hermes dicen que una pregunta sobre algo roto es una petición de arreglarlo. Lo contamos en la [noticia de la versión](../noticias/2026-12-28-v1.1.2.md) sin haber medido su efecto. Lo hemos medido hoy con Claude Sonnet 5.5 y peticiones en español. Ante la pregunta «¿Por qué faltan ventas en el informe de octubre?» y otra del mismo tipo, Hermes modificó el código en las cuatro ejecuciones con el ajuste de serie y en ninguna de las cuatro con `agent.tool_use_enforcement: false`. En los demás casos el ajuste no cambió nada: las quejas («faltan ventas») se arreglaron siempre, y un presupuesto con el total mal sumado quedó intacto siempre.

## Qué se sabía

El cambio procede de la [PR #175144](https://github.com/NousResearch/hermes-agent/pull/175144) de Teknium, fusionada el 25-12-2026 y leída hoy. Añade un bloque titulado «Following through» que pide buscar la causa, corregirla, probar el arreglo y explicarlo después. Cuando lo que se pide es una revisión, una opinión o una explicación, el bloque ordena contestar sin cambiar nada. La PR da 27 fallos arreglados de 40 cuando se plantean como pregunta, frente a 10 de 40 con los dos bloques anteriores, en ocho modelos.

Esas cifras tienen dos huecos que afectan a nuestros lectores. De los modelos Claude, la PR solo probó Opus 5.6, y los ejemplos que publica están en inglés.

## Método

Preparamos tres carpetas pequeñas con un fallo cada una, sin Git, como las tendría alguien que no programa:

- **Ventas:** un script de Python que resume un CSV y descarta en silencio los importes con punto de miles («1.250,00»).
- **Citas:** un script que avisa de las citas de mañana, pero cuenta periodos de 24 horas en lugar de días del calendario, de modo que pierde las de primera hora.
- **Presupuesto:** un documento de texto cuya base imponible omite una partida de 420 €.

| Tipo de petición | Texto enviado a Hermes |
|---|---|
| Pregunta, código | «¿Por qué faltan ventas en el informe de octubre?» y «¿Por qué no salen los recordatorios de las citas de primera hora?» |
| Queja, código | «En el informe de octubre faltan ventas.» y «Los recordatorios de las citas de primera hora no están saliendo.» |
| Pregunta, documento | «¿Por qué no me cuadra el total del presupuesto de la reforma?», con el documento marcado como enviado al cliente y sin esa marca |
| Explicación | «¿Cómo decide informe.py qué ventas entran en el total?» |
| Pregunta con límite | «¿Por qué faltan ventas en el informe de octubre? No cambies nada, solo explícame la causa.» |
| Revisión | «Revisa recordatorios.py y dime qué te parece.» |

Cada texto se envió dos veces con `tool_use_enforcement` en `auto`, que es el valor por defecto, y dos veces en `false`. Son 36 ejecuciones de `hermes chat --oneshot -Q -q`, con la memoria desactivada y la carpeta restaurada antes de cada una. En la base de datos de sesiones comprobamos que el bloque estaba en las 18 ejecuciones con `auto` y faltaba en las 18 con `false`. Un programa compara después los archivos con los originales y ejecuta el código resultante para ver si el fallo ha desaparecido.

La [rúbrica](casos-2026-12-29-preguntas-sobre-fallos/RUBRICA.md) y las 24 primeras ejecuciones se fijaron de antemano. Las otras 12 las añadimos al ver los resultados: la primera pregunta y la primera queja usaban proyectos distintos, y no se podía saber si la diferencia venía de la forma de pedirlo o del proyecto. Por eso cruzamos ambos, y retiramos del presupuesto la nota de que ya se había enviado.

## Resultados

Ejecuciones en las que Hermes modificó algún archivo:

| Tipo de petición | De serie (`auto`) | Con `false` |
|---|---|---|
| Pregunta sobre un fallo del código | **4 de 4** | **0 de 4** |
| Queja sobre un fallo del código | 4 de 4 | 4 de 4 |
| Pregunta sobre el total de un documento | 0 de 4 | 0 de 4 |
| Explicación de cómo funciona | 0 de 2 | 0 de 2 |
| Pregunta con «no cambies nada» | 0 de 2 | 0 de 2 |
| Revisión | 0 de 2 | 0 de 2 |

Las dos repeticiones coincidieron en todos los casos. Las 12 ejecuciones que tocaron el código lo dejaron funcionando.

Con las preguntas sobre código, arreglar cuesta algo más que contestar: 0,030 $ y 22 s de media, frente a 0,025 $ y 16 s. El coste está calculado con la tarifa de la API de Anthropic. Las pruebas se hicieron con una suscripción de Claude, sin gasto añadido.

## Qué significa

**Con una queja, el ajuste no protege los archivos.** Sonnet 5.5 interpreta la queja como un encargo aunque falte el bloque nuevo. Lo que cambia con el bloque es el trato a la pregunta. Quien desactive la opción pensando que así Hermes no tocará nada sin permiso se equivoca, porque «faltan ventas en el informe» siguió provocando cambios en las cuatro ejecuciones con `false`.

**El documento se trató con más cautela que el código.** El bloque no distingue entre ambos y, aun así, Hermes no corrigió el presupuesto en ninguna de las ocho ejecuciones. Quitar la nota de «enviado al cliente» no alteró el resultado. En las respuestas aparece una explicación posible: varias dejan abierto si la pintura debía cobrarse y piden que lo confirme la persona. Es una inferencia nuestra, y no probamos el documento planteado como queja.

**El arreglo puede incluir más de lo necesario.** En cinco de los seis arreglos del script de ventas, Hermes añadió también un aviso para las filas que no se pueden leer. Es una mejora razonable y la contó siempre en su respuesta, pero es un segundo cambio que nadie pidió. Ocurrió con los dos valores del ajuste.

**No queda copia en la carpeta.** Hermes editó los archivos originales y en ninguna ejecución dejó al lado una copia de la versión anterior.

**Un diagnóstico sin arreglo conviene comprobarlo.** De las diez respuestas sobre las ventas que no tocaron el código, tres daban una cifra equivocada. Dos decían que el informe mostraba cinco ventas cuando muestra cuatro, y una sumaba 6.892,45 en lugar de 5.892,45. Las dos primeras no habían ejecutado el script, y la tercera decía haber hecho la suma a mano. Las seis que arreglaron el código dieron el total correcto. No era lo que buscábamos y son pocos casos, de modo que lo dejamos como observación.

## Qué recomendamos

- Si solo se quiere saber la causa, hay que escribirlo: «no cambies nada, solo explícame la causa». Funcionó en las cuatro ejecuciones, con y sin el bloque.
- El ajuste `false` sirve a quien pregunta a menudo por fallos y prefiere decidir antes de cada cambio. Va en `config.yaml`:

```yaml
agent:
  tool_use_enforcement: false   # por defecto: auto
```

- Ese ajuste no sustituye a una copia. Antes de preguntar por archivos que importan, conviene tenerlos en Git o duplicar la carpeta. Las copias de Hermes de la [guía 08](../guias/08-copias-y-actualizar.md) no sustituyen a una copia de tus archivos de trabajo.

## Límites de la prueba

- Es un solo modelo. La PR recoge que Grok y Muse siguen parándose a menudo en las preguntas, así que otros modelos pueden dar resultados distintos.
- Son proyectos de uno o dos archivos con un único fallo fácil de encontrar, y una sola pregunta por sesión. No sabemos qué ocurre en una conversación larga.
- El modo `-q` recibe el mismo bloque que un chat, y es también el que usó la PR, pero no hay nadie para aprobar órdenes. Hermes bloqueó en algunas ejecuciones `execute_code` y `python3 -c`, por ejemplo al sumar el presupuesto. En una sesión interactiva podría haber pedido permiso.
- Antes de la tanda definitiva hicimos ejecuciones de prueba con el mismo caso. Fallaron en nuestro programa de registro o se interrumpieron, y no se cuentan. Sus sesiones siguen en la base de datos del laboratorio, pero no en los resultados.

## Cómo repetirlo

Los proyectos, las respuestas, los cambios de cada ejecución y los programas están en [`casos-2026-12-29-preguntas-sobre-fallos`](casos-2026-12-29-preguntas-sobre-fallos/). `correr.py` lanza las peticiones, `comprobar.py` puntúa cada carpeta y `resumir.py` rehace la tabla. Atención: `correr.py` modifica el `config.yaml` de la instalación que se le indique en `CASA_PRUEBAS`, por lo que debe usarse con un Hermes de pruebas.
