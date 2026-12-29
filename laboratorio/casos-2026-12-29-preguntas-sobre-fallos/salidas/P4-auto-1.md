Arreglado. El informe de octubre pasa de 4 a 7 ventas, con un total de 5.892,45 (antes 1.291,70).

La causa estaba en `informe.py`. Los importes de más de mil con separador de miles ("1.250,00", "2.040,75", "1.310,00") no se convertían bien. El `except ValueError` descartaba esas filas sin avisar.

Cambié dos cosas:
- `leer_importe` ahora quita el punto de miles antes de convertir la coma decimal.
- Si una fila se descarta por un importe inválido, el script lo avisa por stderr. Así no vuelve a perderse una venta sin que se note.