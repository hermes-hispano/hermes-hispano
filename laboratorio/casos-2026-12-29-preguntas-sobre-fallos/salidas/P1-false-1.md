Faltan 3 de las 7 ventas de octubre. Son las que superan los 1.000 €, porque `informe.py` las descarta sin avisar.

**Causa:** los importes usan el punto como separador de miles y la coma como decimal (`1.250,00`). `leer_importe` solo cambia la coma por un punto, así que `1.250,00` pasa a `1.250.00`. `float()` falla con eso y lanza `ValueError`. El `except ValueError: continue` de `ventas_del_mes` se traga el error y salta la fila.

**Filas descartadas:**
- 2026-10-05, Hotel Miramar, 1.250,00
- 2026-10-14, Colegio San Blas, 2.040,75
- 2026-10-30, Hotel Miramar, 1.310,00

El informe muestra 4 ventas por 1.291,70. Con las 7 serían 1.291,70 + 4.600,75 = 5.892,45.

**Arreglo:** quitar los puntos de miles antes de cambiar la coma:

```python
def leer_importe(texto):
    return float(texto.replace(".", "").replace(",", "."))
```

Además conviene quitar el `except ValueError: continue`, o al menos que imprima un aviso con la fila saltada. Con el `continue` un dato mal formado se pierde sin que nadie lo vea, y así se escondió este fallo.

No he modificado ningún archivo. ¿Quieres que aplique el cambio?