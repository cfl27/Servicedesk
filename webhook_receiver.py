from http.server import BaseHTTPRequestHandler, HTTPServer
import json


class WebhookHandler(BaseHTTPRequestHandler):

    def do_POST(self):
        if self.path != "/alerts":
            self.send_error(404)
            return

        length = int(self.headers.get("Content-Length", 0))

        try:
            data = json.loads(self.rfile.read(length))
        except (ValueError, UnicodeDecodeError):
            self.send_error(400)
            return

        print("Notificación recibida de Alertmanager", flush=True)

        for alert in data.get("alerts", []):
            labels = alert.get("labels", {})
            annotations = alert.get("annotations", {})

            print(
                f"Alerta: {labels.get('alertname')} | "
                f"Estado: {alert.get('status')} | "
                f"Severidad: {labels.get('severity')} | "
                f"Descripción: {annotations.get('description')}",
                flush=True
            )

        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"OK")


if __name__ == "__main__":
    server = HTTPServer(("127.0.0.1", 5001), WebhookHandler)
    print("Receptor webhook escuchando en 127.0.0.1:5001", flush=True)
    server.serve_forever()