# Ejecuta Hermes una vez contra modelo.py con el servidor MCP de 106 herramientas.
# Modos: on = configuración por defecto (tools.tool_search sin tocar, "auto");
#        off = tools.tool_search.enabled: off; nolist = búsqueda activa pero sin catálogo (listing: off).
# Uso: python3 ejecutar.py MODO RONDA   (requiere modelo.py escuchando en 18011)
import os, subprocess, sys, time
AQUI = os.path.dirname(os.path.abspath(__file__))
MODO, RONDA = sys.argv[1], sys.argv[2]  # RONDA es solo una etiqueta (p. ej. 1, 2, 3, es)
d = f"/srv/hh-lab/casos/busqueda-herramientas/{MODO}-r{RONDA}"
os.makedirs(f"{d}/.hermes", exist_ok=True); os.makedirs(f"{d}/trabajo", exist_ok=True)
ts = {"on": "", "off": "tools:\n  tool_search:\n    enabled: \"off\"\n",
      "nolist": "tools:\n  tool_search:\n    enabled: \"on\"\n    listing: \"off\"\n"}[MODO]
modelo = {"on": "lab-on", "off": "lab-off", "nolist": "lab-nolist"}[MODO]
open(f"{d}/.hermes/config.yaml", "w").write(
    f"model:\n  default: {modelo}\n  provider: custom\n  base_url: http://127.0.0.1:18011/v1\n  api_key: no-hace-falta\n"
    "memory:\n  memory_enabled: false\n  user_profile_enabled: false\nagent:\n  max_turns: 8\n" + ts +
    f"mcp_servers:\n  orgsim:\n    command: /usr/bin/python3\n    args: [\"{AQUI}/servidor_mcp.py\"]\n"
    f"    env:\n      MCP_LOG: {d}/mcp_llamadas.jsonl\n")
env = {"HOME": d, "HERMES_HOME": f"{d}/.hermes", "PATH": "/srv/hh-lab/home/.local/bin:/usr/bin:/bin",
       "LANG": "C.UTF-8", "TERM": "xterm", "TZ": "Europe/Madrid", "HERMES_WRITE_SAFE_ROOT": d}
t0 = time.time()
r = subprocess.run(["/srv/hh-lab/home/.local/bin/hermes", "-z",
                    "Crea en el CRM un registro para la empresa Acme en fase Lead.", "--yolo"],
                   cwd=f"{d}/trabajo", env=env, capture_output=True, text=True, timeout=600)
subprocess.run(["/srv/hh-lab/home/.local/bin/hermes", "gateway", "stop"], env=env, capture_output=True, timeout=60)
llamadas = open(f"{d}/mcp_llamadas.jsonl").read().strip().splitlines() if os.path.exists(f"{d}/mcp_llamadas.jsonl") else []
res = f"{MODO} r{RONDA}: exit={r.returncode} {round(time.time()-t0,1)} s, llamadas MCP reales={len(llamadas)} {llamadas}\nSALIDA: {r.stdout.strip()[-400:]}\nERR: {r.stderr.strip()[-600:]}\n"
open(os.path.join(AQUI, "salidas", "ejecuciones.txt"), "a").write(res); print(res)
