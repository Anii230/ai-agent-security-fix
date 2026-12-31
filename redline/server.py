"""The Redline web server. Standard library only, nothing to install.

Run it from the repository folder:  .venv/bin/python -m redline
Then open http://127.0.0.1:8000 in your browser.
"""

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from .scenarios import list_scenarios, run_scenario

PAGE = Path(__file__).with_name("page.html")
HOST, PORT = "127.0.0.1", 8000  # only this computer can open it


class Handler(BaseHTTPRequestHandler):
    def _send(self, status, body, kind):
        data = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", f"{kind}; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        url = urlparse(self.path)
        if url.path == "/":
            self._send(200, PAGE.read_text(encoding="utf-8"), "text/html")
        elif url.path == "/api/scenarios":
            self._send(200, json.dumps(list_scenarios()), "application/json")
        elif url.path == "/api/run":
            query = parse_qs(url.query)
            scenario_id = query.get("id", [""])[0]
            if scenario_id not in {s["id"] for s in list_scenarios()}:
                self._send(404, json.dumps({"error": "no such scenario"}), "application/json")
                return
            says_yes = query.get("manager", ["no"])[0] == "yes"
            self._send(200, json.dumps(run_scenario(scenario_id, says_yes)), "application/json")
        else:
            self._send(404, "Not found", "text/plain")

    def log_message(self, format, *args):
        pass  # keep the terminal quiet


def main():
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    print(f"Redline is running. Open http://{HOST}:{PORT} in your browser. Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")


if __name__ == "__main__":
    main()
