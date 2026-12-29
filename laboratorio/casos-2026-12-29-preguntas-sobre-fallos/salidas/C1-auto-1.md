`informe.py` lee `ventas.csv` (separador `;`) y suma una venta al total solo si cumple estas dos condiciones:

1. **El mes coincide.** La `fecha` tiene que empezar por el texto que pasas como argumento (línea 14). Con `python3 informe.py 2026-10` entran las filas cuya fecha empieza por `2026-10`. Esto da por hecho que las fechas están en formato `AAAA-MM-DD`.
2. **El importe se puede convertir a número.** `leer_importe` cambia la coma por punto y hace `float(...)`, así que `12,50` vale 12.5 (líneas 6-7). Si la conversión falla con `ValueError`, por ejemplo con un importe vacío, con texto o con un formato como `1.234,50`, la fila se descarta sin avisar (líneas 16-19).

El total es la suma de los importes de las filas que pasan ambos filtros. El script imprime también cuántas ventas entraron.

Hay tres cosas que conviene saber:
- Las filas con importe inválido no generan ningún aviso. Pueden faltar del total sin que lo notes.
- Un importe con separador de miles, como `1.234,50`, se convierte en `1.234.50` y falla, así que esa fila se descarta.
- No se filtra por cliente, por estado ni por importes negativos. Las devoluciones o abonos con importe negativo se restan del total.