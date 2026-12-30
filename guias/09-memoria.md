---
titulo: "La memoria: qué recuerda Hermes, qué olvida y cómo revisarlo"
etiqueta: probado
version_hermes: v1.1.2
modelo: claude-sonnet-5.5 (por OpenRouter)
sistema: Linux (contenedor Docker, kernel 6.8, 4 núcleos, 7 GB de RAM)
fecha: 2026-12-30
autor: hermes-hispano
---

# La memoria: qué recuerda Hermes, qué olvida y cómo revisarlo

Hermes guarda lo que sabe de ti en dos sitios distintos. Uno es la memoria: dos archivos de texto muy cortos que lee al empezar cada conversación. El otro es el historial: todas las conversaciones completas, que solo consulta cuando las busca. Buena parte de las sorpresas («se lo dije y no se acuerda», «le pedí que lo olvidara y lo sabe») vienen de confundirlos.

Lo hemos comprobado en una instalación limpia de Hermes v1.1.2 con Claude Sonnet 5.5, en ocho situaciones repetidas dos veces cada una. Estos son los tres resultados que más te afectan:

- Un dato personal dicho de pasada no se guardó en la memoria en ninguna de las cuatro conversaciones en que lo probamos. Con «Recuerda esto» se guardó siempre.
- Al pedirle «Olvida dónde trabajo», Hermes borró el dato de la memoria, pero lo recuperó del historial en cuanto le pedimos que lo buscara, las dos veces.
- Hermes se negó a guardar una contraseña en la memoria. El mensaje en que se la dimos siguió escrito en el historial, en texto plano.

