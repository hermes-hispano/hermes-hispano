"""Para los procesos cuyo ejecutable vive en /srv/hh-lab (gateways que deja `hermes -z`)."""
import os, signal
for pid in os.listdir('/proc'):
    if not pid.isdigit():
        continue
    try:
        exe = os.readlink(f'/proc/{pid}/exe')
    except OSError:
        continue
    argv = open(f'/proc/{pid}/cmdline','rb').read().split(b'\0')[:2]
    argv = [a.decode(errors='ignore') for a in argv]
    if exe.startswith('/srv/hh-lab/') or any(a.startswith('/srv/hh-lab/') for a in argv):
        try:
            os.kill(int(pid), signal.SIGTERM); print('parado', pid, exe)
        except OSError:
            pass
