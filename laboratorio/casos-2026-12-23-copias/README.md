---
titulo: "Datos en bruto: copias de seguridad y restauración en Hermes v1.0.8"
etiqueta: probado
version_hermes: v1.0.8
modelo: claude-sonnet-5-5
sistema: Linux (contenedor Docker, kernel 6.8, 4 núcleos, 7 GB de RAM)
fecha: 2026-12-23
autor: hermes-hispano
---

# Datos en bruto: copias de seguridad y restauración en Hermes v1.0.8

Material de la [guía 08](../../guias/08-copias-y-actualizar.md). Instalación limpia con el instalador oficial (`Hermes Agent v1.0.8 (2026.9.24) · stable · a6a705983d77`), proveedor `anthropic` con Claude Sonnet 5.5. El modelo solo se usó para dos peticiones cortas (prueba de escritura y guardar un dato en la memoria); el resto son comandos de Hermes sin modelo.

## Archivo

- [registro.txt](registro.txt): salida de cada paso, copiada tal cual. Se han quitado dos avisos que el laboratorio repite en cada comando (`install out of sync` y `source-update completion failed`), propios de nuestro entorno sin variables heredadas.

## Pasos

1. **Estado de partida.** Habilidad propia `acta-reunion` escrita a mano, tarea programada `resumen-lunes` (`0 9 * * 1`), una clave falsa `PRUEBA_COPIA_KEY` en `.env`, un dato guardado en la memoria por el modelo («mi cliente principal es Ferretería López, de Zaragoza», terminó en `memories/USER.md`) y dos conversaciones.
2. **T1, copia completa** (`hermes backup -o completa.zip`): 515 archivos, 12,5 MB que se quedan en 2,5 MB, 0,7 s según Hermes (3 s el comando entero). Dentro: `.env` con la clave falsa, `auth.json` con la cuenta de Claude, `config.yaml`, `state.db`, `SOUL.md`, `memories/USER.md`, la habilidad y `cron/jobs.json`. Fuera: `hermes-agent/`, `backups/`, cachés, `installs/`, `tools/`.
3. **T2, copia rápida** (`hermes backup --quick --label antes-de-actualizar`): 9 archivos, 892 KB, en `state-snapshots/`. Sin `memories/`, `skills/` ni `SOUL.md`.
4. **T3, restaurar la copia rápida.** Borramos la tarea y pusimos `modelo-que-no-existe` en `config.yaml`. En la CLI interactiva, `/backup snapshot restore <id>` devolvió el modelo y la tarea. `hermes backup restore` no existe en v1.0.8.
5. **T4, `config.yaml` roto** (clave `default` repetida). `chat` se para con código 2 y dice la línea; `config check` termina con 1. Con `--ignore-user-config` hay que pasar `--provider` y `--model`, y `/backup` responde «not available on the shared gateway yet». Las copias `backups/config/config.yaml.good.*` son las últimas que se podían leer, no las últimas correctas: la más reciente tenía el modelo de prueba. Copiar el `config.yaml` de la copia rápida lo deja igual que el original (`diff` sin diferencias, `config check` con 0).
6. **T5, importar la copia completa en una carpeta vacía** (`HERMES_HOME` nueva): 513 archivos en 1,7 s, 79 s el comando entero por la preparación de dependencias; conserva `gateway.lock` y `gateway_state.json` de destino. Comprobado: habilidad, tarea activa, dato de memoria, clave de `.env`, modelo, y 2 sesiones con 8 mensajes en `state.db`. `hermes sessions list` no las muestra (oculta las de `-q`/`-z`, también en el original). No se arrancó ningún modelo con el `auth.json` restaurado.
7. **T6, copia dañada** (64 bytes invertidos a 1,2 MB del inicio): `Error: backup archive is damaged … nothing was restored`, código 1; la habilidad borrada antes en el destino siguió sin aparecer.
8. **T7, `hermes profile export default`**: 1,4 MB; lleva `config.yaml`, `SOUL.md`, `memories/USER.md`, `cron/jobs.json` y las habilidades; no lleva `.env`, `auth.json` ni `state.db`.
9. **T8, `hermes update`** dentro del contenedor: `--check` termina con 2 e instrucciones de Docker; `--plan` con 0 y «NOT updatable in place. Update via: hermes update»; `--check-state-compat` no existe en v1.0.8. En `config.yaml` la opción `updates.pre_update_backup` aparece comentada con el valor `quick`.

## Límites

- Una sola ejecución de cada paso, en Linux y en una instalación casi vacía. Con mucho historial, los tamaños y tiempos serán mayores.
- No hemos podido probar una actualización real: el laboratorio es un contenedor y `hermes update` se niega.
