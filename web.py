"""Local web page for the assistant. Run: python web.py, then open http://127.0.0.1:8000"""
import json
from datetime import date
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from assistant import answer
from guide import GUIDE, TITLES

PAGE = Path(__file__).with_name("web") / "index.html"


class Handler(BaseHTTPRequestHandler):
    def send(self, code, body, kind="application/json"):
        self.send_response(code)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/":
            self.send(200, PAGE.read_bytes(), "text/html; charset=utf-8")
        elif self.path == "/api/guide":
            self.send(200, json.dumps([{"n": n, "title": TITLES[n], "text": GUIDE[n]} for n in GUIDE]).encode())
        else:
            self.send(404, b'{"error": "not found"}')

    def do_POST(self):
        if self.path != "/api/ask":
            return self.send(404, b'{"error": "not found"}')
        try:
            size = int(self.headers.get("Content-Length", 0))
            if not 0 < size <= 10_000:
                raise ValueError("bad size")
            body = json.loads(self.rfile.read(size))
            question = str(body.get("question", ""))[:500]
            today = date.fromisoformat(body["today"]) if body.get("today") else None
        except (ValueError, TypeError, AttributeError):
            return self.send(400, b'{"error": "bad request"}')
        self.send(200, json.dumps(answer(question, today)).encode())


if __name__ == "__main__":
    print("Course assistant on http://127.0.0.1:8000  (Ctrl+C to stop)")
    ThreadingHTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
