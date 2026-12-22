# Datos del laboratorio «execute_code y la aprobación de comandos» (22-12-2026)

Hermes v1.0.8 (commit a6a705983d77) instalado con el instalador oficial en el laboratorio, y el código de la PR #174468 (commit cc911f71f6, rama principal más el arreglo) en una copia aparte. `py-limpio` lanza el Python de Hermes con el entorno vacío del laboratorio; `HH` elige la carpeta de configuración.

## Puerta de aprobación, sin ejecutar nada

- `bateria_ec.py <árbol> <cli|q> <salida.json>`: 13 scripts por `check_execute_code_guard` y su orden de terminal equivalente por `check_all_command_guards`, con `home-manual/config.yaml` (`approvals.mode: manual`). `cli` pone `HERMES_INTERACTIVE=1`; `q` añade la marca de sesión de una sola orden. Un panel falso anota cada pregunta y la deniega.
- `v108-cli.*` y `v108-q.*`: v1.0.8. `pr-cli.*` y `pr-q.*`: PR #174468.
- `politica_main.py` y `politica-main.txt`: `approvals.tools: {execute_code: ask}` (`home-ask/config.yaml`) evaluado con el código de la rama principal.
- `control_py.py` y `control-py.txt`: la terminal ante `python3 borrar.py`, `python3 -c` y `bash limpiar.sh`.

## Sesiones reales con claude-sonnet-5-5 (cuenta de Claude)

- `e2e.py <id> <T|E|H|S>`: CLI interactiva (`hermes chat --cli -q`) dentro de un pty, con `approvals.mode: manual`. Mira si aparece el panel y si la carpeta `./datos` desaparece; no contesta al panel. Resultados en `e2e.jsonl`, transcripciones limpias en `sesiones/`.
  - T1, T2: terminal. E1, E2: `execute_code` con `subprocess`. H1: `execute_code` que llama a `terminal()`.
  - Easc1: como E, con `approvals.tools: {execute_code: ask}` en la configuración (sin efecto en v1.0.8).
  - Edis1: como E, con `hermes tools disable code_execution` (240 s porque el programa espera a que la carpeta cambie; el modelo contestó a los ~10 s).
- `una-orden/` y `unaorden.jsonl`: `hermes -z` (z1, zE, zE2, zT, zT2; zTm con modo manual; zEasc con `approvals.tools`) y `hermes chat --oneshot -q` (q1, qTm). `carpeta_existe: false` = borrada.
- `matar.py`: cierra los procesos del laboratorio entre sesiones.

Coste: 17 sesiones, 0,27 $ estimados por Hermes a precio de API (casi todo en caché), pagados con la cuenta de Claude; 0 € de OpenRouter.
