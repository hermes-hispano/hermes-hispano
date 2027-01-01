"""Con los mismos borradores cortados que recibió Hermes, pide la continuación en el turno abierto
y, aparte, la respuesta sin corte como referencia.
Uso: CLAVE=... python3 continuar.py peticiones.jsonl continuaciones.jsonl"""
import json, os, sys, time, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor

def pide(c):
    c = {k: v for k, v in c.items() if k not in ("stream", "stream_options")} | {"max_tokens": 8192}
    for n in range(5):
        try:
            d = json.load(urllib.request.urlopen(urllib.request.Request(
                "https://openrouter.ai/api/v1/chat/completions", json.dumps(c).encode(),
                {"Authorization": "Bearer " + os.environ["CLAVE"], "Content-Type": "application/json"}), timeout=180))
            return {"fin": d["choices"][0]["finish_reason"], "texto": d["choices"][0]["message"].get("content") or "", "uso": d.get("usage")}
        except urllib.error.HTTPError as e:
            r = {"fin": f"HTTP {e.code}", "texto": e.read().decode()[:400]}
            time.sleep(8 * (n + 1))
    return r

def uno(d):
    p, out = d["peticion"], {"id": d["id"], "borrador": d["texto"]}
    out["sin_corte"] = pide(p)
    if "qwen" not in p["model"] and d["fin"] == "length":
        out["abierto"] = pide(p | {"messages": p["messages"] + [{"role": "assistant", "content": d["texto"]}]})
    return out

filas = [d for d in map(json.loads, open(sys.argv[1])) if d["primera"]]
with ThreadPoolExecutor(3) as ex, open(sys.argv[2], "w") as f:
    for x in ex.map(uno, filas): f.write(json.dumps(x, ensure_ascii=False) + "\n")