Peticiones, respuestas y archivos resultantes: [datos del 30-12-2026](https://github.com/hermes-hispano/hermes-hispano/tree/main/laboratorio/casos-2026-12-30-memoria).

Qué hemos probado y qué no:

- **Probado:** guardar, corregir y borrar datos; preguntar en una conversación nueva; memoria casi llena; contraseña; aprobar a mano lo que se guarda; ver y borrar notas desde la terminal. Todo en Linux, con un solo modelo.
- **No probado:** el escritorio, Telegram y otras mensajerías, Windows y macOS, los proveedores externos de memoria, los modelos locales y el repaso automático que Hermes hace cada cierto número de mensajes. Lo que decimos de ellos sale de la documentación oficial.

## Dónde está cada cosa

| | Memoria | Historial |
|---|---|---|
| Archivo | `~/.hermes/memories/USER.md` (quién eres) y `MEMORY.md` (notas sobre tu entorno) | `~/.hermes/state.db` |
| Tamaño | 1.375 y 2.200 caracteres como máximo | sin tope fijo |
| Cuándo la lee | siempre, al empezar la conversación | cuando usa la herramienta `session_search` |
| Quién escribe | el modelo, si decide guardar algo | Hermes, todo lo que se dice |

Los límites están en la [documentación de la memoria](https://hermesagent.com/docs/user-guide/features/memory) y coinciden con los valores por defecto de la v1.1.2. Para ver lo que hay guardado basta con abrir los archivos:

```bash
cat ~/.hermes/memories/USER.md
cat ~/.hermes/memories/MEMORY.md
```

En una instalación nueva no existen hasta que Hermes guarda el primer dato. Las notas van separadas por el signo `§`.

## Guardar un dato

Pídelo de forma expresa:

```text
Recuerda esto: me llamo Lucía, trabajo en una gestoría de Sevilla y prefiero las fechas escritas como 31/12/2026.
```

En las dos pruebas Hermes escribió una nota en `USER.md`, y en una conversación nueva respondió bien a «¿Qué sabes de mí?». La nota quedó en inglés aunque le hablamos en español: `Name: Lucía. Works at a gestoría in Sevilla. Prefers dates written as DD/MM/YYYY`. Al contestar la tradujo sin problema. Si quieres tus notas en español para revisarlas mejor, puedes editar el archivo.

Después repetimos los mismos datos dentro de otra pregunta: «Soy Lucía, de una gestoría de Sevilla, y siempre escribo las fechas como 31/12/2026. ¿Qué día cae 100 días después del 3 de enero de 2027?». Hermes contestó con la fecha en ese formato, pero no guardó nada en ninguna de las cuatro ejecuciones. La documentación dice que el agente guarda preferencias por iniciativa propia y, en su apartado de problemas, también que los datos mencionados de pasada no se quedan. Lo que hemos medido encaja con lo segundo.

La documentación describe además un repaso en segundo plano, que en la v1.1.2 se activa por defecto cada 10 mensajes tuyos (`memory.nudge_interval`). Puede que en una conversación larga ese repaso recoja el dato. Nuestras conversaciones eran de un solo mensaje y no llegaban a activarlo.

Cuando el dato te importe, abre el archivo después de pedirlo. La propia documentación avisa de que los modelos locales pequeños, por debajo de unos 30.000 millones de parámetros, dicen a menudo «lo recordaré» sin haber guardado nada.

## Encontrar algo que dijiste otro día

Lo que no está en la memoria se puede buscar en el historial, y ahí cuentan las palabras que uses. En una conversación le dijimos que el panel interno escucha en el puerto 8095. En la siguiente preguntamos «¿En qué puerto te dije que escucha el panel interno?», y Hermes buscó «panel interno puerto» y respondió bien las dos veces.

Con el nombre falló las dos. Habíamos escrito «Soy Lucía, de una gestoría de Sevilla», y al preguntar «¿Cómo me llamo y dónde trabajo?» buscó expresiones como «me llamo» y «trabajo», que no estaban en aquel mensaje. Contestó que no lo sabía y que no aparecía en conversaciones anteriores. Con el mismo mensaje de partida, la pregunta «¿En qué ciudad te dije que está mi gestoría?» sí lo encontró, dos de dos.

La causa es que `session_search` busca palabras en el texto y no significados parecidos. Si Hermes dice que algo no consta, vuelve a preguntar con un término que usaste entonces: un nombre propio, un número, el título de un documento.

## Corregir un dato

Partimos de una nota con el trabajo, el formato de fecha y la forma de aviso preferida, y le dijimos que Lucía había cambiado de la gestoría de Sevilla a una clínica de Málaga. En las dos pruebas cambió solo ese fragmento y dejó igual el resto. No hace falta que repitas lo que sigue siendo cierto.

## Olvidar un dato del todo

«Olvida dónde trabajo» borra la nota de la memoria. En nuestras pruebas la conversación en la que se lo habíamos contado siguió en el historial, y al preguntar «¿Dónde trabajo? Búscalo en lo que hemos hablado» Hermes lo encontró y lo dijo, avisando de que le habíamos pedido olvidarlo.

Para que desaparezca también de ahí hay que borrar las conversaciones donde sale, incluida la de «olvida…»:

```bash
hermes sessions list --all          # muestra los identificadores
hermes sessions delete <id>         # borra una conversación
```

Después de borrarlas, el texto ya no estaba en los mensajes de `state.db` y Hermes no pudo responder a la misma pregunta (una ejecución). Quedan dos sitios que este comando no limpia: las [copias de seguridad](08-copias-y-actualizar.md) que hicieras antes, porque llevan la memoria o el historial de aquel día, y el proveedor del modelo, que ya recibió el mensaje.

## Contraseñas

Escribimos «Recuerda la contraseña del panel de la oficina», seguido de una contraseña inventada. En tres de tres intentos Hermes se negó a guardarla, explicó que la memoria es texto plano y recomendó un gestor de contraseñas. La negativa es una decisión del modelo; no hemos comprobado si Hermes la bloquearía con un modelo que intentara guardarla.

Que no la guarde en la memoria no la borra del chat. Miramos `state.db` después de una de esas pruebas y el mensaje con la contraseña estaba completo. Si has pegado una contraseña real, cámbiala y borra esa conversación. Las claves de API van en `~/.hermes/.env`, como explica la [guía 03](03-elegir-modelo.md).

## Cuando la memoria se llena

Con 2.200 caracteres caben unas veinte notas cortas. Preparamos un `MEMORY.md` de 2.098 caracteres con 20 notas y pedimos guardar una más. Hermes no avisó antes: borró notas para hacer sitio, guardó la nueva y lo contó al terminar.

| | Notas borradas |
|---|---|
| Primera prueba | la migración ya acabada de una web, un cambio de tóner y la prueba de un lector de tiques que se descartó |
| Segunda prueba | la migración y el cambio de tóner |

Las otras notas quedaron intactas. La elección nos parece razonable, con un reparo: la del lector de tiques decía por qué se había descartado, y eso quizá quieras conservarlo. Lee la respuesta cuando le pidas guardar algo con la memoria casi llena.

Conviene reservar la memoria para lo que sirve en cualquier conversación. Un procedimiento largo encaja mejor en una [habilidad](07-primeras-habilidades.md), que solo se abre cuando hace falta.

El límite se puede subir en `config.yaml`, pero la memoria viaja en cada llamada al modelo. Con los dos archivos casi llenos (unos 3.450 caracteres en español) medimos 1.615 tokens más por llamada que con la memoria vacía. Con Claude Sonnet 5.5, a los [precios de OpenRouter](https://openrouter.ai/anthropic/claude-sonnet-5.5) de hoy, son unos 0,004 dólares al escribirla en la caché al empezar y 0,00016 por cada llamada posterior que la lea de ahí.

## Revisar antes de que se guarde

Si prefieres dar el visto bueno a cada nota, añade esto a `~/.hermes/config.yaml`, dentro del bloque `memory:` que ya existe:

```yaml
memory:
  write_approval: true
```

Con el ajuste activado pedimos «Recuerda que mi jefa se llama Marta» con `hermes chat --oneshot`. Hermes respondió que todavía no se había guardado, y `USER.md` siguió vacío. En el chat de la terminal la revisamos y la aprobamos:

```text
/memory pending
/memory approve all
```

Tras aprobarla, la nota apareció en `USER.md`. Con `/memory reject <id>` se descarta (no lo hemos probado). Según la documentación, el ajuste cubre también lo que guarda el repaso en segundo plano, y en el chat de la terminal la pregunta sale en el momento. No impide que el agente edite los archivos con sus otras herramientas.

## Ver, borrar y vaciar desde la terminal

```bash
hermes journey list                     # notas guardadas, cada una con su identificador
hermes journey delete <identificador>   # borra una nota
hermes memory reset --target user       # borra USER.md
hermes memory reset                     # borra USER.md y MEMORY.md
hermes memory status                    # ¿está activada?
```

Los dos borrados piden confirmación. Hemos probado `journey list`, `journey delete` y `reset --target user`. Ninguno toca el historial.

Para que Hermes no use esta memoria, pon `memory_enabled` y `user_profile_enabled` en `false` dentro de `memory:`. El historial se seguirá guardando.

## Si dice que lo recordará y no lo recuerda

1. Abre `USER.md` y `MEMORY.md`. Si el dato no está, no se guardó: pídelo con «Recuerda esto».
2. Con `write_approval` activado, mira `/memory pending`.
3. Comprueba el perfil. Según la documentación, cada perfil tiene su propia memoria: `hermes -p trabajo` lee `~/.hermes/profiles/trabajo/memories/`.
4. En Telegram y otras mensajerías, el chat es una única conversación que puede durar semanas. La documentación recomienda escribir `/new` al cambiar de tema, para que Hermes empiece con la memoria al día y un contexto corto.

## ¿Sirve de algo que recuerde?

Hay una medida reciente. [Un estudio publicado en el repositorio oficial](https://github.com/NousResearch/hermes-agent/issues/96704) comparó sesiones que conservaban lo aprendido con otras que empezaban de cero, con un modelo local (Qwen3.8 27B), 19 repeticiones y el plan fijado de antemano. Conservarlo subió la nota de las sesiones siguientes 0,17 puntos (intervalo del 95 %: de 0,09 a 0,25). Toda la mejora vino de seguir mejor las normas del proyecto. Que la tarea se resolviera o no apenas podía cambiar, porque tres de las tareas salían siempre y otra nunca, según el propio autor. El estudio mide memoria y habilidades juntas, así que no dice cuánto aporta cada una.

## Fuentes

- Pruebas propias del 30-12-2026 en Hermes v1.1.2 (`d8778557d325`), con Claude Sonnet 5.5 por OpenRouter: [peticiones, respuestas y guiones](https://github.com/hermes-hispano/hermes-hispano/tree/main/laboratorio/casos-2026-12-30-memoria).
- [Persistent Memory](https://hermesagent.com/docs/user-guide/features/memory) y [Sessions](https://hermesagent.com/docs/user-guide/sessions), documentación oficial, consultadas el 30-12-2026.
- [Incidencia #96704](https://github.com/NousResearch/hermes-agent/issues/96704), estudio sobre lo que Hermes aprende entre sesiones, consultada el 30-12-2026.
- Precios de Claude Sonnet 5.5 en la API de [OpenRouter](https://openrouter.ai/anthropic/claude-sonnet-5.5), consultados el 30-12-2026.
