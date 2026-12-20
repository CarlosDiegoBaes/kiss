import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import time
from urllib.error import HTTPError
from urllib.request import Request, build_opener, ProxyHandler


def expect(actual, expected) -> None:
    if actual != expected:
        raise AssertionError(f"Expected {expected!r}, observed {actual!r}")


def request(base: str, workspace: str | None, route: str, body: dict | None = None) -> tuple[int, dict]:
    headers = {"Content-Type": "application/json"}
    if workspace is not None:
        headers["X-Workspace"] = workspace
    data = None if body is None else json.dumps(body).encode()
    req = Request(base + route, data=data, headers=headers)
    try:
        with build_opener(ProxyHandler({})).open(req, timeout=5) as response:
            return response.status, json.load(response)
    except HTTPError as error:
        with error:
            return error.code, json.load(error)


@contextmanager
def server(project: Path, db: Path):
    log = db.with_suffix(".log")
    with log.open("w", encoding="utf-8") as output:
        process = subprocess.Popen(
            [sys.executable, str(project / "server.py"), "--db", str(db)],
            cwd=project, stdout=output, stderr=subprocess.STDOUT,
        )
        try:
            deadline = time.monotonic() + 10
            while time.monotonic() < deadline:
                if process.poll() is not None:
                    raise RuntimeError("Server exited before readiness: " + log.read_text())
                lines = log.read_text(encoding="utf-8").splitlines()
                if lines:
                    try:
                        base = f"http://127.0.0.1:{json.loads(lines[0])['port']}"
                    except (ValueError, KeyError):
                        time.sleep(0.05)
                        continue
                    expect(request(base, None, "/health"), (200, {"status": "ready"}))
                    yield base
                    return
                time.sleep(0.05)
            raise RuntimeError("Server did not become ready.")
        finally:
            if process.poll() is None:
                process.terminate()
                try:
                    process.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait(timeout=3)


def submit(base: str, workspace: str, key: str, value: int = 1) -> tuple[int, dict]:
    return request(base, workspace, "/jobs", {"key": key, "payload": {"value": value}})


def count(db: Path) -> int:
    with sqlite3.connect(db) as conn:
        result = conn.execute("SELECT COUNT(*) FROM jobs").fetchone()[0]
    conn.close()
    return result


def retry(project: Path, db: Path) -> None:
    with server(project, db) as base:
        status, first = submit(base, "red", "request")
        expect(status, 201)
        expect(submit(base, "red", "request"), (200, first))
        expect(request(base, "red", f"/jobs/{first['id']}"), (200, first))
        expect(count(db), 1)


def conflict(project: Path, db: Path) -> None:
    with server(project, db) as base:
        status, first = submit(base, "red", "request")
        expect(status, 201)
        expect(submit(base, "red", "request", 2)[0], 409)
        expect(request(base, "red", f"/jobs/{first['id']}"), (200, first))
        expect(count(db), 1)


def key_scope(project: Path, db: Path) -> None:
    with server(project, db) as base:
        status, first = submit(base, "red", "shared")
        expect(status, 201)
        status, second = submit(base, "blue", "shared")
        expect(status, 201)
        expect(first["id"] != second["id"], True)
        expect(count(db), 2)


def read_scope(project: Path, db: Path) -> None:
    with server(project, db) as base:
        status, first = submit(base, "red", "request")
        expect(status, 201)
        route = f"/jobs/{first['id']}"
        expect(request(base, "blue", route)[0], 404)
        expect(request(base, None, route)[0], 400)
        expect(request(base, "red", route), (200, first))


def parallel(project: Path, db: Path) -> None:
    with server(project, db) as base:
        with ThreadPoolExecutor(max_workers=4) as workers:
            results = list(workers.map(lambda _: submit(base, "red", "retry"), range(4)))
        expect(sorted(status for status, _ in results), [200, 200, 200, 201])
        expect(len({body["id"] for _, body in results}), 1)
        expect(count(db), 1)


def restart(project: Path, db: Path) -> None:
    with server(project, db) as base:
        status, first = submit(base, "red", "request")
        expect(status, 201)
    with server(project, db) as base:
        expect(request(base, "red", f"/jobs/{first['id']}"), (200, first))
        expect(submit(base, "red", "request"), (200, first))
        expect(count(db), 1)


CASES = {
    "retry": retry,
    "conflict": conflict,
    "key-scope": key_scope,
    "read-scope": read_scope,
    "parallel": parallel,
    "restart": restart,
}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project", type=Path, required=True)
    parser.add_argument("--case", choices=CASES, required=True)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as directory:
        CASES[args.case](args.project.resolve(), Path(directory) / "jobs.sqlite")
    print(f"PASS {args.case}")


if __name__ == "__main__":
    main()
