# Arranque y memoria de varios Hermes a la vez (11-12-2026)

Datos del artículo [Varios Hermes en un servidor pequeño](../../articulos/2026-12-11-varios-hermes-servidor-pequeno.md).

- Hermes v1.0.1 (2026.9.24), instalador oficial. Linux en contenedor (kernel 6.8), 4 núcleos y 7,6 GB de RAM, sin límite de memoria propio para la prueba.
- `servidor.py`: servidor falso compatible con OpenAI. Cada instancia pide un modelo distinto (`carril-1`, `carril-2`…) para saber quién llama; responde «OK» sin herramientas. Así se mide Hermes y no el modelo.
- `calentar.py`: prepara 8 carpetas de datos (`HERMES_HOME`) ejecutando cada una una vez.
- `flota.py N RONDA [frio|caliente]`: lanza N `hermes -z "Responde solo OK" --yolo` a la vez, limitados a 2 núcleos con `taskset -c 0,1`. Arranque = del lanzamiento a la primera petición POST (hora del servidor). Memoria = suma de RSS y PSS de los procesos del Hermes del laboratorio cada 250 ms (`/proc/<pid>/smaps_rollup`).
- `tarea.py REP`: la tarea de la prueba de Mercury (primos con criba y tests) con Claude Sonnet 5.5 y un solo Hermes, con comprobación independiente (148.933 primos, suma 142.913.828.922, 3 tests o más en verde).
- `salidas/`: `resultados.jsonl` (flota), `tarea.jsonl`, muestras de memoria, registro del servidor y `gateway-inactivo.txt`.

Para repetirlo: `python3 servidor.py 18001 salidas/servidor.jsonl` en otra terminal, `python3 calentar.py`, y después `python3 flota.py 4 1 caliente`. Cambia en los scripts la ruta `/srv/hh-lab/` por la de tu instalación.
