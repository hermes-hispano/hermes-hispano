Ya está arreglado en `recordatorios.py`.

**Causa:** el script comparaba `(cita - ahora).days == 1`. Eso mide las 24 horas completas que faltan hasta la cita, no el día del calendario. Si el script corre a las 10:00 del día anterior, una cita a las 09:00 queda a 23 horas, así que `.days` da 0 y se omite. Las citas de la tarde sí salían. Cuanto más temprano era la cita, más probable era que se perdiera.

**Cambio:** ahora compara solo las fechas: `(cita.date() - ahora.date()).days == 1`.

**Comprobación:** ejecuté el script simulando el 29/12 a las 08:00, a las 10:30 y a las 23:59. Las tres veces avisó a Luis Ferrer (09:00), Ana Prieto (09:30) y Pedro Lago (16:00). Antes del cambio, a las 10:30 solo habría avisado a Pedro.

No hay ningún cron job configurado en Hermes para este script, así que lo que lo lance a diario lo tendrás configurado fuera de aquí. Con la corrección da igual a qué hora corra.