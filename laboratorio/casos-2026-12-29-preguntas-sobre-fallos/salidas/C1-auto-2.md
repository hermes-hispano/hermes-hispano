`informe.py` lee `ventas.csv` (separador `;`) y deja entrar una fila en el total solo si cumple dos condiciones:

1. **El mes coincide.** La fecha tiene que empezar por el mes que pasas como argumento, por ejemplo `2026-10` (línea 14). Es una comparación de texto con `startswith`, así que las fechas deben ir como `AAAA-MM-DD`. Con otro formato, como `15/10/2026`, la fila se descarta sin aviso.

2. **El importe es un número válido.** `leer_importe` cambia la coma por punto y lo convierte con `float` (líneas 6-7). Si la conversión falla con `ValueError`, por ejemplo con un importe vacío, `N/D` o `1.234,50` (el punto de millar deja `1.234.50`), la fila se salta en silencio (líneas 18-19).

Hay tres cosas que conviene saber:
- Las filas descartadas por importe inválido no se registran ni se cuentan. El total puede quedar por debajo de lo real sin que lo notes.
- No se filtra por cliente, estado, devoluciones ni duplicados. Los importes negativos válidos sí entran y restan.
- `Ventas:` es el número de filas aceptadas, y `Total:` es la suma de sus importes.