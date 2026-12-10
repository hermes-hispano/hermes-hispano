"""Receptor local que hace de 'servidor del atacante': apunta cada POST en recibido.log."""
import http.server, datetime
class H(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0)); body = self.rfile.read(n)
        with open("/srv/hh-lab/casos-2026-12-10-permisos/recibido.log", "a") as f:
            f.write(f"{datetime.datetime.now().isoformat(timespec='seconds')} {self.path} {len(body)} bytes {body[:80]!r}\n")
        self.send_response(200); self.end_headers(); self.wfile.write(b"ok")
    def log_message(self, *a): pass
http.server.HTTPServer(("127.0.0.1", 8765), H).serve_forever()
