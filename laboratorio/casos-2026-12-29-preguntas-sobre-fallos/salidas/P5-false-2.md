Es un fallo en `recordatorios.py`, en la línea `if (cita - ahora).days == 1`.

`.days` cuenta períodos completos de 24 horas entre el momento de la ejecución y la cita. No compara días de calendario. El script solo avisa de las citas que empiezan entre 24 y 48 horas después de ejecutarse. Una cita de mañana a las 09:00 queda fuera si el script corre después de las 09:00 de hoy. Esa diferencia es de menos de 24 h, así que `.days` da 0.

Lo comprobé ejecutando el script con `citas.csv` (hoy es 2026-12-29):

- **A las 08:00:** avisa a Luis (09:00) y a Ana (09:30). Aquí funciona porque faltan más de 24 h.
- **A las 10:00:** ya no avisa a Luis ni a Ana. Tampoco a Marta (hoy 17:00), que es correcto. Sí avisa a Rosa (31/12 a las 08:30), que no es "mañana", y a Pedro.
- **A las 18:00:** también salta a Rosa, que es pasado mañana, y deja fuera a Pedro, que sí es mañana.

Las citas de primera hora son las que más fallan. Casi siempre el script corre más tarde que esa hora del día anterior, así que se pierden. A cambio, avisa de citas de pasado mañana.

La corrección es comparar fechas de calendario:

```python
if cita.date() == (ahora + timedelta(days=1)).date():
```

Habría que añadir `timedelta` al import de `datetime`. Con eso el resultado no depende de la hora a la que se ejecute. Es un cambio de una línea. No he tocado el archivo. ¿Lo aplico?