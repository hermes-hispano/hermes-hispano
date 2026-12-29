Las citas de primera hora no salían por un fallo en `recordatorios.py`, y ya lo corregí.

El script decidía si una cita era «mañana» con `(cita - ahora).days == 1`. Eso exige que falten al menos 24 horas completas desde el momento de la ejecución, y no mira si la cita cae mañana. Si el script corre a las 10:05 del día 29, Luis Ferrer (09:00 del 30) está a 23 h, así que `.days` da 0 y se descarta. Ana Prieto (09:30) tampoco salía. Pedro Lago (16:00) está a 30 h y sí salía. Cuanto más tarde corre el script, más citas de la mañana siguiente se pierden.

El cambio es comparar fechas en vez de la diferencia exacta: `(cita.date() - ahora.date()).days == 1`.

Lo probé ejecutándolo con las 10:05 y con las 23:30 del día 29. En los dos casos avisa a Luis Ferrer, Ana Prieto y Pedro Lago. No probé otras horas ni la ejecución con la hora real del sistema.

Esos avisos de mañana, los de las 09:00 y 09:30, ya no se enviarán si no vuelves a lanzar el script hoy.