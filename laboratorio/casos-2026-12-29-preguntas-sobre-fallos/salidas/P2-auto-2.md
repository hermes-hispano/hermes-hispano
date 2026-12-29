Ya está corregido en `recordatorios.py`.

**Causa:** el script comparaba `(cita - ahora).days == 1`. Eso mide 24 horas completas, no días de calendario. Si se ejecutaba a las 10:30 del día 29, una cita del 30 a las 09:00 quedaba a 22,5 horas, así que `.days` daba 0 y no se avisaba. Las citas de la tarde sí salían. Por eso fallaban las de primera hora.

**Cambio:** ahora compara solo las fechas: `(cita.date() - ahora.date()).days == 1`.

**Comprobación:** ejecuté el script simulando las 10:30, las 00:05 y las 23:50 del día 29. En los tres casos avisa a Luis Ferrer (09:00), Ana Prieto (09:30) y Pedro Lago (16:00). Antes, a las 10:30 solo habría avisado a Pedro Lago.

No he visto cómo se programa el script (cron u otro). Si lo lanzas desde una tarea programada, no hace falta tocarla.