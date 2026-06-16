"""
Kanban Local Server
-------------------
Run this once:  python kanban_server.py
Then open:      http://localhost:8765/kanban.html

The server reads/writes kanban_data.json automatically.
No manual Save clicks needed.
"""

import json
import os
from http.server import HTTPServer, SimpleHTTPRequestHandler

DATA_FILE = "kanban_data.json"
PORT = 8765


class KanbanHandler(SimpleHTTPRequestHandler):

    def do_GET(self):
        # Serve kanban_data.json as API
        if self.path == "/api/load":
            if os.path.exists(DATA_FILE):
                with open(DATA_FILE, "r", encoding="utf-8") as f:
                    content = f.read()
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Access-Control-Allow-Origin", "*")
                self.end_headers()
                self.wfile.write(content.encode("utf-8"))
            else:
                self.send_response(404)
                self.send_header("Access-Control-Allow-Origin", "*")
                self.end_headers()
                self.wfile.write(b'{"error":"No data file found"}')
        else:
            # Serve static files (kanban.html, etc.)
            super().do_GET()

    def do_POST(self):
        if self.path == "/api/save":
            length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(length)
            try:
                # Validate JSON before writing
                parsed = json.loads(body)
                with open(DATA_FILE, "w", encoding="utf-8") as f:
                    json.dump(parsed, f, indent=2, ensure_ascii=False)
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Access-Control-Allow-Origin", "*")
                self.end_headers()
                self.wfile.write(b'{"status":"saved"}')
                print(f"[kanban] Data saved to {DATA_FILE}")
            except Exception as e:
                self.send_response(500)
                self.send_header("Access-Control-Allow-Origin", "*")
                self.end_headers()
                self.wfile.write(json.dumps({"error": str(e)}).encode())
        else:
            self.send_response(404)
            self.end_headers()

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def log_message(self, format, *args):
        # Suppress noisy GET logs, only show saves and errors
        if "/api/save" in args[0] or "Error" in str(args):
            print(f"[kanban] {args[0]}")


if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    print("=" * 50)
    print("  Kanban Local Server")
    print("=" * 50)
    print(f"  Data file : {os.path.abspath(DATA_FILE)}")
    print(f"  Open in Edge: http://localhost:{PORT}/kanban.html")
    print("  Press Ctrl+C to stop")
    print("=" * 50)
    server = HTTPServer(("localhost", PORT), KanbanHandler)
    server.serve_forever()
