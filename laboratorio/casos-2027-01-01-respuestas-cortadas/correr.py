"""Lanza Hermes con problemas de HumanEval a través de puente.py.
Uso: python3 correr.py MODELO ETIQUETA REPETICIONES N_PROBLEMAS PUERTO"""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
modelo, et, reps, n, puerto = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
P = [json.loads(l) for l in open("problemas.jsonl")][:n]

def uno(a):
    p, r = a
    i = f"{et}-{p['task_id'].split('/')[1]}-{r}"
    q = ("Completa esta función de Python. Responde solo con la función completa (con sus import), "
         "sin explicaciones y sin usar herramientas.\n\n" + p["prompt"])
    s = subprocess.run([os.environ.get("HERMES", "/srv/hh-lab/hermes-limpio"), "chat", "-Q", "--ignore-rules", "-t", "todo",
        "--provider", "custom", "--base-url", f"http://127.0.0.1:{puerto}/{i}/v1", "--api-key", "x",
        "-m", modelo, "--reasoning", "none", "-q", q], capture_output=True, text=True, timeout=400, cwd="/srv/hh-lab/casos")
    return {"id": i, "tarea": p["task_id"], "codigo": s.returncode, "salida": s.stdout, "err": s.stderr[-600:]}

with ThreadPoolExecutor(3) as ex, open(f"hermes-{et}.jsonl", "w") as f:
    for x in ex.map(uno, [(p, r) for p in P for r in range(1, reps + 1)]):
        f.write(json.dumps(x, ensure_ascii=False) + "\n"); f.flush(); print(x["id"], x["codigo"], len(x["salida"]))
