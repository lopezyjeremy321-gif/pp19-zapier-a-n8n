"""Servicio simulado del laboratorio: hace de HubSpot, Sheets, Slack, Gmail, Twilio, Drive, cola de aprobación y alertas.
Registra cada llamada. GET /_records devuelve todo; DELETE /_records limpia. Responde 500 si el cuerpo contiene "FAIL"."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

RECORDS = []


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def _send(self, code, obj):
        data = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path.startswith("/_records"):
            return self._send(200, RECORDS)
        return self._send(200, {"ok": True})

    def do_DELETE(self):
        RECORDS.clear()
        return self._send(200, {"cleared": True})

    def do_POST(self):
        length = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(length).decode("utf-8", "replace")
        try:
            body = json.loads(raw) if raw else {}
        except json.JSONDecodeError:
            body = {"raw": raw}
        RECORDS.append({"service": self.path.strip("/"), "body": body})
        if "FAIL" in raw:
            return self._send(500, {"error": "simulated failure"})
        return self._send(200, {"ok": True, "id": len(RECORDS)})


def serve(port=8000):
    ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()


if __name__ == "__main__":
    serve()
