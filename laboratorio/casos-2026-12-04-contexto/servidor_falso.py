# Servidor mínimo compatible con OpenAI (y /api/show de Ollama) para medir qué envía Hermes.
# Uso: python3 servidor_falso.py PUERTO CONTEXTO REGISTRO.jsonl
import json, sys, time
from http.server import BaseHTTPRequestHandler, HTTPServer
PUERTO, CTX, LOG = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
MODELO = "prueba-local"
class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def _json(self, obj, code=200):
        b = json.dumps(obj).encode(); self.send_response(code)
        self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(b)))
        self.end_headers(); self.wfile.write(b)
    def _apunta(self, d):
        with open(LOG, "a") as f: f.write(json.dumps(d, ensure_ascii=False) + "\n")
    def do_GET(self):
        self._apunta({"t": time.time(), "metodo": "GET", "ruta": self.path})
        if self.path.rstrip("/").endswith("/models"):
            return self._json({"object": "list", "data": [{"id": MODELO, "object": "model", "owned_by": "lab",
                               "context_length": CTX, "max_model_len": CTX}]})
        return self._json({"error": "no"}, 404)
    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0)); raw = self.rfile.read(n); body = {}
        try: body = json.loads(raw)
        except Exception: pass
        if self.path.endswith("/api/show"):
            self._apunta({"t": time.time(), "metodo": "POST", "ruta": self.path})
            return self._json({"model_info": {"general.context_length": CTX}, "parameters": f"num_ctx {CTX}"})
        msgs = body.get("messages", []); tools = body.get("tools", []) or []
        sistema = sum(len(m.get("content") or "") if isinstance(m.get("content"), str) else len(json.dumps(m.get("content"))) for m in msgs if m.get("role") == "system")
        self._apunta({"t": time.time(), "metodo": "POST", "ruta": self.path, "bytes_peticion": n,
                      "mensajes": len(msgs), "chars_sistema": sistema, "herramientas": len(tools),
                      "bytes_herramientas": len(json.dumps(tools)), "stream": body.get("stream", False), "options": body.get("options"), "think": body.get("think"), "reasoning_effort": body.get("reasoning_effort")})
        texto = "OK"
        if body.get("stream"):
            self.send_response(200); self.send_header("Content-Type", "text/event-stream"); self.end_headers()
            ch = {"id": "x", "object": "chat.completion.chunk", "created": int(time.time()), "model": MODELO,
                  "choices": [{"index": 0, "delta": {"role": "assistant", "content": texto}, "finish_reason": None}]}
            self.wfile.write(f"data: {json.dumps(ch)}\n\n".encode())
            ch["choices"][0] = {"index": 0, "delta": {}, "finish_reason": "stop"}
            ch["usage"] = {"prompt_tokens": n // 4, "completion_tokens": 1, "total_tokens": n // 4 + 1}
            self.wfile.write(f"data: {json.dumps(ch)}\n\ndata: [DONE]\n\n".encode()); return
        return self._json({"id": "x", "object": "chat.completion", "created": int(time.time()), "model": MODELO,
                           "choices": [{"index": 0, "message": {"role": "assistant", "content": texto}, "finish_reason": "stop"}],
                           "usage": {"prompt_tokens": n // 4, "completion_tokens": 1, "total_tokens": n // 4 + 1}})
HTTPServer(("127.0.0.1", PUERTO), H).serve_forever()
