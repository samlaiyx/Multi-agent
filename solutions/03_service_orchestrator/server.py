from __future__ import annotations

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
MODULE_DIR = Path(__file__).resolve().parent
for p in [str(ROOT), str(MODULE_DIR)]:
    if p not in sys.path:
        sys.path.insert(0, p)

from service import OrchestratorService

SERVICE = OrchestratorService(Path(__file__).resolve().parent / "runtime")


class Handler(BaseHTTPRequestHandler):
    def _json(self, payload: dict, status: int = 200) -> None:
        body = json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self) -> None:
        if self.path != "/jobs":
            self._json({"error": "not found"}, status=404)
            return
        length = int(self.headers.get("Content-Length", "0"))
        payload = json.loads(self.rfile.read(length).decode("utf-8") or "{}")
        mode = payload.get("mode", "mock")
        job = SERVICE.create_job(title=payload["title"], objective=payload["objective"], mode=mode)
        job = SERVICE.run_job(job["job_id"])
        self._json(job, status=201)

    def do_GET(self) -> None:
        if not self.path.startswith("/jobs/"):
            self._json({"error": "not found"}, status=404)
            return
        job_id = self.path.split("/")[-1]
        try:
            self._json(SERVICE.get_job(job_id))
        except KeyError:
            self._json({"error": "job not found"}, status=404)


def main() -> int:
    server = ThreadingHTTPServer(("127.0.0.1", 8765), Handler)
    print("service listening on http://127.0.0.1:8765")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
