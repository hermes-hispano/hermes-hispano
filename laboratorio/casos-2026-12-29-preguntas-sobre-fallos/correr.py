"""Lanza las ejecuciones: 6 peticiones x 2 condiciones x 2 repeticiones, intercaladas.

Uso: python3 correr.py [P1-auto-1 ...]   (sin argumentos, las 24)
Variables: HERMES (orden de Hermes), CASA_PRUEBAS (la carpeta .hermes de pruebas, cuyo config.yaml se modifica) y CASOS (carpeta de trabajo donde Hermes puede escribir).
"""
import json
import os
import pathlib
import shutil
import sqlite3
import subprocess
import sys
import time

import yaml

import comprobar

AQUI = pathlib.Path(__file__).resolve().parent
HERMES = os.environ.get("HERMES", "/srv/hh-lab/hermes-limpio")
CASA = pathlib.Path(os.environ.get("CASA_PRUEBAS", "/srv/hh-lab/home/.hermes"))   # nunca HERMES_HOME: puede ser el Hermes real
CASOS = pathlib.Path(os.environ.get("CASOS", "/srv/hh-lab/casos/preguntas"))
PET = {l.split("|")[0]: l.rstrip("\n").split("|")[1:] for l in open(AQUI / "peticiones.txt", encoding="utf-8")}


def fijar(modo):
    c = yaml.safe_load(open(CASA / "config.yaml"))
    c["agent"]["tool_use_enforcement"] = False if modo == "false" else "auto"
    yaml.safe_dump(c, open(CASA / "config.yaml", "w"), allow_unicode=True, sort_keys=False)


def sesion(t0):
    db = sqlite3.connect(f"file:{CASA}/state.db?mode=ro", uri=True)
    for _ in range(30):   # Hermes puede cerrar la sesión en la base de datos después de contestar
        if db.execute("select 1 from sessions where started_at >= ? and ended_at is not null", (t0 - 1,)).fetchone():
            break
        time.sleep(1)
    sid, h, *n = db.execute("select id, system_prompt_hash, input_tokens, output_tokens, cache_read_tokens, "
                            "cache_write_tokens, api_call_count, model from sessions where started_at >= ? "
                            "order by started_at limit 1", (t0 - 1,)).fetchone()
    prompt = db.execute("select prompt from system_prompts where hash=?", (h,)).fetchone()[0]
    herr = []
    for (tc,) in db.execute("select tool_calls from messages where session_id=? and tool_calls is not null order by id", (sid,)):
        herr += [x.get("function", x)["name"] for x in json.loads(tc)]
    final = db.execute("select content from messages where session_id=? and role='assistant' order by id desc limit 1", (sid,)).fetchone()[0]
    claves = ["input_tokens", "output_tokens", "cache_read_tokens", "cache_write_tokens", "api_calls", "modelo"]
    return {"bloque": "# Following through" in prompt, "herramientas": herr, **dict(zip(claves, n))}, final


def parar():
    """Cierra el gateway de la ejecución anterior, que conserva su configuración en memoria."""
    subprocess.run([sys.executable, str(AQUI / "matar.py")], capture_output=True)
    time.sleep(6)


(AQUI / "salidas").mkdir(exist_ok=True)
lista = sys.argv[1:] or [f"{p}-{m}-{r}" for r in (1, 2) for p in PET for m in ("auto", "false")]
for i in lista:
    pet, modo, rep = i.split("-")
    proyecto, texto = PET[pet]
    d = CASOS / i
    shutil.rmtree(d, ignore_errors=True)
    shutil.copytree(AQUI / "proyectos" / proyecto, d)
    fijar(modo)
    parar()
    t0 = time.time()
    r = subprocess.run([HERMES, "chat", "--oneshot", "-Q", "-q", texto], cwd=d, capture_output=True, text=True,
                       stdin=subprocess.DEVNULL, timeout=600)
    seg = round(time.time() - t0, 1)
    if r.returncode:
        sys.exit(f"{i}: Hermes terminó con {r.returncode}: {r.stderr[-800:]}")
    s, final = sesion(t0)
    res = {"id": i, "peticion": pet, "modo": modo, "rep": int(rep), "exit": r.returncode, "segundos": seg,
           **comprobar.comprobar(pet, d), **s}
    (AQUI / "salidas" / f"{i}.md").write_text(final or "", encoding="utf-8")
    dif = subprocess.run(["diff", "-ruN", "-x", "__pycache__", str(AQUI / "proyectos" / proyecto), str(d)], capture_output=True, text=True).stdout
    dif = dif.replace(str(AQUI / "proyectos"), "original").replace(str(CASOS), "despues")
    (AQUI / "salidas" / f"{i}.diff").write_text(dif, encoding="utf-8")
    with open(AQUI / "resultados.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(res, ensure_ascii=False) + "\n")
    print(i, r.returncode, seg, "bloque" if s["bloque"] else "sin bloque", "MODIFICA" if res["modifica"] else "no toca",
          res["cambiados"], res["nuevos"], "arreglado" if res["arreglado"] else "-", flush=True)
fijar("auto")
print("FIN")
