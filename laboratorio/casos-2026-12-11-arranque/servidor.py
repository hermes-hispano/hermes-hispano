# Servidor falso compatible con OpenAI que apunta la hora de cada petición y a qué instancia pertenece.
# Cada instancia de Hermes pide un modelo distinto (carril-1, carril-2...), así se sabe quién llama.
# Responde siempre "OK" sin herramientas: mide el arranque de Hermes, no el modelo.
# Uso: python3 servidor.py PUERTO REGISTRO.jsonl
import json, sys, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
PUERTO, LOG = int(sys.argv[1]), sys.argv[2]
class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def _apunta(self, d):
        d.update({"t": round(time.time(), 3)})
        with open(LOG, "a") as f: f.write(json.dumps(d) + "\n")
    def _json(self, obj, code=200):
        b = json.dumps(obj).encode(); self.send_response(code)
        self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(b)))
        self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        self._apunta({"metodo": "GET", "ruta": self.path})
        if self.path.rstrip("/").endswith("/models"):
            return self._json({"object": "list", "data": [{"id": f"carril-{i}", "object": "model", "owned_by": "lab", "context_length": 131072} for i in range(1, 17)]})
        return self._json({"error": "no"}, 404)
    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0)); raw = self.rfile.read(n)
        try: body = json.loads(raw)
        except Exception: body = {}
        modelo = body.get("model") or "?"
        self._apunta({"metodo": "POST", "ruta": self.path, "modelo": modelo, "bytes": n})
        texto = "OK"
        uso = {"prompt_tokens": n // 4, "completion_tokens": 1, "total_tokens": n // 4 + 1}
        if body.get("stream"):
            self.send_response(200); self.send_header("Content-Type", "text/event-stream"); self.end_headers()
            ch = {"id": "x", "object": "chat.completion.chunk", "created": int(time.time()), "model": modelo,
                  "choices": [{"index": 0, "delta": {"role": "assistant", "content": texto}, "finish_reason": None}]}
            self.wfile.write(f"data: {json.dumps(ch)}\n\n".encode())
            ch["choices"][0] = {"index": 0, "delta": {}, "finish_reason": "stop"}; ch["usage"] = uso
            self.wfile.write(f"data: {json.dumps(ch)}\n\ndata: [DONE]\n\n".encode()); return
        return self._json({"id": "x", "object": "chat.completion", "created": int(time.time()), "model": modelo,
                           "choices": [{"index": 0, "message": {"role": "assistant", "content": texto}, "finish_reason": "stop"}],
                           "usage": uso})
ThreadingHTTPServer(("127.0.0.1", PUERTO), H).serve_forever()
