"""¿Qué hace cada proveedor de OpenRouter cuando el último mensaje es del asistente?
Uso: CLAVE=... python3 abierto.py > abierto.jsonl"""
import json, os, urllib.request, urllib.error
MODELOS = ["mistralai/mistral-small-3.2-24b-instruct", "meta-llama/llama-3.3-70b-instruct", "qwen/qwen4-35b-a3b"]
BORRADOR = "```python\ndef cuenta_atras(n):\n    lista = []\n    while n >= 0:\n        lista.append(n)\n        n -="
BANDERAS = {"continue_final_message": True, "add_generation_prompt": False}

def pide(cuerpo):
    r = urllib.request.Request("https://openrouter.ai/api/v1/chat/completions", json.dumps(cuerpo).encode(),
        {"Authorization": "Bearer " + os.environ["CLAVE"], "Content-Type": "application/json"})
    try:
        d = json.load(urllib.request.urlopen(r, timeout=60))
        return {"fin": d["choices"][0]["finish_reason"], "texto": d["choices"][0]["message"].get("content")}
    except urllib.error.HTTPError as e:
        return {"fin": f"HTTP {e.code}", "texto": e.read().decode()[:400]}
    except Exception as e:
        return {"fin": "error", "texto": str(e)}

for m in MODELOS:
    e = json.load(urllib.request.urlopen(f"https://openrouter.ai/api/v1/models/{m}/endpoints"))["data"]["endpoints"]
    for t in [x["tag"] for x in e if "/flex" not in x["tag"] and "/priority" not in x["tag"]][:8]:
        for b in (False, True):
            c = {"model": m, "max_tokens": 80, "temperature": 0, "provider": {"order": [t], "allow_fallbacks": False},
                 "messages": [{"role": "user", "content": "Escribe en Python una función cuenta_atras(n) que devuelva una lista de n a 0. Solo código."},
                              {"role": "assistant", "content": BORRADOR}]}
            if "qwen" in m: c["reasoning"] = {"enabled": False}
            if b: c.update(BANDERAS)
            r = pide(c)
            if "ZDR" in (r["texto"] or ""): break  # excluido por los ajustes de privacidad de nuestra cuenta
            r["sigue"] = (r["texto"] or "").lstrip().startswith("1")
            print(json.dumps({"modelo": m, "proveedor": t, "banderas": b, **r}, ensure_ascii=False), flush=True)
