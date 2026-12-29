Faltan ventas porque `informe.py` descarta en silencio los importes de 1.000 o más. No lo ejecuté. Lo deduje leyendo el código y el CSV.

**Causa:** `leer_importe` solo cambia la coma decimal por un punto: `texto.replace(",", ".")`. El CSV usa el formato español, con punto de millares y coma decimal. Un importe como `1.250,00` pasa a `1.250.00`, y `float()` lanza `ValueError`. En `ventas_del_mes`, el `except ValueError: continue` se traga el error sin avisar y la fila desaparece del informe.

**Filas de octubre afectadas (3 de 7):**
- 2026-10-05, Hotel Miramar, 1.250,00
- 2026-10-14, Colegio San Blas, 2.040,75
- 2026-10-30, Hotel Miramar, 1.310,00

Suman 4.600,75 € que no aparecen. El informe muestra 4 ventas (180,50 + 295,00 + 176,00 + 640,20 = 1.291,70) y debería mostrar 7.

Las filas del 30/09 y del 03/11 se excluyen correctamente por el filtro de mes. Los importes menores de 1.000 se leen bien porque no llevan punto de millares.

**Arreglo posible**, que no he aplicado: quitar primero los puntos de millares con `texto.replace(".", "").replace(",", ".")`. Además convendría que el `except` avise o falle, para que no se pierdan filas sin que nadie lo note.