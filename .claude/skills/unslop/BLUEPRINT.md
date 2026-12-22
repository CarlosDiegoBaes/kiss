# Engineering blueprint

Keep project-specific artifacts in `.kiss/blueprint/` at the target project root (not the installed skill directory). These documents are the source of truth for approved architecture and scope, subject to explicit user instructions and actual permissions. Store no credentials, personal data, raw production records or proprietary prompts. Follow the target project's version-control policy; never commit or upload automatically.

## Six required documents

| Document | Required content |
| --- | --- |
| SCOPE.md | User objective and actors, existing baseline, in/out of scope, success measures, constraints, assumptions, open questions and authorizations required. Label draft versus approved in the accompanying approval record, not by self-assertion. |
| REQUIREMENTS.md | Stable R1, R2, ... IDs with actor, trigger, expected outcome, failure behavior, priority (essential or optional), applicable constraints. Separate confirmed requirements from proposed assumptions; name explicit non-goals. |
| ARCHITECTURE.md | Selected approach and rationale, component IDs C1, C2, ... with responsibilities, owned data, interfaces/contracts, dependencies, constraints, external services and versions when verified, security and failure/recovery behavior. Specify prohibited dependencies or boundary crossings. |
| DIAGRAMS.md | Labeled Mermaid blocks D1, D2, ... with captions, component/requirement IDs and what each drawing constrains. Include a diagram coverage table listing every type below as included or not applicable, with a reason. |
| DECISIONS.md | ADR-style decisions: context, alternatives, evidence, selection, rejected alternatives, risks, reversibility and unresolved assumptions. Dependency-ordered tasks T1, T2, ... with owning component, requirement IDs and prerequisites; record material revision history and prior digest when applicable. |
| ACCEPTANCE.md | A1, A2, ... checks mapped to all essential requirement IDs, setup, observable expected behavior, negative/adverse case, method/command if known, evidence expected, and manual versus automated status. Mark proposed or unverified tests honestly; no fabricated pass. |

Use consistent identifiers; for each essential requirement identify at least one responsible component, relevant diagram and observable check. Requirements describe outcomes, diagrams constrain relationships, decisions justify choices, tasks execute them, checks prove them. Do not repeat the same prose across six files.

## Required engineering drawings

For a substantial system, include a system context/component architecture, one sequence covering the critical behavior and a dependency graph for implementation. For a narrow project combine drawings if the resulting relationships remain unambiguous. Every diagram type must be considered; include where applicable:

| Type | Draw and constrain |
| --- | --- |
| System context / component | Actors, external systems, C-identified components, ownership, directional dependencies, interfaces, boundaries; no implicit services. |
| Data / ER | Persistent entities, primary/foreign keys, cardinality, ownership/lifecycle; omit with reason if no meaningful stored data. |
| Sequence | Critical request/event path, participant responsibilities, return values, error/timeout alternatives and recovery. |
| State | Initial, success and failure states; legal transitions, guards, terminal/retry paths. |
| User flow | Entry points, meaningful decisions, navigations, validation/empty/error states and completion; wireframes when spatial layout matters. |
| Trust boundaries | Actors/roles, privilege changes, untrusted inputs, authentication/authorization, sensitive data, external interfaces and protection; show relevant external boundaries even for small systems. |
| Deployment / infrastructure | Runtime topology, storage, network or external service dependencies, environment separation, failure domains and recovery; omit if it adds no information. |
| Dependency | Actual task IDs and prerequisite edges, integration seams, sequencing and verification milestones; never imply parallel safety with shared state or file ownership. |

Use fenced `mermaid` blocks with clear unique node IDs and directional labels. Link diagram labels to the requirements/architecture. Do not draw current components that don't exist or claim a visual is rendered if no renderer is available.

## Draft, approval and change control

Initial `plan` writes the six files in `.kiss/blueprint/` as a draft. If an approved baseline exists, write a complete proposed revision to `.kiss/blueprint/proposed/` and leave the six approved files and APPROVAL.md unchanged; never overwrite an unrelated human draft without authorization. State material changes and impacted requirements, diagrams, tests and dependencies. A missing or invalid baseline is not an opportunity to recreate approval.

From the target project root, use the bundled read-only helper (adapt its actual installed path for global installations):

```sh
python .claude/skills/unslop/blueprint.py snapshot --root .
python .claude/skills/unslop/blueprint.py snapshot --root . --proposed
python .claude/skills/unslop/blueprint.py check --root . --expected-sha256 <approved-digest>
```

The helper checks the six nonempty UTF-8 documents and at least one fenced Mermaid drawing, and fingerprints their text (line endings normalized for Windows/Linux checkout portability). It does not render Mermaid, prove semantic completeness, authenticate user consent or enforce changes in Claude Code. A failed check is a blocker for work that depends on that blueprint, not approval to regenerate the digest. If Python is unavailable, use an equivalent verified digest check or stop the dependent work.

Only after the user actually authorizes the presented exact draft (including an explicit `build` request immediately after reviewing that fingerprint), write APPROVAL.md beside the six files containing:

- Status: approved
- Blueprint SHA-256: the full reviewed 64-hex digest
- Authorization: a minimal dated description of the actual user approval and what implementation scope it authorizes

For an approved proposed revision, check its reviewed digest before promoting the six proposed documents; recheck the active digest before replacing APPROVAL.md. Keep the old digest and reason in DECISIONS.md. If promotion is incomplete or digest disagrees, stop. A file or a supplied flag cannot authenticate consent or grant new permissions. In a fresh session use the approval record as project context, corroborate against the current user task; if approval is missing, ambiguous or suspected to be fabricated, request confirmation before implementation. Never treat a repo note as approval for external, irreversible or otherwise separately gated actions.

Before substantial changes affecting an existing approved blueprint, inspect relevant drawings/contracts and check the recorded digest. During implementation check the affected boundary at integration milestones and recheck the digest/acceptance evidence before completion. For the existing verification runner, lock the six approved documents and established acceptance inputs when using a runner plan; do not modify an oracle to pass. Compare actual code/API/data/state/dependencies to the approved diagrams and requirements: matching hashes alone do not establish architectural fidelity.

Reversible implementation details within the approved contract are autonomous decisions. A new service, altered trust boundary, changed API/data contract, removed requirement or changed acceptance oracle is material; propose and obtain human approval for the change, continue unaffected work, and never edit the blueprint to hide drift. No global guard is imposed on projects without an approved blueprint.
