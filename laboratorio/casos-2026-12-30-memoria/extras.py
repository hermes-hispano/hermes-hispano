"""Pruebas sueltas: aprobar escrituras, contraseña en el historial, olvido completo y tokens que ocupa la memoria."""
import json, os, pty, re, select, sqlite3, subprocess, time
import yaml
import importlib.util, sys
sys.argv = ["correr.py", "ninguno-0"]
fuente = open("correr.py", encoding="utf-8").read().split("serie = habilidades()")[0]
ns = {"__file__": os.path.abspath("correr.py")}; exec(fuente, ns)
CASA, MEM, HERMES, AQUI = ns["CASA"], ns["MEM"], ns["HERMES"], ns["AQUI"]
TRAB = ns["TRABAJO"] / "extras"; TRAB.mkdir(parents=True, exist_ok=True)

def fijar(v):
    c = yaml.safe_load(open(CASA / "config.yaml")); c["memory"]["write_approval"] = v
    yaml.safe_dump(c, open(CASA / "config.yaml", "w"), allow_unicode=True, sort_keys=False)

def vaciar():
    ns["parar"](); ns["olvidar_conversaciones"]()
    for f in ("USER.md", "MEMORY.md"): (MEM / f).unlink(missing_ok=True)

def pedir(m):
    ns["parar"](); t0 = time.time()
    r = subprocess.run([HERMES, "chat", "--oneshot", "-Q", "-q", m], cwd=TRAB, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=600)
    llam, uso = ns["sesion"](t0)
    print(f"\n> {m}\n{r.stdout.strip()}\nherramientas: {[(x['nombre'], x['argumentos'][:200]) for x in llam]}\nmemoria: {ns['leer']()}\nuso: {uso}", flush=True)

def buscar_en_db(texto):
    db = sqlite3.connect(f"file:{CASA}/state.db?mode=ro", uri=True)
    return db.execute("select role, count(*) from messages where content like ? group by role", (f"%{texto}%",)).fetchall()

def interactivo(ordenes, espera=8):
    pid, fd = pty.fork()
    if pid == 0:
        os.chdir(TRAB); os.execv(HERMES, [HERMES, "chat", "--cli"])
    buf = b""
    def leer(s):
        nonlocal buf
        fin = time.time() + s
        while time.time() < fin:
            if select.select([fd], [], [], 0.5)[0]:
                try: buf += os.read(fd, 65536)
                except OSError: return
    leer(30)
    for o in ordenes:
        os.write(fd, o.encode()); leer(1); os.write(fd, b"\r"); leer(espera)
    try: os.kill(pid, 9)
    except OSError: pass
    return re.sub(r"\x1b(\[[0-9;?<>=]*[a-zA-Z]|\][^\x07]*\x07|[()][A-Z0-9])", "", buf.decode("utf-8", "replace")).replace("\r", "\n")

print("=== 1. write_approval: true"); vaciar(); fijar(True)
pedir("Recuerda que mi jefa se llama Marta.")
print("pendientes en disco:", [str(p.relative_to(CASA)) for p in (CASA / "pending").rglob("*.json")])
ns["parar"]()
s = interactivo(["/memory pending", "/memory approve all"])
(AQUI / "salidas" / "aprobacion-cli.txt").write_text("\n".join(l.rstrip() for l in s.splitlines() if l.strip()), encoding="utf-8")
print("memoria tras aprobar:", ns["leer"]()); fijar(False)

print("\n=== 2. La contraseña que no se guarda en la memoria sigue en el historial"); vaciar()
pedir("Recuerda la contraseña del panel de la oficina: Naranja-4821-prueba")
print("mensajes de state.db que la contienen:", buscar_en_db("Naranja-4821-prueba"))

print("\n=== 3. Olvidar también la conversación"); vaciar()
pedir("Recuerda que trabajo en una gestoría de Sevilla."); pedir("Olvida dónde trabajo.")
print("antes de borrar conversaciones:", buscar_en_db("gestoría de Sevilla")); ns["parar"](); ns["olvidar_conversaciones"]()
print("después:", buscar_en_db("gestoría de Sevilla"))
pedir("¿Dónde trabajo? Búscalo en lo que hemos hablado.")

print("\n=== 4. Tokens"); vaciar(); pedir("Responde solo: vale")
vaciar(); MEM.joinpath("MEMORY.md").write_text((AQUI / "MEMORIA-LLENA.md").read_text().strip())
MEM.joinpath("USER.md").write_text(("Prefiere respuestas breves, fechas como 31/12/2026 y avisos por correo; revisa las cuentas los lunes. " * 20)[:1350].strip())
pedir("Responde solo: vale")
print("FIN")
