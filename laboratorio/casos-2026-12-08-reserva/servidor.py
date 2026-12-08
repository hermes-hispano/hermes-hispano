# Servidor mínimo compatible con OpenAI para simular un proveedor sano o averiado.
# Uso: python3 servidor.py PUERTO MODO REGISTRO.jsonl
# MODO: ok (responde "RESERVA-OK"), 503, 429, 401, 500
import json, sys, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
PUERTO, MODO, LOG = int(sys.argv[1]), sys.argv[2], sys.argv[3]
class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def _apunta(self, d):
        d.update({"t": round(time.time(), 3), "puerto": PUERTO, "modo": MODO})
        with open(LOG, "a") as f: f.write(json.dumps(d) + "\n")
    def _json(self, obj, code=200):
        b = json.dumps(obj).encode(); self.send_response(code)
        self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(b)))
        if code == 429: self.send_header("Retry-After", "1")
        self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        self._apunta({"metodo": "GET", "ruta": self.path})
        if self.path.rstrip("/").endswith("/models"):
            return self._json({"object": "list", "data": [{"id": "modelo-lab", "object": "model", "owned_by": "lab", "context_length": 131072}]})
        return self._json({"error": "no"}, 404)
    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0)); raw = self.rfile.read(n)
        try: body = json.loads(raw)
        except Exception: body = {}
        self._apunta({"metodo": "POST", "ruta": self.path, "modelo": body.get("model")})
        if MODO != "ok":
            return self._json({"error": {"message": f"simulado {MODO}", "type": "server_error", "code": MODO}}, int(MODO))
        texto = "RESERVA-OK"
        if body.get("stream"):
            self.send_response(200); self.send_header("Content-Type", "text/event-stream"); self.end_headers()
            ch = {"id": "x", "object": "chat.completion.chunk", "created": int(time.time()), "model": "modelo-lab",
                  "choices": [{"index": 0, "delta": {"role": "assistant", "content": texto}, "finish_reason": None}]}
            self.wfile.write(f"data: {json.dumps(ch)}\n\n".encode())
            ch["choices"][0] = {"index": 0, "delta": {}, "finish_reason": "stop"}
            ch["usage"] = {"prompt_tokens": n // 4, "completion_tokens": 2, "total_tokens": n // 4 + 2}
            self.wfile.write(f"data: {json.dumps(ch)}\n\ndata: [DONE]\n\n".encode()); return
        return self._json({"id": "x", "object": "chat.completion", "created": int(time.time()), "model": "modelo-lab",
                           "choices": [{"index": 0, "message": {"role": "assistant", "content": texto}, "finish_reason": "stop"}],
                           "usage": {"prompt_tokens": n // 4, "completion_tokens": 2, "total_tokens": n // 4 + 2}})
ThreadingHTTPServer(("127.0.0.1", PUERTO), H).serve_forever()
