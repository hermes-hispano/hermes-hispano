# Prepara 8 carpetas de datos de Hermes (una por instancia) ejecutando cada una una vez, en serie.
# Así la medición "caliente" no incluye la preparación de dependencias de la primera vez.
# Uso: python3 calentar.py  (requiere servidor.py escuchando en 18001)
import os, subprocess, time
BASE = "/srv/hh-lab/casos/arranque/calientes"
for i in range(1, 9):
    d = f"{BASE}/i{i}"; os.makedirs(f"{d}/.hermes", exist_ok=True); os.makedirs(f"{d}/trabajo", exist_ok=True)
    open(f"{d}/.hermes/config.yaml", "w").write(
        f"model:\n  default: carril-{i}\n  provider: custom\n  base_url: http://127.0.0.1:18001/v1\n  api_key: no-hace-falta\n"
        "memory:\n  memory_enabled: false\n  user_profile_enabled: false\nagent:\n  max_turns: 3\n")
    env = {"HOME": d, "HERMES_HOME": f"{d}/.hermes", "PATH": "/srv/hh-lab/home/.local/bin:/usr/bin:/bin",
           "LANG": "C.UTF-8", "TERM": "xterm", "TZ": "Europe/Madrid", "HERMES_WRITE_SAFE_ROOT": d}
    t0 = time.time()
    subprocess.run(["/srv/hh-lab/home/.local/bin/hermes", "-z", "Responde solo OK", "--yolo"], cwd=f"{d}/trabajo", env=env,
                   stdout=open(f"{d}/calentar.txt", "w"), stderr=subprocess.STDOUT, timeout=600)
    subprocess.run(["/srv/hh-lab/home/.local/bin/hermes", "gateway", "stop"], env=env, capture_output=True, timeout=60)
    print(i, round(time.time() - t0, 1), flush=True)
