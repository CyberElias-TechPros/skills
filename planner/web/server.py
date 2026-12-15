"""Serve the planner UI and its API from one process.

The browser never re-implements the engine: it posts an idea and answers, and the Python planner
answers with the plan. One source of truth, and the tests that cover the engine cover the UI's data.
"""
from __future__ import annotations

import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from planner.engine import Planner
from planner.render import render, summary

HERE = os.path.dirname(os.path.abspath(__file__))
MAX_BODY = 32 * 1024
CONTENT_TYPES = {".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8",
                 ".css": "text/css; charset=utf-8", ".svg": "image/svg+xml"}


def _plan_payload(idea: str, answers: dict) -> dict:
    planner = Planner()
    plan = planner.plan(idea, answers)
    return {"plan": plan, "markdown": render(plan, planner.areas), "summary": summary(plan),
            "questions": planner.questions, "areas": planner.areas}


class Handler(BaseHTTPRequestHandler):
    server_version = "app-planner/0.1"

    def log_message(self, fmt: str, *args) -> None:  # keep the console usable
        print(f"{self.address_string()} {fmt % args}")

    def _send(self, status: int, body: bytes, content_type: str) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def _json(self, status: int, payload: dict) -> None:
        self._send(status, json.dumps(payload, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8")

    def do_GET(self) -> None:  # noqa: N802 - http.server naming
        path = self.path.split("?", 1)[0]
        if path == "/api/questions":
            return self._json(200, {"questions": Planner().questions})
        if path in ("/", "/index.html"):
            return self._file("index.html")
        if path in ("/app.js", "/styles.css", "/favicon.svg"):
            return self._file(path.lstrip("/"))
        self._json(404, {"error": f"no route {path}"})

    def do_HEAD(self) -> None:  # noqa: N802
        self.do_GET()

    def do_POST(self) -> None:  # noqa: N802
        length = int(self.headers.get("Content-Length") or 0)
        if length > MAX_BODY:
            return self._json(413, {"error": "request too large"})
        try:
            payload = json.loads(self.rfile.read(length) or b"{}")
        except json.JSONDecodeError as error:
            return self._json(400, {"error": f"invalid JSON: {error}"})
        if self.path.split("?", 1)[0] != "/api/plan":
            return self._json(404, {"error": "no route"})
        idea = str(payload.get("idea", "")).strip()
        answers = payload.get("answers") or {}
        if not isinstance(answers, dict):
            return self._json(400, {"error": "answers must be an object"})
        if len(idea.split()) < 3:
            return self._json(400, {"error": "Describe the app in a sentence: what it does and who for."})
        try:
            return self._json(200, _plan_payload(idea, {str(k): str(v) for k, v in answers.items()}))
        except ValueError as error:
            return self._json(400, {"error": str(error)})

    def _file(self, name: str) -> None:
        path = os.path.join(HERE, name)
        if not os.path.isfile(path):
            return self._json(404, {"error": "not found"})
        with open(path, "rb") as handle:
            body = handle.read()
        self._send(200, body, CONTENT_TYPES.get(os.path.splitext(name)[1], "application/octet-stream"))


def serve(port: int = 8090, host: str = "0.0.0.0") -> None:  # noqa: S104 - the preview proxy needs it
    httpd = ThreadingHTTPServer((host, port), Handler)
    print(f"planner UI on http://{host}:{port}")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        httpd.shutdown()


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Serve the app planner UI")
    parser.add_argument("--port", type=int, default=int(os.environ.get("PORT", 8090)))
    parser.add_argument("--host", default="0.0.0.0")
    args = parser.parse_args()
    serve(args.port, args.host)
