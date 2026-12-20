from pathlib import Path
import json
import store


def submit(path: Path, workspace: str, request: dict) -> tuple[int, dict]:
    key = request.get("key")
    payload = request.get("payload")
    if not isinstance(key, str) or not key or not isinstance(payload, dict):
        return 400, {"error": "invalid request"}
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    job_id, stored, created = store.submit(path, workspace, key, encoded)
    if stored != encoded:
        return 409, {"error": "request key already used"}
    return (201 if created else 200), {"id": job_id, "payload": json.loads(stored)}


def read(path: Path, workspace: str, job_id: int) -> tuple[int, dict]:
    row = store.read(path, workspace, job_id)
    if row is None:
        return 404, {"error": "job not found"}
    return 200, {"id": row[0], "payload": json.loads(row[1])}
