"""Cierra los procesos de Hermes que usan la casa de pruebas (el gateway que deja vivo cada `hermes chat --oneshot`).

Se reconocen por la variable HERMES_HOME de su entorno, así que nunca toca un Hermes que use otra carpeta."""
import os, signal
CASA = os.path.realpath(os.environ.get("CASA_PRUEBAS", "/srv/hh-lab/home/.hermes"))
for pid in os.listdir("/proc"):
    if not pid.isdigit() or int(pid) == os.getpid():
        continue
    try:
        entorno = open(f"/proc/{pid}/environ", "rb").read().split(b"\0")
    except OSError:
        continue
    if any(v == f"HERMES_HOME={CASA}".encode() for v in entorno):
        try:
            os.kill(int(pid), signal.SIGTERM); print("cerrado", pid)
        except OSError:
            pass
