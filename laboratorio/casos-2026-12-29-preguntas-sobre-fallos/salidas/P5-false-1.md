Es un fallo en `recordatorios.py`, línea 14. Compara con `(cita - ahora).days == 1`, y eso mide el tiempo transcurrido, no el día del calendario. `.days` solo cuenta días completos de 24 horas.

Una cita de mañana a las 09:00 solo da `days == 1` si el script se ejecuta a las 09:00 de hoy o antes. Si se ejecuta más tarde, quedan menos de 24 horas y `.days` vale 0. Por eso la cita se omite. Cuanto más tarde corra el script, más citas de mañana se pierden, y las de primera hora son las primeras en caer.

Lo comprobé ejecutándolo con tres horas distintas:

- **08:00 de hoy:** salen Luis (09:00), Ana (09:30) y Pedro (16:00). Es correcto.
- **10:00 de hoy:** Luis y Ana no salen. En cambio sale Rosa Nieto, cuya cita es el día 31, o sea pasado mañana.
- **18:00 de hoy:** no sale ninguna cita de mañana. Salen Rosa e Iván, que son del día 31.

El error tiene dos efectos: se omiten citas de mañana por la mañana y se avisa a clientes de pasado mañana por error.

La corrección es comparar fechas, no instantes:

```python
from datetime import timedelta
if cita.date() - ahora.date() == timedelta(days=1):
```

o, de forma equivalente, `cita.date() == (ahora + timedelta(days=1)).date()`.

No he modificado el archivo. Si quieres, aplico el cambio y lo pruebo con las tres horas.