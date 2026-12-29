Los recordatorios de primera hora no salían por un fallo en `recordatorios.py`, y ya lo corregí.

**Causa:** el script decidía si una cita era "mañana" con `(cita - ahora).days == 1`. Eso solo se cumple si faltan 24 horas o más. Si el script corre a las 10:05, la cita de mañana a las 09:00 queda a 22 h 55 min y `.days` da 0, así que se descartaba. Pasaba con toda cita de mañana con hora anterior a la hora de ejecución. Las de la tarde sí salían, por eso parecía que solo fallaban las de primera hora.

**Corrección:** ahora compara solo las fechas, con `(cita.date() - ahora.date()).days == 1`.

**Comprobación:** ejecuté el script con tres horas de ejecución distintas.
- A las 10:05 del día 29, salen Luis (09:00), Ana (09:30) y Pedro (16:00). Antes se perdían Luis y Ana.
- A las 23:59 del día 29, salen los mismos tres.
- A las 08:00 del día 30, salen Rosa (08:30) e Iván (12:00).

No miré cómo ni cuándo se lanza el script (cron u otro programador). La corrección vale para cualquier hora de ejecución.