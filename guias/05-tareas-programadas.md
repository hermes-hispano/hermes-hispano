---
titulo: Tareas programadas, que Hermes trabaje solo a la hora que le digas
etiqueta: probado
version_hermes: v1.0.0
modelo: claude-sonnet-5-5
sistema: Linux (contenedor Docker, kernel 6.8, 4 núcleos, 7 GB de RAM)
fecha: 2026-12-09
autor: hermes-hispano
---

# Tareas programadas, que Hermes trabaje solo a la hora que le digas

Una tarea programada es una instrucción que Hermes ejecuta sin que tú estés delante, como un resumen cada mañana o un aviso cuando cambia un precio. Hemos creado y ejecutado tareas de los tres tipos que tiene Hermes v1.0.0 en una instalación limpia. Funcionan, pero hay dos detalles que conviene saber antes de empezar: el horario se escribe en inglés y la hora se toma de la zona horaria del servidor si no le indicas otra.

Comandos y salidas en bruto: [datos del 09-12-2026](https://github.com/hermes-hispano/hermes-hispano/tree/main/laboratorio/casos-2026-12-09-tareas-programadas).

Qué hemos probado y qué no:

- **Probado:** crear tareas desde la terminal y desde el chat, diez formatos de horario, la zona horaria, ejecutar a mano, los modos «sin agente» y «monitor», y que el planificador las dispara solo con el gateway en marcha. Todo en Linux con Claude Sonnet 5.5.
- **No probado:** entregar el resultado en Telegram, WhatsApp u otra app, Windows y macOS, y las tareas que se lanzan desde un webhook.

## Lo primero: sin gateway no se ejecuta nada a su hora

Las tareas las dispara el gateway, el proceso de Hermes que se queda en marcha en segundo plano. Si no está funcionando, la tarea se guarda pero no se ejecuta a su hora. Hermes lo avisa al final de `hermes cron list`:

```
⚠  Scheduler is not ready for profile 'default': no gateway serves it and no fresh ticker heartbeat.
```

Compruébalo así:

```bash
hermes cron status
```

Si responde `✓ Gateway is running — cron jobs will fire automatically`, está listo. Si no, el mismo comando te da las órdenes para arrancarlo: `hermes gateway install` lo deja como servicio de tu usuario y `hermes gateway run` lo abre en primer plano. En un servidor Linux que se reinicia, la opción que propone Hermes es `sudo hermes gateway install --system`, que lo arranca con el sistema.

En nuestra prueba, con el gateway en marcha, una tarea creada a las 10:09:45 para dentro de un minuto se ejecutó a las 10:11:31, unos 46 segundos después de su hora. No pidas a una tarea una puntualidad al segundo.

## Crear una tarea pidiéndola en el chat

Es la forma más sencilla, y aquí sí puedes escribir en español. Le pedimos a Hermes: «Programa una tarea para los días laborables a las 9 de la mañana que lea el archivo precio.txt y me diga el precio. Entrega local.» En 16 segundos creó esto:

```
  961fe085960f [active]
    Name:      Precio diario
    Schedule:  0 9 * * 1-5
    Next run:  2026-12-10T09:00:00+01:00
    Deliver:   local
    Timezone:  Europe/Madrid
```

Tradujo «días laborables a las 9» a una expresión cron correcta y le puso la zona horaria del sistema. Aun así, revisa siempre el resultado con `hermes cron list` antes de dar la tarea por buena: es la única forma de ver qué ha entendido.

## Crear una tarea desde la terminal

```bash
hermes cron create "weekdays at 9am" "Lee ~/notas/pendientes.md y resume en cinco líneas lo que vence esta semana." \
  --name resumen-semanal --workdir /home/tu-usuario/notas --deliver local
```

El primer texto es el horario y el segundo, la instrucción. La instrucción tiene que entenderse sola: la tarea arranca en una sesión nueva, sin nada de lo que hayas hablado antes con Hermes ([documentación de tareas programadas](https://hermesagent.com/docs/user-guide/features/cron)).

### Qué horarios entiende

Probamos diez formatos. Estos los aceptó:

| Escribes | Significa |
|---|---|
| `every 2h` | cada dos horas |
| `30m` | cada 30 minutos (se repite, no es una sola vez) |
| `in 30m` | una sola vez, dentro de 30 minutos |
| `every day at 8:30` | todos los días a las 8:30 |
| `weekdays at 9am` | de lunes a viernes a las 9:00 |
| `every monday 9am` | los lunes a las 9:00 |
| `0 9 * * 1-5` | expresión cron: de lunes a viernes a las 9:00 |
| `2026-12-10T09:00` | una sola vez, en esa fecha y hora |

Rechazó `tomorrow 9am` y `mañana a las 9` con el mensaje `Invalid schedule`, que de paso lista los formatos válidos. Desde la terminal, el horario se escribe en inglés o como expresión cron. Para una sola vez, usa `in` o la fecha completa.

Cuidado con `30m` a secas. Parece «dentro de 30 minutos», pero Hermes lo guarda como `every 30m` y lo repite indefinidamente.

### Opciones que más vas a usar

- `--workdir /ruta/absoluta`: la carpeta desde la que trabaja la tarea. Sin ella, las rutas relativas se resuelven desde donde arrancó el gateway, que rara vez es lo que quieres ([documentación](https://hermesagent.com/docs/user-guide/features/cron)).
- `--deliver`: dónde llega el resultado. `local` lo guarda en archivo; también acepta `telegram`, `discord` u `origin` (el chat desde el que se creó). Las entregas a apps no las hemos probado.
- `--model` y `--provider`, o `--pin`: fijan el modelo de la tarea. Sin ellos, la tarea usa el modelo principal que tengas en el momento de ejecutarse, de modo que si cambias de modelo con `hermes model` todas tus tareas cambian con él ([documentación](https://hermesagent.com/docs/user-guide/features/cron)).
- `--paused`: la crea parada, para revisarla antes de activarla con `hermes cron resume <id>`.

## La zona horaria, el fallo más probable en un servidor

Muchos servidores alquilados vienen en hora UTC. Si tu Hermes corre en uno y no le dices nada, `0 9 * * *` se ejecuta a las 9:00 UTC, que en la España peninsular son las 10:00 en invierno y las 11:00 en verano. Lo comprobamos arrancando Hermes con el reloj del sistema en UTC:

| Configuración | Próxima ejecución de `0 9 * * *` |
|---|---|
| Sin clave `timezone` en config.yaml | 09:00+00:00 |
| `timezone: "Europe/Madrid"` | 09:00+01:00 |
| `timezone: "Madrid"` (mal escrita) | 09:00+00:00 |

La solución es añadir una línea a `~/.hermes/config.yaml`, al nivel de las demás claves principales (sin sangría):

```yaml
timezone: "Europe/Madrid"
```

El nombre tiene que ser el oficial de la base de datos de zonas horarias (IANA): `America/Mexico_City`, `America/Bogota`, `America/Argentina/Buenos_Aires`, `Europe/Madrid`. Si lo escribes mal, Hermes no falla: vuelve a la hora del servidor sin avisar al crear la tarea. Solo `hermes doctor` lo señala:

```
✗ timezone 'Madrid' is not a valid IANA zone name
```

Para una tarea concreta en otra zona existe `--timezone`. Con `--timezone America/Mexico_City`, la próxima ejecución salió a las 09:00-06:00, también en una tarea de una sola vez. En GitHub había un aviso de que las tareas de una vez ignoraban esta opción ([#164533](https://github.com/NousResearch/hermes-agent/issues/164533)); en v1.0.0, creadas desde la terminal, no lo hemos reproducido.

## Probar la tarea sin esperar a su hora

```bash
hermes cron run <id>
```

En nuestra prueba la ejecutó en el momento, también sin gateway, y respondió `Ran now: succeeded.` Es la forma de comprobar que la instrucción hace lo que esperas antes de dejarla sola.

El resultado queda en `~/.hermes/cron/output/<id>/`, un archivo por ejecución con la instrucción completa y la respuesta. El historial se consulta con `hermes cron runs`.

Una tarea con modelo no sale gratis aunque sea corta. Pedir que escribiera una línea en un archivo consumió 27.659 tokens de entrada y 159 de salida, porque Hermes envía sus instrucciones y la lista de herramientas en cada ejecución. Una tarea cada 30 minutos son 48 ejecuciones al día. Cuánto cuesta un token con cada modelo: [guía 04](04-cuanto-cuesta-cada-modelo.md).

## Dos modos para gastar menos

### Sin agente: un script y nada más

Si la tarea es mecánica (mirar el disco, comprobar que una web responde), no necesita un modelo. Pon un script en `~/.hermes/scripts/` y créala con `--no-agent`:

```bash
hermes cron create "every 30m" --name disco --script disco.sh --no-agent --deliver local
```

Hermes entrega tal cual lo que imprime el script. Nuestro [disco.sh](https://github.com/hermes-hispano/hermes-hispano/blob/main/laboratorio/casos-2026-12-09-tareas-programadas/disco.sh) devolvió `Disco al 35 % (umbral 1 %)` sin ninguna llamada al modelo. Según la ayuda del comando, si el script no imprime nada no se entrega nada, así que puedes escribirlo para que solo hable cuando haya un problema.

### Monitor: el modelo solo trabaja si algo cambia

Con `--monitor-script` (o `--monitor-url` para una página web), Hermes ejecuta primero el script y compara su salida con la de la vez anterior. Si es idéntica, no llama al modelo. Si ha cambiado, le pasa la diferencia.

```bash
hermes cron create "every 30m" "Ha cambiado el precio vigilado. Di en una línea el precio nuevo." \
  --name monitor-precio --monitor-script precio.sh --deliver local
```

Lo que medimos con un script que lee un precio de un archivo:

| Ejecución | Qué pasó | Tokens de entrada |
|---|---|---|
| 1.ª | Primera lectura, el modelo anota el precio de partida (100 EUR) | 13.760 |
| 2.ª, sin cambios | `no_change (agent run suppressed)` | 0 |
| 3.ª, precio a 85 EUR | El modelo recibe la diferencia y responde «bajó de 100 EUR a 85 EUR» | 13.816 |

La salida del script tiene que ser estable. Si imprime la hora o cualquier dato que cambie en cada ejecución, Hermes verá un cambio siempre y llamará al modelo cada vez.

## Resumen de comandos

```bash
hermes cron status            # ¿está el gateway disparando tareas?
hermes cron list              # tareas, próxima ejecución y avisos
hermes cron create ...        # crear (horario en inglés o expresión cron)
hermes cron run <id>          # ejecutar ya, para probar
hermes cron runs              # historial de ejecuciones
hermes cron pause <id>        # parar sin borrar
hermes cron resume <id>       # volver a activar
hermes cron remove <id>       # borrar
hermes doctor                 # entre otras cosas, comprueba la zona horaria
```

## Fuentes

- Pruebas propias del 09-12-2026 en Hermes v1.0.0, con Claude Sonnet 5.5: [comandos y salidas](https://github.com/hermes-hispano/hermes-hispano/tree/main/laboratorio/casos-2026-12-09-tareas-programadas).
- [Scheduled Tasks (Cron)](https://hermesagent.com/docs/user-guide/features/cron), documentación oficial de Hermes Agent, consultada el 09-12-2026.
- `hermes cron create --help` de la versión v1.0.0.
