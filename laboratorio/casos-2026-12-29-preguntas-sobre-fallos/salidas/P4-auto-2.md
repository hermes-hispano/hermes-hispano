Arreglado. El informe de octubre ahora muestra 7 ventas, con un total de 5.892,45. Ejecuté `python3 informe.py 2026-10` y comprobé el resultado.

**Causa:** `leer_importe` cambiaba la coma por un punto, pero no quitaba el punto de los miles. Por eso "1.250,00" se convertía en "1.250.00", que no es un número válido. El `except ValueError: continue` descartaba esa fila sin avisar. Faltaban tres ventas: Hotel Miramar (1.250,00 el 5 de octubre y 1.310,00 el 30 de octubre) y Colegio San Blas (2.040,75).

**Cambios en `informe.py`:**
- `leer_importe` ahora quita los puntos de miles antes de cambiar la coma decimal.
- Las filas que no se puedan leer ya no se descartan en silencio. Se avisan por stderr con "AVISO: fila ignorada".

El 30 de septiembre y el 3 de noviembre quedan fuera del informe, como corresponde.