---
titulo: Copias de seguridad y actualizar sin perder nada
etiqueta: probado
version_hermes: v1.0.8
modelo: claude-sonnet-5-5
sistema: Linux (contenedor Docker, kernel 6.8, 4 núcleos, 7 GB de RAM)
fecha: 2026-12-23
autor: hermes-hispano
---

# Copias de seguridad y actualizar sin perder nada

Hermes publica parches muy seguidos: entre el 08-12 y el 20-12 de 2026 salieron nueve versiones estables, de la v1.0.0 a la v1.0.8. En las incidencias del repositorio oficial se repiten los mismos sustos tras actualizar: un `config.yaml` que deja de leerse ([#164880](https://github.com/NousResearch/hermes-agent/issues/164880)) o una instalación que queda a medias ([#125437](https://github.com/NousResearch/hermes-agent/issues/125437)). Las dos están cerradas con arreglos, pero el riesgo de fondo sigue: cada versión toca la configuración y las bases de datos. Esta guía explica qué guarda Hermes por su cuenta, qué tienes que guardar tú y cómo volver atrás si algo sale mal.

Lo hemos comprobado en una instalación limpia de Hermes v1.0.8 con Claude Sonnet 5.5. Antes de cada prueba le dimos al Hermes del laboratorio algo que perder: una habilidad propia, una tarea programada, un dato en su memoria, una clave falsa en `.env` y dos conversaciones. La conclusión práctica es que la copia completa (`hermes backup`) recupera todo eso en otra carpeta en menos de dos segundos, y que la copia rápida, la que Hermes hace sola antes de actualizar, no incluye ni la memoria ni las habilidades.

Comandos y salidas en bruto: [datos del 23-12-2026](https://github.com/hermes-hispano/hermes-hispano/tree/main/laboratorio/casos-2026-12-23-copias).

Qué hemos probado y qué no:

- **Probado:** copia completa, copia rápida, restaurar la copia rápida desde el chat, restaurar la copia completa en una carpeta vacía, importar una copia dañada, exportar un perfil, `hermes update --check` y `--plan`, y qué pasa cuando `config.yaml` se rompe. Todo en Linux, desde la terminal.
- **No probado:** una actualización real. Nuestro laboratorio vive dentro de un contenedor y ahí `hermes update` se niega a actualizar (lo contamos abajo); lo que decimos del proceso de actualización sale de la documentación oficial. Tampoco hemos probado el botón de copia del escritorio, Windows, macOS ni arrancar un modelo con las credenciales restauradas.

## Qué hay que proteger

Todo lo tuyo vive en la carpeta de Hermes, `~/.hermes/` salvo que hayas cambiado `HERMES_HOME`. El programa está en una subcarpeta aparte, `hermes-agent/`, que se descarga de nuevo al instalar y no hace falta copiar. Lo que no se recupera reinstalando es esto:

| Archivo o carpeta | Qué contiene |
|---|---|
| `config.yaml` | Tu configuración: modelo, proveedor, herramientas, zona horaria |
| `.env` | Claves de API y tokens de bots |
| `auth.json` | Inicios de sesión (cuenta de Claude, Nous Portal, Codex) |
| `state.db` | Conversaciones y su historial |
| `memories/` | Lo que Hermes recuerda de ti (`USER.md`, `MEMORY.md`) |
| `skills/` | Habilidades, las de serie y las tuyas |
| `cron/` | Tareas programadas |
| `SOUL.md` | La personalidad del asistente |

`.env` y `auth.json` dan acceso a tus cuentas. Cualquier copia que los lleve hay que tratarla como una contraseña.

## Tres formas de copiar, con lo que lleva cada una

| | `hermes backup` | `hermes backup --quick` | `hermes profile export` |
|---|---|---|---|
| Formato | un `.zip` | una carpeta en `~/.hermes/state-snapshots/` | un `.tar.gz` |
| Configuración, tareas, conversaciones | sí | sí | configuración y tareas; sin `state.db` |
| Memoria y habilidades | sí | **no** | sí |
| Claves (`.env`, `auth.json`) | sí | sí | **no** |
| En nuestra prueba | 515 archivos, 12,5 MB que quedan en 2,5 MB, 0,7 s | 9 archivos, 892 KB | 1,4 MB |
| Para qué sirve | copia de verdad y mudanza | volver atrás tras un cambio en la misma máquina | compartir un perfil sin dar tus claves |

Las cifras corresponden a una instalación recién hecha. Con meses de conversaciones, `state.db` crece y la copia completa con él.

## La copia completa

```bash
hermes backup -o ~/copias/hermes-$(date +%F).zip
```

Hermes recorre la carpeta, guarda la base de datos de forma coherente aunque Hermes esté en marcha (usa la función de copia de SQLite) y al final enumera lo que ha dejado fuera: el código de `hermes-agent/`, las cachés, los entornos descargados y la propia carpeta `backups/`. En nuestra copia comprobamos que estaban dentro `.env` con la clave falsa, `auth.json` con la cuenta de Claude, `state.db`, la memoria con el dato guardado, la habilidad propia y la tarea programada.

Según la documentación oficial, si no indicas `-o`, la copia va a `~/hermes-backup-<fecha>.zip` y Hermes borra las antiguas de esa carpeta a partir de la cuarta (`-k` cambia el número; `-k 0` no borra ninguna). Además, el comando termina con código 1 si algún archivo no ha entrado en la copia, de modo que una tarea programada que haga copias puede detectar una copia incompleta.

Una copia en el mismo disco no te protege si se pierde el servidor. Llévala a otro sitio y, como lleva tus claves, a un sitio privado.

## La copia rápida y cómo volver atrás con ella

```bash
hermes backup --quick --label antes-de-actualizar
```

Guarda en `~/.hermes/state-snapshots/<fecha>-<etiqueta>/` solo los archivos de estado: `config.yaml`, `.env`, `auth.json`, `state.db`, las tareas programadas y otras bases de datos internas. Es la misma copia que, según la documentación, hace `hermes update` antes de actualizar con su opción por defecto (`updates.pre_update_backup: quick`).

En la copia rápida no entran ni `memories/` ni `skills/` ni `SOUL.md`. Lo comprobamos mirando la carpeta: nueve archivos y ninguno de esos. Si una actualización estropeara tu memoria o una habilidad, la copia automática no te la devolvería. Por eso recomendamos hacer una copia completa antes de cada actualización.

Para restaurarla, abre el chat de terminal y usa el comando de barra:

```text
/backup snapshot list
/backup snapshot restore 20261223-091723-antes-de-actualizar
```

En la prueba borramos la tarea programada y cambiamos el modelo de `config.yaml` por uno que no existe. Hermes arrancó sin avisar del modelo inexistente; solo se veía su nombre en la barra inferior. Tras restaurar, respondió `Restored state from: 20261223-091723-antes-de-actualizar`, la barra volvió a mostrar `claude-sonnet-5-5` y la tarea programada volvió a salir activa en `hermes cron list`.

`/backup` solo funciona en el chat de la terminal. No existe `hermes backup restore` como comando suelto en la v1.0.8, aunque la documentación lo mencione: la documentación describe la rama principal, que va por delante de la versión estable.

## Si `config.yaml` deja de leerse

Es el fallo que más se cuenta tras actualizar. Lo provocamos con una clave repetida en el archivo, que es un error de formato YAML. Hermes no arranca el chat (código de salida 2) y dice la línea exacta:

```text
Error: Hermes stopped because your settings file (~/.hermes/config.yaml) has a formatting error at line 97.
```

`hermes config check` da el mismo diagnóstico. El mensaje propone dos salidas: corregir la línea con `hermes config edit` o arrancar una vez con `--ignore-user-config`. Probamos la segunda para restaurar la copia rápida y no sirve: con esa opción hay que indicar el modelo a mano (`--provider anthropic --model claude-sonnet-5-5`), y ya dentro, `/backup` responde que no está disponible. Con el archivo roto, la copia rápida se restaura a mano:

```bash
cp ~/.hermes/state-snapshots/<id>/config.yaml ~/.hermes/config.yaml
hermes config check
```

Hermes también guarda por su cuenta copias de `config.yaml` en `~/.hermes/backups/config/`, con nombres `config.yaml.good.<fecha>` (en nuestra prueba nunca hubo más de cinco). Antes de usarlas, ábrelas: «good» solo indica que el archivo se podía leer. En la prueba, la copia más reciente era justo la que tenía el modelo inexistente, porque ese cambio era válido como YAML.

## Restaurar en otra máquina o en una carpeta nueva

En la máquina nueva instala Hermes como en la [guía 02](02-instalar-hermes.md), para el gateway si está en marcha (`hermes gateway stop`) e importa:

```bash
hermes import ~/copias/hermes-2026-12-23.zip
```

Lo probamos en una carpeta de Hermes vacía. La importación revisa primero la integridad de la copia y después restauró 513 de los 515 archivos en 1,7 s; los otros dos (`gateway.lock` y `gateway_state.json`) los conserva a propósito de la máquina de destino. El comando entero tardó 79 s porque, en una carpeta nueva, Hermes prepara antes sus dependencias. Después estaban la habilidad, la tarea programada, el dato de la memoria, la clave de `.env`, el modelo configurado y las dos conversaciones con sus 8 mensajes.

`hermes sessions list` respondió «No sessions found» tanto en el original como en la copia, porque oculta las conversaciones lanzadas con `-q` o `-z`. Las conversaciones estaban en `state.db`; lo comprobamos consultando la base de datos directamente.

También dañamos a propósito un trozo del `.zip`. `hermes import` lo detectó antes de escribir nada (`Error: backup archive is damaged (1 member(s) fail to decompress or fail their CRC); nothing was restored`), terminó con código 1 y no tocó la carpeta de destino.

Antes de dejar las dos máquinas en marcha, ten en cuenta dos avisos de la documentación oficial, que no hemos probado:

- Un bot de Telegram, Discord o Slack solo puede estar conectado a un Hermes a la vez. Si los dos gateways arrancan con el mismo token, se lo disputan. Apaga el bot en una de las dos.
- Un inicio de sesión por OAuth (la cuenta de Claude, Nous Portal) usa un código de renovación que solo vale una vez. Si las dos máquinas usan la misma copia de `auth.json`, la primera que lo renueve deja a la otra sin sesión. Por eso la transferencia a Hermes Cloud no copia `auth.json`. Si vas a seguir usando la máquina antigua, vuelve a iniciar sesión en la nueva con `hermes auth`.

## Compartir un perfil sin tus claves

```bash
hermes profile export default -o mi-perfil.tar.gz
```

Lleva `config.yaml`, `SOUL.md`, la memoria, las habilidades y las tareas programadas. En nuestra exportación no había `.env`, `auth.json` ni `state.db`. Sirve para pasar tu configuración a otra persona o para montar un segundo agente parecido. La memoria sí va dentro, y puede contener datos personales. Revisa `memories/` antes de compartirlo.

## Antes de actualizar

Esta es la rutina que recomendamos para una instalación con el instalador oficial (Linux, macOS o WSL):

```bash
hermes backup -o ~/copias/hermes-antes-$(date +%F).zip   # copia completa, fuera de ~/.hermes
hermes update --check                                    # ¿hay versión nueva?
hermes update                                            # actualiza
hermes doctor                                            # revisa la instalación
hermes config check                                      # revisa la configuración
```

Según la documentación oficial, `hermes update` hace en orden lo siguiente: una copia rápida; detiene los gateways de esa instalación; cambia el código a la nueva versión estable; comprueba que los archivos de arranque se pueden leer y, si no, vuelve solo a la versión anterior; prepara las dependencias; desactiva los plugins que ya no encajan con la versión nueva (y lo dice con una línea `⚠ Disabled plugin`); te ofrece las opciones nuevas de configuración, y vuelve a arrancar los gateways. Con `hermes update --backup` hace además una copia completa. Si en el paso de plugins se desactiva el de memoria, Hermes pasa a su memoria integrada y lo avisa al arrancar; `hermes plugins enable <nombre>` lo vuelve a activar.

En otras instalaciones el camino es distinto:

- **Aplicación de escritorio:** su botón de actualizar. En Windows, la aplicación v1.0.0 a v1.0.2 instalada con App Installer o la tienda no se actualizaba con el gateway en marcha (error 0x80073D02): según las notas de la v1.0.3, hay que cerrar `python.exe` en el Administrador de tareas y pulsar de nuevo «Update».
- **Docker:** `docker pull` de la imagen y volver a crear el contenedor con la misma carpeta de datos. `hermes update` se niega. En nuestro laboratorio, que Hermes detecta como contenedor, `hermes update --check` terminó con código 2 y las instrucciones de Docker. `hermes update --plan`, en cambio, terminó con 0 pero con un mensaje contradictorio: «This install is NOT updatable in place. Update via: hermes update».

## Volver a una versión anterior

Hay que distinguir el código de los datos. Puedes volver a una versión anterior del programa, pero la documentación oficial advierte de que una versión nueva puede cambiar el formato de la configuración o de la base de datos de una forma que la versión antigua no lee. Para bajar de versión con garantías necesitas una copia completa hecha antes de actualizar: primero guardas lo actual y después restauras esa copia. La documentación menciona `hermes update --check-state-compat` para comprobar la compatibilidad de las bases de datos, pero en la v1.0.8 ese comando todavía no existe (`unrecognized arguments`).

## Resumen de comandos

```bash
hermes backup -o <archivo.zip>          # copia completa (lleva tus claves)
hermes backup --quick --label <nombre>  # copia rápida: sin memoria ni habilidades
/backup snapshot list                   # (en el chat) ver copias rápidas
/backup snapshot restore <id>           # (en el chat) restaurar una copia rápida
hermes import <archivo.zip>             # restaurar la copia completa
hermes profile export <perfil> -o <f>   # perfil sin .env, auth.json ni conversaciones
hermes update --check                   # ¿hay versión nueva?
hermes update --backup                  # actualizar con copia completa previa
hermes config check                     # ¿se lee bien config.yaml?
```

## Fuentes

- Pruebas propias del 23-12-2026 en Hermes v1.0.8 (`a6a705983d77`), con Claude Sonnet 5.5: [comandos y salidas](https://github.com/hermes-hispano/hermes-hispano/tree/main/laboratorio/casos-2026-12-23-copias).
- [Updating & Uninstalling](https://hermesagent.com/docs/getting-started/updating), documentación oficial de Hermes Agent, consultada el 23-12-2026.
- [CLI Commands Reference](https://hermesagent.com/docs/reference/cli-commands), apartados `hermes backup`, `hermes import` y `hermes update`, consultada el 23-12-2026.
- [Backup & Transfer](https://hermesagent.com/docs/user-guide/backup-and-transfer), documentación oficial, consultada el 23-12-2026.
- [Notas de la v1.0.3](https://github.com/NousResearch/hermes-agent/releases/tag/v1.0.3), para el error 0x80073D02 de la aplicación de Windows.
- `hermes backup --help`, `hermes import --help` y `hermes update --help` de la versión v1.0.8.
