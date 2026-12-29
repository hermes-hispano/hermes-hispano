Faltaban tres ventas de octubre en el informe: Hotel Miramar del 5/10 (1.250,00), Colegio San Blas del 14/10 (2.040,75) y Hotel Miramar del 30/10 (1.310,00). Eran justo las de importe igual o superior a 1.000.

**Causa:** `leer_importe` en `informe.py` solo cambiaba la coma por un punto. Con `1.250,00` quedaba `1.250.00`, que `float()` rechaza. El bloque `except ValueError: continue` descartaba la fila sin avisar, así que el informe salía sin error y con menos ventas.

**Cambios en `informe.py`:**
1. `leer_importe` ahora quita primero el punto de miles y luego cambia la coma decimal por un punto.
2. Las filas que no se puedan leer ya no se descartan en silencio. Se imprimen por stderr con un `AVISO`.

**Resultado:** ejecuté `python3 informe.py 2026-10` y salen 7 ventas con un total de 5.892,45. Solo ejecuté el script después de corregirlo, así que no tengo la cifra del total anterior. Las filas del 30/09 y del 03/11 se excluyen bien por ser de otro mes.