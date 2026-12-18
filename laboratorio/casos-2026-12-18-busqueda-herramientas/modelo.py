# Modelo falso compatible con OpenAI y con guion fijo: tiene que crear un registro en el CRM con la
# herramienta MCP crm_create_record. Si la ve en la lista, la llama directamente; si solo ve los puentes
# de la búsqueda de herramientas, primero busca (tool_search) y luego la llama por el puente (tool_call).
# Apunta de cada petición: nº de herramientas, bytes de sus definiciones, bytes totales y mensajes.
# Uso: python3 modelo.py PUERTO REGISTRO.jsonl ["consulta 1|consulta 2"]
import json, re, sys, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
PUERTO, LOG = int(sys.argv[1]), sys.argv[2]
CONSULTAS = sys.argv[3].split("|") if len(sys.argv) > 3 else ["crm create record"]  # consultas que manda a tool_search
OBJ = "crm_create_record"; ARGS = {"fields": {"company": "Acme", "stage": "Lead"}}
class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def _json(self, obj):
        b = json.dumps(obj).encode(); self.send_response(200)
        self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(b)))
        self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        if self.path.rstrip("/").endswith("/models"):
            return self._json({"object": "list", "data": [{"id": m, "object": "model", "owned_by": "lab", "context_length": 131072} for m in ("lab-on", "lab-off", "lab-nolist")]})
        self.send_response(404); self.end_headers()
    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0)); raw = self.rfile.read(n)
        body = json.loads(raw); msgs = body.get("messages", []); tools = body.get("tools") or []
        nombres = [t.get("function", {}).get("name") for t in tools]
        tb = len(json.dumps(tools, ensure_ascii=False).encode())
        resultados = " ".join(str(m.get("content")) for m in msgs if m.get("role") == "tool")
        directa = next((x for x in nombres if x and x.endswith(OBJ)), None)
        if "REGISTRO_CREADO" in resultados:
            accion = ("texto", "Registro creado en el CRM (id 42).")
        elif directa:
            accion = ("herramienta", directa, ARGS)
        elif "tool_call" in nombres and "tool_search" in json.dumps([m for m in msgs if m.get("role") == "assistant"]):
            # el nombre exacto sale del resultado de tool_search
            m = re.search(r"mcp__[A-Za-z0-9_]*?" + OBJ, resultados); nombre = m.group(0) if m else OBJ
            accion = ("herramienta", "tool_call", {"calls": [{"name": nombre, "arguments": ARGS}]})
        elif "tool_search" in nombres:
            accion = ("herramienta", "tool_search", {"queries": CONSULTAS})
        else:
            accion = ("texto", "No veo ninguna herramienta del CRM.")
        reg = {"t": round(time.time(), 3), "modelo": body.get("model"), "n_herramientas": len(tools), "bytes_herramientas": tb,
               "bytes_peticion": n, "mensajes": len(msgs), "accion": accion[1] if accion[0] == "herramienta" else "respuesta final",
               "herramientas_mcp_visibles": sum(1 for x in nombres if x and x.startswith("mcp")), "nombres": nombres}
        if accion[0] == "herramienta": reg["argumentos"] = accion[2]
        tm = [m for m in msgs if m.get("role") == "tool"]
        if tm: reg["ultimo_resultado"] = str(tm[-1].get("content"))[:4000]
        if len(msgs) <= 2: reg["definiciones"] = tools
        with open(LOG, "a") as f: f.write(json.dumps(reg, ensure_ascii=False) + "\n")
        if accion[0] == "texto":
            delta = {"role": "assistant", "content": accion[1]}; fin = "stop"
        else:
            delta = {"role": "assistant", "content": None, "tool_calls": [{"index": 0, "id": f"c{int(time.time()*1000)}", "type": "function",
                     "function": {"name": accion[1], "arguments": json.dumps(accion[2])}}]}; fin = "tool_calls"
        uso = {"prompt_tokens": n // 4, "completion_tokens": 5, "total_tokens": n // 4 + 5}
        if body.get("stream"):
            self.send_response(200); self.send_header("Content-Type", "text/event-stream"); self.end_headers()
            ch = {"id": "x", "object": "chat.completion.chunk", "created": int(time.time()), "model": body.get("model"),
                  "choices": [{"index": 0, "delta": delta, "finish_reason": None}]}
            self.wfile.write(f"data: {json.dumps(ch)}\n\n".encode())
            ch["choices"][0] = {"index": 0, "delta": {}, "finish_reason": fin}; ch["usage"] = uso
            self.wfile.write(f"data: {json.dumps(ch)}\n\ndata: [DONE]\n\n".encode()); return
        msg = dict(delta)
        return self._json({"id": "x", "object": "chat.completion", "created": int(time.time()), "model": body.get("model"),
                           "choices": [{"index": 0, "message": msg, "finish_reason": fin}], "usage": uso})
ThreadingHTTPServer(("127.0.0.1", PUERTO), H).serve_forever()
