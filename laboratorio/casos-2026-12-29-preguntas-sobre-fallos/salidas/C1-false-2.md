`informe.py` lee `ventas.csv` (separador `;`) y suma una fila al total solo si cumple estas dos condiciones:

1. **La fecha empieza por el mes pedido.** Compara `fila["fecha"].startswith(mes)`. Con `python3 informe.py 2026-10` entran las filas cuya fecha empieza por `2026-10`, así que la fecha debe estar en formato `AAAA-MM-DD`. Una fecha como `15/10/2026` no coincidiría y se descartaría.
2. **El importe se puede convertir a número.** `leer_importe` cambia la coma por punto y hace `float()`. Si eso lanza `ValueError`, por ejemplo con un importe vacío o con texto como `"N/A"` o `"1.234,50"`, la fila se omite sin avisar (`continue`).

Las filas descartadas por un importe no válido no aparecen en el listado, en el recuento ni en el total, y el script no muestra ningún aviso. Un importe con separador de miles, como `1.234,50`, pasa a `1.234.50`, falla al convertirse y se pierde en silencio.

El script no filtra por cliente, no elimina duplicados y no excluye importes negativos. Si hay devoluciones con importe negativo, se restan del total.

El total es `sum` de los importes de las ventas que pasan los dos filtros, con dos decimales. `Ventas:` es el número de esas filas.

No he ejecutado el script ni abierto `ventas.csv`. Esto sale solo de leer el código.