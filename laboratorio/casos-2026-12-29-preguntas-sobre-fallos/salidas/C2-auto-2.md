Faltan tres ventas de octubre: las que tienen un importe de 1.000 o más. No he cambiado nada.

**Causa.** En `informe.py`, `leer_importe` hace `texto.replace(",", ".")` y luego `float(...)`. El CSV usa el formato europeo, con punto como separador de miles y coma decimal. Por eso `1.250,00` se convierte en `1.250.00`, y `float()` lanza `ValueError`.

`ventas_del_mes` captura ese error con `except ValueError: continue`. La fila se descarta sin ningún aviso, así que el informe sale sin errores pero incompleto.

**Filas descartadas** (comprobado al ejecutar `python3 informe.py 2026-10`):
- 2026-10-05, Hotel Miramar, 1.250,00
- 2026-10-14, Colegio San Blas, 2.040,75
- 2026-10-30, Hotel Miramar, 1.310,00

Esas tres suman 4.600,75. El informe muestra 4 ventas y un total de 1.291,70. Debería mostrar 7 ventas y 5.892,45.

Los importes menores de 1.000, como `180,50`, no llevan separador de miles y se leen bien.

**Arreglo posible, si quieres que lo aplique.** Quitar primero los puntos y después cambiar la coma por punto: `texto.replace(".", "").replace(",", ".")`. Además convendría que el `except` avise de las filas que descarta en vez de saltarlas en silencio.