Ya está corregido en `recordatorios.py`.

**Causa:** el script comparaba `(cita - ahora).days == 1`, que cuenta días de 24 horas completas, no días de calendario. Ejecutado a las 10:05 del 29, una cita del 30 a las 09:00 queda a 22h55. `.days` da 0 y se omite. Por eso fallaban las citas de primera hora, y también las de mañana a una hora anterior a la de ejecución.

Además, había un fallo en sentido contrario. El mismo día 29 a las 10:05, el script avisaba a Rosa Nieto, que tiene cita el 31, o sea pasado mañana.

**Cambio:** ahora compara fechas, con `(cita.date() - ahora.date()).days == 1`.

**Comprobación:** con la fecha simulada 2026-12-29 a las 10:05, antes salían Pedro Lago y Rosa Nieto (esta última por error). Ahora salen Luis Ferrer (09:00), Ana Prieto (09:30) y Pedro Lago (16:00). El resultado es el mismo ejecutando a las 00:01 y a las 23:59. Solo probé el script con esas fechas simuladas. No toqué el sistema que envía los avisos, si es que hay uno aparte.