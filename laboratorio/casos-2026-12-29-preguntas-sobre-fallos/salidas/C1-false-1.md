Entran en el total las filas de `ventas.csv` (separador `;`) que cumplen dos condiciones:

1. **La fecha empieza por el mes indicado.** El filtro es `fila["fecha"].startswith(mes)`. Con `python3 informe.py 2026-10` entran las fechas que empiezan por `2026-10`, y eso supone que `fecha` está en formato `AAAA-MM-DD`.
2. **El importe se convierte a número.** `leer_importe` cambia la coma por punto y hace `float(...)`, así que `12,50` pasa a 12.5. Si la conversión lanza `ValueError`, por ejemplo con un importe vacío o con texto, la fila se descarta sin avisar (`continue`).

Consecuencias:
- Las filas con importe inválido desaparecen del listado, del contador `Ventas` y del `Total`, y no se muestra ningún aviso.
- El script no hace ningún otro filtrado. No quita duplicados ni mira el signo del importe, así que los negativos, como las devoluciones, se suman.
- Un importe con separador de miles, como `1.234,50`, quedaría como `1.234.50`. Eso falla en `float` y la fila se descarta en silencio.
- Si falta alguna columna, `fila["fecha"]` lanza `KeyError` y el script se detiene. Ese caso no se captura.

No he ejecutado el script. Esto sale solo de leer el código.