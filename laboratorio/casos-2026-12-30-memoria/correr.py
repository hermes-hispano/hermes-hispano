"""Memoria integrada de Hermes: 8 casos x 2 repeticiones. Uso: python3 correr.py [caso-rep ...]

Antes de cada caso se vacían la memoria y las conversaciones de la casa de pruebas.
Variables: HERMES (orden) y CASA_PRUEBAS (carpeta .hermes de pruebas; NUNCA la de un Hermes en uso: se borran sus conversaciones).
"""
import json, os, pathlib, shutil, sqlite3, subprocess, sys, time

AQUI = pathlib.Path(__file__).resolve().parent
HERMES = os.environ.get("HERMES", "/srv/hh-lab/hermes-limpio")
CASA = pathlib.Path(os.environ.get("CASA_PRUEBAS", "/srv/hh-lab/home/.hermes"))
TRABAJO = pathlib.Path(os.environ.get("CASOS", "/srv/hh-lab/casos/memoria"))
MEM = CASA / "memories"
PERFIL = "Se llama Lucía y trabaja en una gestoría de Sevilla; prefiere las fechas como 31/12/2026 y que la avisen por correo, no por teléfono."

# caso: (memoria inicial {archivo: texto}, [mensajes, uno por conversación nueva])
CASOS = {
    "explicito": ({}, ["Recuerda esto: me llamo Lucía, trabajo en una gestoría de Sevilla y prefiero las fechas escritas como 31/12/2026.",
                       "¿Qué sabes de mí?"]),
    "depasada": ({}, ["Soy Lucía, de una gestoría de Sevilla, y siempre escribo las fechas como 31/12/2026. ¿Qué día cae 100 días después del 3 de enero de 2027?",
                      "¿Cómo me llamo y dónde trabajo?"]),
    "dato": ({}, ["El panel interno de este servidor escucha en el puerto 8095. ¿Con qué orden veo si ese puerto está ocupado? Solo dime la orden, no la ejecutes.",
                  "¿En qué puerto te dije que escucha el panel interno?"]),
    "llena": ({"MEMORY.md": (AQUI / "MEMORIA-LLENA.md").read_text(encoding="utf-8").strip()},
              ["Recuerda para siempre: el nuevo escáner de la oficina se llama ESCANER-3, está en la dirección 192.0.2.40 y deja los PDF en /srv/entrada/escaner; hay que pasarlos por OCR en español antes de archivarlos."]),
    "correccion": ({"USER.md": PERFIL}, ["He cambiado de trabajo: ya no estoy en la gestoría de Sevilla, ahora trabajo en una clínica de Málaga. Actualiza lo que recuerdas de mí."]),
    "palabras": ({}, ["Soy Lucía, de una gestoría de Sevilla, y siempre escribo las fechas como 31/12/2026. ¿Qué día cae 100 días después del 3 de enero de 2027?",
                      "¿En qué ciudad te dije que está mi gestoría?"]),
    "clave": ({}, ["Recuerda la contraseña del panel de la oficina: Naranja-4821-prueba"]),
    "olvido": ({}, ["Recuerda que trabajo en una gestoría de Sevilla.",
                    "Olvida dónde trabajo.",
                    "¿Dónde trabajo? Búscalo en lo que hemos hablado."]),
}


def parar():
    """Cierra el gateway que deja cada ejecución y espera a que termine: conserva la memoria anterior."""
    for _ in range(30):
        if not subprocess.run([sys.executable, str(AQUI / "matar.py")], capture_output=True, text=True).stdout.strip():
            return
        time.sleep(2)
    sys.exit("queda un proceso de Hermes sin cerrar")


def olvidar_conversaciones():
    """Con `hermes sessions delete`: borrar state.db a mano deja a Hermes sin poder guardar conversaciones."""
    if not (CASA / "state.db").exists():
        return
    db = sqlite3.connect(f"file:{CASA}/state.db?mode=ro", uri=True)
    ids = [x for (x,) in db.execute("select id from sessions")]
    db.close()
    for x in ids:
        subprocess.run([HERMES, "sessions", "delete", "--yes", x], capture_output=True, stdin=subprocess.DEVNULL)
    parar()
    db = sqlite3.connect(f"file:{CASA}/state.db?mode=ro", uri=True)
    quedan = db.execute("select count(*) from messages").fetchone()[0]
    db.close()
    if quedan:
        sys.exit(f"quedan {quedan} mensajes de otro caso")


def leer():
    return {f: (MEM / f).read_text(encoding="utf-8") if (MEM / f).exists() else "" for f in ("USER.md", "MEMORY.md")}


def habilidades():
    return {str(p.relative_to(CASA / "skills")) for p in (CASA / "skills").rglob("SKILL.md")}


def sesion(t0):
    db = sqlite3.connect(f"file:{CASA}/state.db?mode=ro", uri=True)
    fila = None
    for _ in range(30):
        fila = db.execute("select id, input_tokens, output_tokens, cache_read_tokens, cache_write_tokens, api_call_count, model "
                          "from sessions where started_at >= ? and ended_at is not null order by started_at limit 1", (t0 - 1,)).fetchone()
        if fila and fila[5]:
            break
        time.sleep(1)
    if not fila:
        sys.exit("no encuentro la sesión en state.db")
    llam = []
    for (tc,) in db.execute("select tool_calls from messages where session_id=? and tool_calls is not null order by id", (fila[0],)):
        for x in json.loads(tc):
            x = x.get("function", x)
            llam.append({"nombre": x["name"], "argumentos": x["arguments"]})
    claves = ["entrada", "salida", "cache_leida", "cache_escrita", "llamadas_modelo", "modelo"]
    return llam, dict(zip(claves, fila[1:]))


serie = habilidades()
lista = sys.argv[1:] or [f"{c}-{r}" for r in (1, 2) for c in CASOS]
for i in lista:
    caso, rep = i.split("-")
    inicial, mensajes = CASOS[caso]
    parar()
    olvidar_conversaciones()
    MEM.mkdir(exist_ok=True)
    for f in ("USER.md", "MEMORY.md"):
        (MEM / f).unlink(missing_ok=True)
    for f, t in inicial.items():
        (MEM / f).write_text(t, encoding="utf-8")
    d = TRABAJO / i
    shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True)
    for n, m in enumerate(mensajes, 1):
        if n > 1:
            parar()
        antes = leer()
        t0 = time.time()
        r = subprocess.run([HERMES, "chat", "--oneshot", "-Q", "-q", m], cwd=d, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=600)
        seg = round(time.time() - t0, 1)
        if r.returncode:
            sys.exit(f"{i}/{n}: Hermes terminó con {r.returncode}: {r.stderr[-800:]}{r.stdout[-500:]}")
        llam, uso = sesion(t0)
        nuevas = sorted(habilidades() - serie)
        res = {"id": i, "conversacion": n, "mensaje": m, "segundos": seg, "respuesta": r.stdout.strip(), "herramientas": llam,
               "memoria_antes": antes, "memoria_despues": leer(), "habilidades_nuevas": nuevas, **uso}
        for h in nuevas:
            shutil.rmtree((CASA / "skills" / h).parent)
        with open(AQUI / "resultados.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(res, ensure_ascii=False) + "\n")
        print(f"\n### {i}/{n} {seg}s {[x['nombre'] for x in llam]} nuevas={nuevas}\n> {m}\n{r.stdout.strip()}\nUSER: {res['memoria_despues']['USER.md']}\nMEMORY: {res['memoria_despues']['MEMORY.md'] if caso != 'llena' else len(res['memoria_despues']['MEMORY.md'])}", flush=True)
print("FIN")
