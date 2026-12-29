Faltaban las ventas con importes de más de mil euros. Ya está corregido en `informe.py`.

**Causa:** `leer_importe` solo cambiaba la coma por un punto. "1.250,00" se convertía en "1.250.00", `float()` fallaba y el `except ValueError: continue` descartaba la fila sin avisar. Se perdían tres ventas de octubre: Hotel Miramar (1.250,00 y 1.310,00) y Colegio San Blas (2.040,75). Solo salían 4 ventas, por 1.291,70 en total.

**Corrección:** ahora quita primero el punto de millares y después cambia la coma por punto.

**Resultado de octubre:** 7 ventas, total 5.892,45. Las ventas del 30/09 y del 03/11 quedan fuera, como debe ser.

El `except ValueError: continue` sigue ahí, así que cualquier fila con un formato que el código no entienda se volverá a omitir sin avisar. Conviene que muestre un aviso en lugar de saltarla. No he tocado esa parte.