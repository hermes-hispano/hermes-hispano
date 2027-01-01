"""Puente entre Hermes y OpenRouter que provoca un corte real por límite de salida.

La primera petición de cada conversación sale con max_tokens=TOPE; las demás pasan
sin tocar. Guarda lo que Hermes envía y lo que recibe.
Uso: CLAVE=... python3 puente.py PUERTO TOPE REGISTRO.jsonl
URL para Hermes: http://127.0.0.1:PUERTO/<id-de-ejecución>/v1
"""
import json, os, sys, threading, urllib.request, urllib.error
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PUERTO, TOPE, REGISTRO = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
DESTINO = "https://openrouter.ai/api/v1/chat/completions"
# Proveedor fijo por modelo: las dos formas de continuar se comparan en la misma máquina.
PROVEEDORES = {"mistralai/mistral-small-3.2-24b-instruct": "deepinfra/fp8",
               "meta-llama/llama-3.3-70b-instruct": "groq", "qwen/qwen4-35b-a3b": "wafer/fp8"}
candado, vistos = threading.Lock(), set()


class P(BaseHTTPRequestHandler):
    def log_message(self, *a): pass

    def do_GET(self):
        self.send_response(404); self.end_headers()

    def do_POST(self):
        cuerpo = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        ident = self.path.strip("/").split("/")[0]
        if not self.path.endswith("/chat/completions"):
            self.send_response(404); self.end_headers(); return
        with candado:
            primera = ident not in vistos
            vistos.add(ident)
        pedido = cuerpo.get("max_tokens") or cuerpo.get("max_completion_tokens")
        if primera:
            cuerpo.pop("max_completion_tokens", None)
            cuerpo["max_tokens"] = TOPE
        if cuerpo["model"] in PROVEEDORES:
            cuerpo["provider"] = {"order": [PROVEEDORES[cuerpo["model"]]], "allow_fallbacks": False}
        req = urllib.request.Request(DESTINO, json.dumps(cuerpo).encode(), {
            "Authorization": "Bearer " + os.environ["CLAVE"], "Content-Type": "application/json"})
        texto, fin, prov, herr, uso = "", None, None, False, None
        try:
            r = urllib.request.urlopen(req, timeout=180)
            self.send_response(200)
            self.send_header("Content-Type", r.headers.get("Content-Type", "application/json"))
            self.end_headers()
            crudo = b""
            for linea in r:
                self.wfile.write(linea); self.wfile.flush(); crudo += linea
            trozos = ([json.loads(l[6:]) for l in crudo.decode().splitlines()
                       if l.startswith("data: ") and l != "data: [DONE]"]
                      if cuerpo.get("stream") else [json.loads(crudo)])
            for t in trozos:
                prov = t.get("provider") or prov
                uso = t.get("usage") or uso
                for c in t.get("choices", []):
                    d = c.get("delta") or c.get("message") or {}
                    texto += d.get("content") or ""
                    herr = herr or bool(d.get("tool_calls"))
                    fin = c.get("finish_reason") or fin
        except urllib.error.HTTPError as e:
            b = e.read(); fin = f"HTTP {e.code}"; texto = b.decode()[:500]
            self.send_response(e.code); self.end_headers(); self.wfile.write(b)
        with candado, open(REGISTRO, "a") as f:
            f.write(json.dumps({"id": ident, "primera": primera, "max_tokens_hermes": pedido,
                "max_tokens_enviado": cuerpo.get("max_tokens"), "proveedor": prov, "fin": fin,
                "herramienta": herr, "uso": uso, "texto": texto, "peticion": cuerpo}, ensure_ascii=False) + "\n")


ThreadingHTTPServer(("127.0.0.1", PUERTO), P).serve_forever()
