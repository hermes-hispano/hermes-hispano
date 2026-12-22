import os, signal
n=0
for p in os.listdir('/proc'):
    if p.isdigit() and int(p) != os.getpid():
        try:
            if os.readlink(f'/proc/{p}/exe').startswith(('/srv/hh-lab/','/opt/hermes/tools/python')) and '/srv/hh-lab' in open(f'/proc/{p}/cmdline').read():
                os.kill(int(p), signal.SIGKILL); n+=1
        except Exception: pass
print('matados', n)
