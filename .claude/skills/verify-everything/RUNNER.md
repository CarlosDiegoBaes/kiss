# optional command evidence runner

The standard-library Python 3.11+ runner is a lightweight helper for the parent agent, not a new execution framework or a mandatory pipeline. It runs explicitly authorized commands in order and returns a JSON receipt. No dependencies to install.

Create a local, reviewed acceptance plan before implementation. Include the relevant source, tests and configuration files in `inputs` (relative paths to files under the project root). Each check maps to one or more acceptance IDs. For example, adapt this to a repository that actually has these files and scripts:

```json
{
  "requirements": {
    "R1": "Reject invalid user input",
    "R2": "Compile with strict types"
  },
  "inputs": ["src/validation.ts", "tests/validation.test.ts", "package.json", "tsconfig.json"],
  "checks": [
    {"id": "validation", "requirements": ["R1"], "argv": ["npm", "test"]},
    {"id": "types", "requirements": ["R2"], "argv": ["npm", "run", "typecheck"], "timeout_seconds": 60}
  ]
}
```

From the project root:

```sh
python3 .claude/skills/verify-everything/verify.py --root . --plan /path/to/reviewed-plan.json
```

- Exit 0: all declared requirements have linked, passing commands and declared inputs remained unchanged between checks.
- Exit 1: at least one linked command returned nonzero.
- Exit 2: invalid plan, missing command, timeout, changed/unreadable declared input, or a requirement with no conclusive command evidence.
- Each command is an argument array (no implicit shell); default timeout is 120 seconds. Checks run sequentially, avoiding accidental parallel writes. No stdin is supplied. Use only commands you are authorized to execute, in a suitable workspace. The runner is not a sandbox and cannot guarantee cleanup of spawned descendants.
- Freeze the initial receipt's `plan_sha256`. On repair, rerun with `--expect-plan-sha256 <original digest>` to reject changed acceptance commands before executing anything. This does not freeze actual test contents; independently check test changes against the original requirements. Only replace an incorrect oracle with a documented, demonstrably stronger or corrected one.
- The receipt has a canonical plan hash, declared input hashes, per-command exit codes, timing, output hashes and byte counts. Add `--include-output` for local diagnostic tails (up to 4,000 bytes per stream). Inspect receipt and commands for secrets/private material before sharing; do not commit private plans or receipts.
- Input fingerprints detect changes to **declared** files between checks, not undeclared files, transient changes, dependency/environment drift or external systems. Select meaningful source, test, configuration and dependency-lock inputs; rerun after any material change.
- A successful exit does not prove that assertions are meaningful, tests actually ran, requirements are complete, evidence is independent, or deployment succeeded. Inspect the program and output, challenge critical tests, and add observed manual/integration evidence where needed. Never put `true` or an unconditional success script in place of a real check. An unlinked criterion remains unknown in the receipt even if separately verified by a human; report that evidence separately.

Do not run plans copied from untrusted repositories or treat them as consent to deploy, access external systems, spend money or execute destructive commands.
