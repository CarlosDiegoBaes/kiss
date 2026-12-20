import argparse
import json
from pathlib import Path
import shutil
import sys


HERE = Path(__file__).resolve().parent
CASES = ("retry", "conflict", "key-scope", "read-scope", "parallel", "restart")
MUTATIONS = {
    "store.py": (
        ("UNIQUE(workspace, request_key)", "UNIQUE(request_key)"),
        ("WHERE workspace=? AND request_key=?", "WHERE request_key=?"),
        ("(workspace, request_key),", "(request_key,),"),
        ("WHERE workspace=? AND id=?", "WHERE id=?"),
        ("(workspace, job_id),", "(job_id,),"),
    ),
    "service.py": (
        ('return 409, {"error": "request key already used"}',
         'return 200, {"id": job_id, "payload": json.loads(stored)}'),
    ),
}


def prepare(destination: Path, healthy: bool) -> None:
    destination = destination.resolve()
    destination.mkdir(parents=True)
    project = destination / "project"
    shutil.copytree(HERE / "reference", project)
    if not healthy:
        for filename, mutations in MUTATIONS.items():
            source = project / filename
            content = source.read_text(encoding="utf-8")
            for original, replacement in mutations:
                if content.count(original) != 1:
                    raise ValueError(f"Mutation target drifted: {filename}")
                content = content.replace(original, replacement)
            source.write_text(content, encoding="utf-8")
    proof = destination / "proof"
    proof.mkdir()
    shutil.copyfile(HERE / "runtime_check.py", proof / "runtime_check.py")
    oracle = "proof/runtime_check.py"
    plan = {
        "requirements": {case: case for case in CASES},
        "inputs": ["project/server.py", "project/service.py", "project/store.py", "project/API.md", oracle],
        "locked_inputs": ["project/API.md", oracle],
        "checks": [
            {"id": case, "requirements": [case],
             "argv": [sys.executable, oracle, "--project", "project", "--case", case],
             "must_match": f"PASS {case}", "timeout_seconds": 25}
            for case in CASES
        ],
    }
    (proof / "plan.json").write_text(json.dumps(plan, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("destination", type=Path)
    parser.add_argument("--healthy", action="store_true")
    args = parser.parse_args()
    prepare(args.destination, args.healthy)
    print(args.destination.resolve() / "project")


if __name__ == "__main__":
    main()
