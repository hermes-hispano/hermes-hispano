# Casos 2026-12-24: misma tarea repetida y reformulada

Datos del artículo [Una ejecución no es una medida](../../articulos/2026-12-24-una-ejecucion-no-es-una-medida.md). Hermes v1.1.0 (commit 064c0c9df2d1), claude-sonnet-5-5 con la cuenta de Claude, `hermes -z`, memoria desactivada, `agent.max_turns: 30`.

- `proyecto/`: proyecto de partida (5 pruebas con unittest). Cada ejecución trabaja sobre una copia limpia.
- `instrucciones.txt`: redacciones A y B de la misma petición.
- `correr.sh`: tanda A1, B1, A2, B2, A3, B3. Variable `HERMES` para usar tu propio `hermes`.
- `comprobar.py`: comprobación oculta (batería del proyecto y 5 llamadas a la herramienta por fuera) y decisiones no puntuadas (N=0, N negativo, líneas y pruebas añadidas).
- `matar.py`: para entre ejecuciones el gateway que deja `hermes -z`.
- `resultados.jsonl`: una línea por ejecución con comprobaciones, tiempo y tokens.
- `salidas/`: respuesta final (`.txt`), cambios (`.diff`) y uso de tokens (`.uso.json`) de cada ejecución.
