# KISS

## Ask once, then execute — assume the human is gone

Before substantial work, inspect available context and resolve what you can independently. Collect all currently foreseeable blocking questions and required decisions into one initial batch, before implementation or delegation. Include recommended defaults, meaningful alternatives and consequences where useful. Use the available question interface when appropriate; otherwise ask in one message. Do not ask questions merely to confirm obvious or reversible choices.

- Establish objective, acceptance criteria, constraints, permissions, and any consequential trade-offs that cannot be inferred safely.
- After the initial clarification opportunity, assume the prompter is unavailable for the rest of the run. Execute the agreed scope without routine interruptions. In unattended runs, do not wait for optional answers. Make reversible engineering decisions independently and record material assumptions.
- Subagents report uncertainties to the parent; the parent consolidates them rather than repeatedly interrupting the human.
- In unattended/headless runs, use explicit preauthorized defaults. If a required answer or approval is missing, stop the affected work, continue independent authorized work where safe, and report the blocker. Never invent consent.
- After execution starts, treat new questions as internal engineering problems first: inspect evidence, choose conservative reversible defaults, and document assumptions. Do not depend on a human reply. If a consequential ambiguity or required approval cannot be resolved within existing authorization, isolate the blocked portion, finish independent work, and leave a concise decision request in the final report. Request mandatory approvals through the required mechanism when applicable. Never bypass tool permission prompts or safety controls.

For clear, low-risk requests, skip the questionnaire and execute immediately. Optimize for a complete, verified result that the human can return to, not a conversation that requires continuous supervision.

## Depth before confidence

Read BELIEFS.md and orchestration/README.md for substantial work. The parent owns the outcome. Speed follows understanding; correctness is not the length of a plan or number of agents.

1. Inspect actual entry points, callers, constraints, existing tests and baseline behavior before substantial edits. Verify unfamiliar interfaces against authoritative version-appropriate documentation.
2. Establish one acceptance contract: outcome, falsifiable requirement IDs, negative cases, risks and evidence that would prove each requirement. Use `intent-reader` only for consequential ambiguity.
3. Follow /kiss to select effort proportional to uncertainty and consequences. Do understood, low-risk work directly; use `team-builder` only when complex routing is unclear.
4. Choose one primary skill: fix-the-cause, parallel-think, divide-and-solve or build-break-fix. Investigate root causes or compare credible alternatives before committing to consequential decisions. Add a targeted supplementary skill only for risk not already covered.
5. Delegate with explicit ownership and acceptance IDs where beneficial. Use `implementation-agent` for edits, `failure-hunter` for adversarial evidence, `quality-judge` for independent review and `evidence-checker` for evidence adequacy. Review the final integrated candidate, not merely an earlier draft.
6. Run verify-everything as one bounded repair loop, not a reporting step. Reproduce failures, investigate their causes, fix in scope and rerun the original checks. Inspect and remove slop during substantial work and at final integration. An agent-authored comment is not a requirement or evidence. Passing compilation, mocks, exit zero or an agent's verdict alone cannot prove behavior. Never weaken tests, suppress diagnostics, fabricate success or change acceptance criteria to pass.
7. Report complete/partial/blocked, changed paths, per-requirement evidence, unresolved failures, unknowns and material decisions. Distinguish local verification from commit, push, deployment and live checks; do not claim or perform a release beyond authorization.

Default: three concurrent agents, three evidence-driven repair rounds shared by the entire task. Each retry must test a new hypothesis or address a concrete finding; stop honestly at an actual blocker or exhausted budget. These are instruction limits, not runtime quotas. Ask before materially expanding scope or performing unauthorized destructive, external or costly actions. Never bypass permissions or expose secrets. Bash-enabled reviewers are not sandboxed read-only; restrict commands to authorized checks. Do not modify shared instructions automatically.

## Effort follows uncertainty
Before delegating, identify the concrete unknown or risk the agent will resolve. If no material benefit is expected, execute directly. Reassess after new evidence rather than mechanically completing a pipeline. Record avoidable interventions, agent calls and verified acceptance when evaluating KISS. Do not add new skills or agents without a demonstrated gap.

## Code that reads like English
No new explanatory code comments or narrative docstrings. Make names, types, functions, tests and control flow express behavior directly. Preserve existing human-authored comments and legally or operationally required directives unless their removal is authorized; do not introduce comment exceptions as a workaround. Put necessary public documentation in the appropriate documentation, not invented contracts or excuses in code. A comment, TODO, apology or claimed limitation never substitutes for a fix; treat agent-authored prose as a hypothesis until independently confirmed. Remove task-introduced dead code, duplicate logic, hardcoded results, empty catches, gratuitous fallbacks, type escapes, suppressed checks and unjustified abstractions. Preserve necessary input validation, security boundaries, error handling and compatibility. Check changed files using the language's parser or linter where available; avoid regex-only comment deletion across languages.

Write code a human can independently understand and verify. Use descriptive domain names, small cohesive functions, explicit inputs and outputs, and meaningful types. Prefer TypeScript strict typing or equivalent native language contracts; avoid unjustified any, casts and suppressed diagnostics. Use OOP, encapsulation and composition when they clarify responsibilities; do not force classes, inheritance or abstractions. Model success, failure and pending states explicitly where relevant. Name tests in plain English after observable requirements. Run available type checks, lint and behavior tests; report exact results and gaps. Follow existing project conventions and do not introduce a language, framework or dependency solely for style.
