---
titulo: "Datos en bruto: tareas programadas en Hermes v1.0.0"
etiqueta: probado
version_hermes: v1.0.0
modelo: claude-sonnet-5-5
sistema: Linux (contenedor Docker, kernel 6.8, 4 núcleos, 7 GB de RAM)
fecha: 2026-12-09
autor: hermes-hispano
---

# Datos en bruto: tareas programadas en Hermes v1.0.0

Material de la [guía 05](../../guias/05-tareas-programadas.md). Instalación limpia con el instalador oficial (`Hermes Agent v1.0.0 (2026.9.24) · stable · 2e0157dd9307`), memoria desactivada, proveedor `anthropic` con Claude Sonnet 5.5. Las rutas del laboratorio se han cambiado por `~/pruebas/cron` y `~/.hermes`. Salidas copiadas tal cual; recortamos solo las líneas en blanco y el texto de sistema que Hermes antepone a cada tarea.

Scripts usados: [disco.sh](disco.sh) (modo sin agente), [precio.sh](precio.sh) (modo monitor) y [hora.sh](hora.sh) (comprobar que el planificador dispara).

## 1. Formatos de horario

Cada línea es `hermes cron create "<horario>" "Prueba de formato" --deliver local --paused`, seguida de `hermes cron resume`. «Próxima» es el campo `Next run` de `hermes cron list` el 09-12-2026 hacia las 10:04 (hora de Madrid).

| Horario escrito | Resultado | Lo que guarda Hermes | Próxima |
|---|---|---|---|
| `30m` | aceptado | `every 30m` (repetitiva) | 2026-12-09T10:34:16+01:00 |
| `every 2h` | aceptado | `every 120m` | 2026-12-09T12:04:20+01:00 |
| `0 9 * * 1-5` | aceptado | `0 9 * * 1-5` | 2026-12-10T09:00:00+01:00 |
| `2026-12-10T09:00` | aceptado | `once at 2026-12-10 09:00`, repetir 0/1 | 2026-12-10T09:00:00+01:00 |
| `every monday 9am` | aceptado | igual | 2026-12-14T09:00:00+01:00 |
| `weekdays at 9am` | aceptado | igual | 2026-12-10T09:00:00+01:00 |
| `every day at 8:30` | aceptado | igual | 2026-12-10T08:30:00+01:00 |
| `in 1m` | aceptado | `once in 1m` | (ver apartado 4) |
| `tomorrow 9am` | rechazado | `Failed to create job: Invalid schedule 'tomorrow 9am'` | |
| `mañana a las 9` | rechazado | mismo mensaje, con la lista de formatos válidos | |

## 2. Zona horaria

| Situación | `Next run` de `0 9 * * *` |
|---|---|
| Proceso con `TZ=UTC`, sin clave `timezone` en config.yaml | 2026-12-10T09:00:00+00:00 |
| Proceso con `TZ=UTC`, `timezone: "Europe/Madrid"` | 2026-12-10T09:00:00+01:00 |
| Proceso con `TZ=UTC`, `timezone: "Madrid"` (mal escrita) | 2026-12-10T09:00:00+00:00 |
| `--timezone America/Mexico_City` | 2026-12-09T09:00:00-06:00 |
| Una vez, `2026-12-10T09:00 --timezone America/Mexico_City` | 2026-12-10T09:00:00-06:00 |

`hermes doctor` con la zona mal escrita:

```
◆ Config Structure
  ✗ timezone 'Madrid' is not a valid IANA zone name
    → Use an IANA zone name such as America/New_York or Asia/Tokyo (see `timedatectl list-timezones`). With an invalid value the agent clock and cron schedules silently fall back to server-local time. HERMES_TIMEZONE overrides this key when set.
```

## 3. Ejecución sin gateway (`hermes cron run <id>`)

Sin gateway, `hermes cron list` termina con:

```
⚠  Scheduler is not ready for profile 'default': no gateway serves it and no fresh ticker heartbeat.
```

`hermes cron run` ejecutó cada tarea al momento (`Ran now: succeeded.`). Consumo leído de `~/.hermes/cron/usage_audit.jsonl`:

| Tarea | Modo | Resultado | Tokens entrada / salida | Tiempo |
|---|---|---|---|---|
| agente-archivo (`--workdir`, escribir informe.txt) | agente | `2026-12-09 10:07:37 CET tarea programada OK` | 27.659 / 159 | ~23 s (10:07:15 a 10:07:39) |
| script-disco (`--script disco.sh --no-agent`) | sin agente | `Disco al 35 % (umbral 1 %)` | ninguno | < 1 s |
| monitor-precio, 1.ª ejecución | monitor | base: «Primera observación: el precio vigilado es 100 EUR…» | 13.760 / 58 | |
| monitor-precio, 2.ª, sin cambios | monitor | `**Status:** no_change (agent run suppressed)` | ninguno | 6 s |
| monitor-precio, 3.ª, precio.txt a 85 EUR | monitor | «El precio vigilado bajó de 100 EUR a 85 EUR…» | 13.816 / 45 | 9 s |

En la tercera, el texto que recibe el modelo incluye:

```diff
--- previous
+++ current
@@ -1 +1 @@
-Precio: 100 EUR
+Precio: 85 EUR
```

Cada ejecución deja un archivo en `~/.hermes/cron/output/<id>/<fecha>.md` con la instrucción completa y la respuesta, y una fila en `hermes cron runs`:

```
984cb049b0274d2bb54fd90cb559cf86  completed  delivery=nothing sent  job=71b14991de9a  source=direct  2026-12-09T10:08:28+01:00
```

## 4. Ejecución con gateway

`hermes cron status` con el gateway en marcha:

```
✓ Gateway is running — cron jobs will fire automatically
  Ticker heartbeat: 13s ago
```

Tarea `in 1m` con `--script hora.sh --no-agent`: creada a las 10:09:45, `planificador.txt` recibe `10:11:31 ejecutada por el planificador`. Después la tarea ya no aparece en `hermes cron list`.

## 5. Pedirlo en el chat, en español

Instrucción: «Programa una tarea para los días laborables a las 9 de la mañana que lea el archivo …/precio.txt y me diga el precio. Entrega local.» Tiempo: 16 s, 6 llamadas a herramientas. Tarea creada:

```
  961fe085960f [active]
    Name:      Precio diario
    Schedule:  0 9 * * 1-5
    Next run:  2026-12-10T09:00:00+01:00
    Deliver:   local
    Timezone:  Europe/Madrid
```
