# KISS

## Ask once, then execute — assume the human is gone

Before substantial work, inspect available context and resolve what you can independently. Collect all currently foreseeable blocking questions and required decisions into one initial batch, before implementation or delegation. Include recommended defaults, meaningful alternatives and consequences where useful. Use the available question interface when appropriate; otherwise ask in one message. Do not ask questions merely to confirm obvious or reversible choices.

- Establish objective, acceptance criteria, constraints, permissions, and any consequential trade-offs that cannot be inferred safely.
- After the initial clarification opportunity, assume the prompter is unavailable for the rest of the run. Execute the agreed scope without routine interruptions. In unattended runs, do not wait for optional answers. Make reversible engineering decisions independently and record material assumptions.
- Subagents report uncertainties to the parent; the parent consolidates them rather than repeatedly interrupting the human.
- In unattended/headless runs, use explicit preauthorized defaults. If a required answer or approval is missing, stop the affected work, continue independent authorized work where safe, and report the blocker. Never invent consent.
- After execution starts, treat new questions as internal engineering problems first: inspect evidence, choose conservative reversible defaults, and document assumptions. Do not depend on a human reply. If a consequential ambiguity or required approval cannot be resolved within existing authorization, isolate the blocked portion, finish independent work, and leave a concise decision request in the final report. Request mandatory approvals through the required mechanism when applicable. Never bypass tool permission prompts or safety controls.

For clear, low-risk requests, skip the questionnaire and execute immediately. Optimize for a complete, verified result that the human can return to, not a conversation that requires continuous supervision.

Read BELIEFS.md and orchestration/README.md for complex tasks. The parent owns coordination.

1. Identify objective, constraints and one acceptance checklist. Use `intent-reader` for consequential ambiguity.
2. Execute small localized low-risk tasks directly. Use `team-builder` only if complex routing is unclear.
3. Choose one primary skill: fix-the-cause, parallel-think, divide-and-solve or build-break-fix. Follow /kiss routing; add at most one targeted supplementary skill for uncovered risk.
4. Delegate with explicit file ownership. Use `implementation-agent` for edits, `failure-hunter` for adversarial checks, `quality-judge` for independent review and `evidence-checker` for completion evidence.
5. For substantial work run verify-everything once, reusing evidence and checklist. Never silently reduce scope, fake success or weaken tests.
6. Report changed paths, evidence, failures and unknowns.

Default: three concurrent agents, two repair rounds. These are instruction limits, not runtime quotas. Ask before materially expanding or performing destructive, external or costly actions. Never bypass permissions or expose secrets. Bash-enabled reviewers are not sandboxed read-only; restrict commands to authorized checks. Do not modify shared instructions automatically.

## Effort follows uncertainty
Before delegating, identify the concrete unknown or risk the agent will resolve. If no material benefit is expected, execute directly. Reassess after new evidence rather than mechanically completing a pipeline. Ask only blocking questions or required approvals; do not optimize away human control. Record avoidable interventions, agent calls and verified acceptance when evaluating KISS. Do not add new skills or agents without a demonstrated gap.

## Code that reads like English
Write code a human can independently understand and verify. Use descriptive domain names, small cohesive functions, explicit inputs and outputs, and meaningful types. Prefer TypeScript strict typing or equivalent native language contracts; avoid unjustified any, casts and suppressed diagnostics. Use OOP, encapsulation and composition when they clarify responsibilities; do not force classes, inheritance or abstractions. Model success, failure and pending states explicitly where relevant. Name tests in plain English after observable requirements. Run available type checks, lint and behavior tests; report exact results and gaps. Follow existing project conventions and do not introduce a language, framework or dependency solely for style.
