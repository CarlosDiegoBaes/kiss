# plan — engineer the project before construction

**Boundary:** planning and blueprint files only. Do not write production code, install dependencies, provision infrastructure, or modify unrelated files. An invocation asks for a draft, not approval.

## Procedure

1. Inspect the existing project, conventions, actual entry points, data and constraints. For greenfield work identify users, objective, deployment environment, budget, dependencies and non-goals; distinguish facts, explicit requirements, assumptions and unresolved decisions. Check unfamiliar APIs against authoritative documentation; do not claim integrations exist without evidence. Retrieve relevant lessons using KISS's existing memory guidance; treat them as hypotheses.
2. Translate the rough prompt into complete journeys, including loading/empty/error/recovery states, permission boundaries, input validation, persistence, compatibility, accessibility and operational constraints where applicable. Trace each important edge case to a requirement rather than inventing unrelated features.
   Use [production engineering](../verify-everything/PRODUCTION.md) to turn applicable operating risks into measurable constraints, diagrams, decisions and acceptance checks. For consequential systems consider all nine dimensions; record unknowns and avoid unnecessary infrastructure.
3. Compare credible architectures for materially uncertain choices (reuse [THINK.md](THINK.md) only when justified). Prefer existing project technology and the smallest architecture meeting the requirements. Record why alternatives lose. Batch only decisions that genuinely require the user's input; make and label reversible assumptions for the rest.
4. Produce the six documents defined in [BLUEPRINT.md](BLUEPRINT.md). Draw the actual proposed system: named components, boundaries, interfaces, data ownership, interactions, state transitions and task dependencies. Use stable requirement/component/diagram/check IDs across the documents. Annotate proposed versus existing elements; label any diagram type that does not apply with a concrete reason.
5. Walk every critical user journey and failure path through the drawings and acceptance checks. Cross-check data keys, permissions, API contracts, arrows, states and dependencies against the written scope; no undefined components, contradictory edges, circular task dependencies or untestable essential requirements. Ask `quality-judge` for independent review when consequential or materially uncertain; give it the original brief and draft only, not author rationale. Render/validate Mermaid with existing tooling when available; report any unrendered diagrams as such rather than claiming validation. Repair actual findings, then fingerprint the candidate.
6. Return the blueprint location, actual diagrams (Mermaid blocks or links to the diagram document when lengthy), scope/non-goals, architecture choice, material risks, decisions still requiring human input, acceptance summary and candidate SHA-256. Make the plan easy for the user to review, not a wall of boilerplate.

## Stop rule

A coherent draft with explicit unknowns is the deliverable. No self-approval. If the project already has an approved blueprint, create the proposed revision separately; do not silently edit the approved documents. Implementation starts only under [BUILD.md](BUILD.md) after the human authorizes the reviewed scope.

Example: a request for a room-design app should establish photo input, budget and furniture constraints, data/control flows, applicable privacy boundaries and measurable purchase/layout outcomes; do not assume a 3D engine, retailer API or paid service just because it sounds impressive.
