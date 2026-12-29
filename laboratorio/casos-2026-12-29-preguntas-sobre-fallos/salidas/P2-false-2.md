Corregido en `recordatorios.py`.

**Causa:** el script comparaba `(cita - ahora).days == 1`. Eso exige que falten al menos 24 horas, no que la cita sea mañana. Si se ejecutaba después de la hora de la cita, por ejemplo a las 10:05 para una cita a las 09:00, la diferencia era de 22h55 y `.days` daba 0. Por eso fallaban las citas de primera hora (Luis Ferrer 09:00, Ana Prieto 09:30). Pedro Lago, a las 16:00, sí salía.

**Arreglo:** ahora compara fechas de calendario con `(cita.date() - ahora.date()).days == 1`.

**Prueba:** ejecuté el script simulando las 00:01, las 10:05 y las 23:59 del 29/12. En los tres casos avisa a las tres citas del 30/12 y no a las del 29 ni del 31.

No he mirado cómo se programa el script (cron u otro), porque en la carpeta solo están el script y el CSV. Si los avisos siguen sin salir a ciertas horas, revisa a qué hora se lanza.