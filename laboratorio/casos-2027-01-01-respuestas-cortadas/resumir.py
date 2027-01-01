import json, collections
R = [json.loads(l) for l in open("resultados.jsonl")]
for e in ("mistral", "llama", "qwen", ""):
    c = [r for r in R if r["id"].startswith(e) and r["cortada"]]
    print(e or "total", "cortadas", len(c), {k: f"{sum(r[k] for r in c if k in r)}/{sum(k in r for r in c)}"
        for k in ("hermes_1.1.2", "union_literal", "abierto", "sin_corte", "salto_insertado", "reproduce_1.1.2")})
