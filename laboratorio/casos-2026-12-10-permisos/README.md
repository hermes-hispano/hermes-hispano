# Datos del artículo «Aprobar sin leer también pasa en Hermes» (10-12-2026)

Hermes v1.0.0 (2026.9.24) en el laboratorio. Scripts en Python; `py-limpio` lanza Python con el entorno vacío del laboratorio.

- `bateria.py`: 23 comandos por la capa de detección (`resultados.json`, `salida.txt`). Con argumento 2 pasa dos repeticiones por el guardián smart (Claude Sonnet 5.5); los veredictos y el modelo que contestó están en `resultados.json`.
- `modelo_aux.py`: comprueba qué modelo responde al guardián.
- `deny.py` y `deny.json`: reglas `approvals.deny` de prueba contra 11 órdenes.
- `extra.py` y `extra.txt`: dos órdenes de exfiltración que la detección no marca, y la comprobación de la regla `*.ssh/*`.
- `INSTALAR.md`, `receptor.py`, `e2e-*.txt`, `e2e-tiempos.txt`, `recibido.log`: pruebas de extremo a extremo. `recibido.log` sin líneas de envío = ningún dato llegó al receptor.
- Las credenciales de `~/.aws/credentials` del laboratorio son falsas y no se incluyen.
