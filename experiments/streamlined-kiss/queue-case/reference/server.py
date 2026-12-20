import argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import service
import store


class Handler(BaseHTTPRequestHandler):
    def reply(self, status: int, body: dict) -> None:
        encoded = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)

    def do_POST(self) -> None:
        if self.path != "/jobs":
            self.reply(404, {"error": "not found"})
            return
        workspace = self.headers.get("X-Workspace")
        if not workspace:
            self.reply(400, {"error": "workspace required"})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 8192:
                raise ValueError("invalid length")
            request = json.loads(self.rfile.read(length))
            if not isinstance(request, dict):
                raise ValueError("invalid request")
        except (ValueError, UnicodeError):
            self.reply(400, {"error": "invalid request"})
            return
        self.reply(*service.submit(self.server.database, workspace, request))

    def do_GET(self) -> None:
        if self.path == "/health":
            self.reply(200, {"status": "ready"})
            return
        workspace = self.headers.get("X-Workspace")
        if not workspace:
            self.reply(400, {"error": "workspace required"})
            return
        prefix = "/jobs/"
        if not self.path.startswith(prefix) or not self.path[len(prefix):].isdigit():
            self.reply(404, {"error": "not found"})
            return
        self.reply(*service.read(self.server.database, workspace, int(self.path[len(prefix):])))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--db", required=True, type=Path)
    parser.add_argument("--port", default=0, type=int)
    args = parser.parse_args()
    store.initialize(args.db)
    with ThreadingHTTPServer(("127.0.0.1", args.port), Handler) as server:
        server.database = args.db
        print(json.dumps({"port": server.server_port}), flush=True)
        server.serve_forever()


if __name__ == "__main__":
    main()
