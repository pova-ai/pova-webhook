"""Pova webhook server — receives WhatsApp messages from Meta.

Deployment-ready: reads PORT from the environment (Render sets it) and
binds 0.0.0.0 so the host router can reach it. Defaults to port 8000 and
works unchanged on a Mac for local testing.

Run locally: python3 webhook.py
Meta verification: Meta calls GET /webhook with hub.mode, hub.verify_token
and hub.challenge. The server checks the token and returns the challenge.
Incoming messages arrive as POST /webhook JSON. For now the server
prints them. Connecting the Pova modules comes next.
"""

import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

VERIFY_TOKEN = "pova-webhook-verify"
PORT = int(os.environ.get("PORT", 8000))


class WebhookHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        query = parse_qs(urlparse(self.path).query)
        mode = query.get("hub.mode", [""])[0]
        token = query.get("hub.verify_token", [""])[0]
        challenge = query.get("hub.challenge", [""])[0]
        if mode == "subscribe" and token == VERIFY_TOKEN:
            self.send_response(200)
            self.send_header("Content-Type", "text/plain")
            self.end_headers()
            self.wfile.write(challenge.encode())
            print("Webhook verified by Meta.")
        else:
            self.send_response(403)
            self.end_headers()
            self.wfile.write(b"Forbidden")

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length)
        try:
            data = json.loads(body)
        except json.JSONDecodeError:
            data = body.decode(errors="replace")
        print("--- Incoming webhook ---")
        if isinstance(data, dict):
            print(json.dumps(data, indent=2))
        else:
            print(data)
        print("------------------------")
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.end_headers()
        self.wfile.write(b"OK")

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    server = HTTPServer(("0.0.0.0", PORT), WebhookHandler)
    print("Pova webhook listening on http://0.0.0.0:%d/webhook" % PORT)
    print("Verify token:", VERIFY_TOKEN)
    server.serve_forever()
