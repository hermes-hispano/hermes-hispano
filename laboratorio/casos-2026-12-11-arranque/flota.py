# Lanza N Hermes a la vez contra el servidor falso, limitados a 2 CPU con taskset, y mide:
# - arranque: desde el lanzamiento hasta la primera petición POST al modelo (hora del servidor)
# - fin: desde el lanzamiento hasta que el proceso termina
# - memoria: cada 250 ms suma RSS y PSS (smaps_rollup) de todos los procesos del Hermes del laboratorio
#   (los que ejecutan el Python instalado bajo /srv/hh-lab), y apunta la memoria disponible del sistema.
# PSS reparte las páginas compartidas entre los procesos que las usan; RSS las cuenta en cada uno.
# Uso: python3 flota.py N RONDA [frio|caliente]  (requiere servidor.py escuchando en 18001)
# frio: cada instancia estrena carpeta de datos (HERMES_HOME nueva). caliente: reutiliza las carpetas
# preparadas por calentar.sh, como un perfil que ya se ha usado antes.
import json, os, subprocess, sys, threading, time, signal

AQUI = os.path.dirname(os.path.abspath(__file__))
N, RONDA = int(sys.argv[1]), sys.argv[2]
MODO = sys.argv[3] if len(sys.argv) > 3 else "frio"
HERMES = "/srv/hh-lab/home/.local/bin/hermes"
BASE = f"/srv/hh-lab/casos/arranque/n{N}-r{RONDA}" if MODO == "frio" else "/srv/hh-lab/casos/arranque/calientes"
REG = os.path.join(AQUI, "salidas", "servidor.jsonl")
LAB = "/srv/hh-lab/"

def procesos_lab():
    out = []
    for p in os.listdir("/proc"):
        if not p.isdigit(): continue
        try:
            if os.path.realpath(f"/proc/{p}/exe").startswith(LAB): out.append(int(p))
        except Exception: pass
    return out

def mem(pid):
    rss = pss = 0
    try:
        for l in open(f"/proc/{pid}/smaps_rollup"):
            if l.startswith("Rss:"): rss = int(l.split()[1])
            elif l.startswith("Pss:"): pss = int(l.split()[1])
    except Exception: pass
    return rss, pss

def disponible():
    for l in open("/proc/meminfo"):
        if l.startswith("MemAvailable:"): return int(l.split()[1])

def matar_lab():
    for p in procesos_lab():
        try: os.kill(p, signal.SIGKILL)
        except Exception: pass

muestras, parar = [], False
def muestreo():
    while not parar:
        ps = procesos_lab(); r = p = 0
        for pid in ps:
            a, b = mem(pid); r += a; p += b
        muestras.append({"t": round(time.time(), 3), "procesos": len(ps), "rss_kib": r, "pss_kib": p, "disponible_kib": disponible()})
        time.sleep(0.25)

matar_lab(); time.sleep(1)
antes = disponible()
os.makedirs(BASE, exist_ok=True)
hijos = []
for i in range(1, N + 1):
    d = f"{BASE}/i{i}"; os.makedirs(f"{d}/.hermes", exist_ok=True); os.makedirs(f"{d}/trabajo", exist_ok=True)
    if MODO == "caliente": continue
    open(f"{d}/.hermes/config.yaml", "w").write(
        f"model:\n  default: carril-{i}\n  provider: custom\n  base_url: http://127.0.0.1:18001/v1\n  api_key: no-hace-falta\n"
        "memory:\n  memory_enabled: false\n  user_profile_enabled: false\nagent:\n  max_turns: 3\n")
h = threading.Thread(target=muestreo, daemon=True); h.start(); time.sleep(0.5)
for i in range(1, N + 1):
    d = f"{BASE}/i{i}"
    env = {"HOME": d, "HERMES_HOME": f"{d}/.hermes", "PATH": "/srv/hh-lab/home/.local/bin:/usr/bin:/bin",
           "LANG": "C.UTF-8", "TERM": "xterm", "TZ": "Europe/Madrid", "HERMES_WRITE_SAFE_ROOT": d}
    t0 = time.time()
    pr = subprocess.Popen(["taskset", "-c", "0,1", HERMES, "-z", "Responde solo OK", "--yolo"], cwd=f"{d}/trabajo", env=env,
                          stdout=open(f"{d}/salida.txt", "w"), stderr=subprocess.STDOUT)
    hijos.append((i, t0, pr))
fines = {}
limite = time.time() + 600
while len(fines) < N and time.time() < limite:
    for i, t0, pr in hijos:
        if i not in fines and pr.poll() is not None: fines[i] = (time.time(), pr.returncode)
    time.sleep(0.1)
time.sleep(1); parar = True; h.join()
matar_lab()
# primera petición POST de cada carril
primera = {}
for l in open(REG):
    e = json.loads(l)
    if e["metodo"] == "POST" and e.get("modelo", "").startswith("carril-"):
        i = int(e["modelo"].split("-")[1])
        if i > N: continue
        t0 = next(t for j, t, _ in hijos if j == i)
        if e["t"] >= t0 - 1 and i not in primera: primera[i] = e["t"]
res = {"n": N, "ronda": RONDA, "modo": MODO, "cpus": "0,1", "disponible_antes_kib": antes, "instancias": []}
for i, t0, pr in hijos:
    salida = open(f"{BASE}/i{i}/salida.txt").read()
    res["instancias"].append({"i": i, "arranque_s": round(primera[i] - t0, 2) if i in primera else None,
                              "fin_s": round(fines[i][0] - t0, 2) if i in fines else None,
                              "codigo": fines[i][1] if i in fines else "timeout", "respuesta_ok": "OK" in salida})
res["pico_rss_mib"] = round(max(m["rss_kib"] for m in muestras) / 1024)
res["pico_pss_mib"] = round(max(m["pss_kib"] for m in muestras) / 1024)
res["max_procesos"] = max(m["procesos"] for m in muestras)
res["minimo_disponible_mib"] = round(min(m["disponible_kib"] for m in muestras) / 1024)
json.dump(muestras, open(os.path.join(AQUI, "salidas", f"muestras-{MODO}-n{N}-r{RONDA}.json"), "w"))
with open(os.path.join(AQUI, "salidas", "resultados.jsonl"), "a") as f: f.write(json.dumps(res) + "\n")
print(json.dumps(res, ensure_ascii=False))
