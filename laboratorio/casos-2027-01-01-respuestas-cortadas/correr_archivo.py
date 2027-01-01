"""Los mismos problemas y el mismo corte, pero pidiendo el código en un archivo (write_file).
Uso: python3 correr_archivo.py MODELO ETIQUETA PUERTO"""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
modelo, et, puerto = sys.argv[1:4]
P = [json.loads(l) for l in open("problemas.jsonl")]

def uno(a):
    p, r = a
    i = f"{et}-{p['task_id'].split('/')[1]}-{r}"
    d = f"/srv/hh-lab/casos/corte/{i}"; os.makedirs(d, exist_ok=True)
    q = (f"Completa esta función de Python y guarda la función completa (con sus import) en {d}/solucion.py "
         "con una sola llamada a write_file. No la escribas en la respuesta: contesta solo «hecho».\n\n" + p["prompt"])
    s = subprocess.run(["/srv/hh-lab/hermes-limpio", "chat", "-Q", "--ignore-rules", "-t", "file",
        "--provider", "custom", "--base-url", f"http://127.0.0.1:{puerto}/{i}/v1", "--api-key", "x",
        "-m", modelo, "--reasoning", "none", "-q", q], capture_output=True, text=True, timeout=400, cwd=d)
    f = d + "/solucion.py"
    return {"id": i, "codigo": s.returncode, "salida": s.stdout[-1500:], "archivo": open(f).read() if os.path.exists(f) else None}

with ThreadPoolExecutor(3) as ex, open(f"archivo-{et}.jsonl", "w") as f:
    for x in ex.map(uno, [(p, r) for p in P for r in (1, 2)]): f.write(json.dumps(x, ensure_ascii=False) + "\n")
