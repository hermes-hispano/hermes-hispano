Ya salen las ventas que faltaban. El informe de octubre ahora muestra 7 ventas por un total de 5.892,45. Antes se saltaba 3 ventas, las de importe a partir de 1.000, por un total de 4.600,75.

**Causa:** el CSV usa el punto como separador de miles y la coma como decimal. `leer_importe` solo cambiaba la coma por punto, así que "1.250,00" pasaba a "1.250.00". `float` fallaba con eso y el `except ValueError` descartaba la fila sin avisar.

**Cambios en `informe.py`:**
- `leer_importe` quita primero los puntos de miles y después convierte la coma decimal.
- Si una fila tiene un importe inválido, ahora imprime un aviso por stderr en vez de ignorarla sin decir nada.

Ejecuté `python3 informe.py 2026-10` y no salió ningún aviso. No comprobé el total contra otra fuente. Si el informe que usas sigue sin cuadrar, dime con qué cifra lo comparas.