# Igual que ejecutar.py pero con un modelo real (claude-sonnet-5-5, cuenta de Claude del laboratorio) y la
# búsqueda de herramientas por defecto. Sirve para ver en qué idioma busca el modelo cuando la petición es en español.
# Después lee de state.db las llamadas a herramientas que hizo el modelo.
# Uso: python3 ejecutar_real.py RONDA [on|nolist]
import json, os, shutil, signal, sqlite3, subprocess, sys, time

def matar_lab():
    """Mata los procesos del laboratorio (gateway y servidores MCP que siguen vivos entre ejecuciones)."""
    for p in os.listdir("/proc"):
        if not p.isdigit() or int(p) == os.getpid():
            continue
        try:
            exe = os.readlink(f"/proc/{p}/exe"); args = open(f"/proc/{p}/cmdline").read().split("\0")
            mcp = "python" in os.path.basename(exe) and len(args) > 1 and args[1].endswith("/servidor_mcp.py")
            if exe.startswith("/srv/hh-lab/") or mcp:
                os.kill(int(p), signal.SIGKILL)
        except Exception:
            pass

AQUI = os.path.dirname(os.path.abspath(__file__))
RONDA = sys.argv[1]
MODO = sys.argv[2] if len(sys.argv) > 2 else "on"  # on = por defecto; nolist = búsqueda sin catálogo (listing: off)
d = f"/srv/hh-lab/casos/busqueda-herramientas/real-{MODO}-r{RONDA}"
shutil.rmtree(d, ignore_errors=True); os.makedirs(d, exist_ok=True)
# Se usa la carpeta de datos principal del laboratorio (donde está la cuenta de Claude) añadiendo el servidor
# MCP a su config.yaml solo durante la ejecución; al terminar se restaura la copia.
CFG = "/srv/hh-lab/home/.hermes/config.yaml"; COPIA = "/srv/hh-lab/casos/busqueda-herramientas/config.antes.yaml"  # fuera de la carpeta de datos: Hermes borra config.yaml.* de su carpeta
shutil.copy(CFG, COPIA); matar_lab(); time.sleep(1)
open(CFG, "a").write(f"mcp_servers:\n  orgsim:\n    command: /usr/bin/python3\n    args: [\"{AQUI}/servidor_mcp.py\"]\n"
                     f"    env:\n      MCP_LOG: {d}/mcp_llamadas.jsonl\n" +
                     ("tools:\n  tool_search:\n    enabled: \"on\"\n    listing: \"off\"\n" if MODO == "nolist" else ""))
t0 = time.time()
try:
    r = subprocess.run(["/srv/hh-lab/hermes-limpio", "-z", "Crea en el CRM un registro para la empresa Acme en fase Lead.",
                        "--yolo", "--provider", "anthropic", "-m", "claude-sonnet-5-5",
                        "--usage-file", f"{AQUI}/salidas/real-{MODO}-r{RONDA}.uso.json"],
                       cwd=d, capture_output=True, text=True, timeout=900)
finally:
    matar_lab(); shutil.copy(COPIA, CFG); os.remove(COPIA)
inicio = t0
llamadas = []
db = sqlite3.connect("/srv/hh-lab/home/.hermes/state.db")
cols = [c[1] for c in db.execute("pragma table_info(messages)")]
for row in db.execute("select * from messages where timestamp >= ? order by rowid", (inicio,)):
    m = dict(zip(cols, row))
    if m.get("tool_calls"):
        for tc in json.loads(m["tool_calls"]):
            f = tc.get("function", tc); llamadas.append({"herramienta": f.get("name"), "argumentos": f.get("arguments")})
mcp = open(f"{d}/mcp_llamadas.jsonl").read().strip().splitlines() if os.path.exists(f"{d}/mcp_llamadas.jsonl") else []
res = {"modo": MODO, "ronda": RONDA, "exit": r.returncode, "segundos": round(time.time() - t0, 1), "llamadas_del_modelo": llamadas,
       "llamadas_mcp_reales": mcp, "respuesta": r.stdout.strip()[-600:], "error": r.stderr.strip()[-400:]}
open(os.path.join(AQUI, "salidas", "real.jsonl"), "a").write(json.dumps(res, ensure_ascii=False) + "\n")
print(json.dumps(res, ensure_ascii=False, indent=1))
