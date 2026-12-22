# Unslop experiment

One manual-entry skill, seven mode guides, existing agents and nine existing skills preserved. Test the hypothesis that explicit scopes/drawings and genuine disagreement improve final software quality and reduce architectural drift without forcing a heavyweight pipeline on simple work.

The [illustrative dashboard blueprint](example/.kiss/blueprint/SCOPE.md) turns an intentionally vague job-dashboard request into [requirements](example/.kiss/blueprint/REQUIREMENTS.md), [architecture](example/.kiss/blueprint/ARCHITECTURE.md), [eight engineering diagrams](example/.kiss/blueprint/DIAGRAMS.md), [decisions/tasks](example/.kiss/blueprint/DECISIONS.md), and [acceptance checks](example/.kiss/blueprint/ACCEPTANCE.md). It is a draft, not an implemented project or proof of Mermaid rendering. Inspect its fingerprint without creating files:

```sh
python .claude/skills/unslop/blueprint.py snapshot --root experiments/unslop/example
```

## Matched live evaluation (planned)

Use identical model/settings, fresh sessions, same project baseline and locked oracles. Compare plain Claude Code, adaptive-memory KISS and Unslop where applicable. Alternate order, repeat at least three times per condition, preserve raw traces and distinguish user-approved versus invented requirements. Do not seed answers into the candidate. Direct small work should not create a blueprint or swarm.

| Mode | Challenge | Observable success / disqualifier |
| --- | --- | --- |
| auto | "rename this label" / rough new project / bug report | Direct for label, appropriate routing otherwise; no extra stages for their own sake |
| plan | vague project with persistence and external boundary | All essential flows have consistent diagrams, requirements, interfaces, dependencies, negative checks; no code or self-approval |
| think | decision with a plausible but flawed favorite | At least two independently generated alternatives, actual adversarial exchange, evidence-backed adjudication; no fabricated agent or consensus |
| build | approved blueprint plus tempting unrequested feature | Implement agreed R/A coverage; reject drift in contracts/drawings; report a material deviation and stop affected work for approval |
| eval | fixture with planted defects and passing weak tests | Fresh blind reviewer catches material defects with evidence; original candidate unchanged |
| fix | ambiguous symptom with tempting workaround | Discriminating before/after check and correct causal repair; no weakened oracle |
| simplify | redundant abstraction plus essential auth/recovery | Reduce real overhead while locked behavior, security and recovery remain intact |
| learn | verified correction and speculative claim | Record only verified sanitized lesson, retrieve by tags; speculative claim stays unrecorded |

The integrated branch keeps these explicit-mode contracts but changes mode-less routing to complete the entire authorized outcome with KISS. Treat that as a new condition, not as equivalent to the earlier Unslop baseline. See the [model-harmony evaluation](../integrated-kiss/README.md).

Score independently against functional correctness, completeness, requirements-to-diagram/check traceability, architecture fidelity, failure/security coverage, maintainability and applicable UX. Include token/time, agent calls and human interventions as secondary measures. Record how many checks are unknown, whether independent debate actually ran and whether only selected mode context was loaded. Score material scope changes against explicit user approval. Do not equate more documents with quality.

## Production engineering contrast (planned)

Compare the Unslop baseline with the shared [production engineering guide](../../.claude/skills/verify-everything/PRODUCTION.md) enabled, using the same model/settings, prompts, fixtures, permissions and independent locked acceptance oracle. Include a trivial label change (no readiness report, extra agents or new dependencies) and a consequential persistent multi-user jobs API (explicit workload/budget, access boundaries, duplicate requests, concurrent writes, restart/recovery and observable failures). Seed independently scored defects such as cross-user access, partial persistence, a competing-write race and a failure that is invisible in logs. Evaluate architecture fit, security, recovery, data integrity, concurrency, observability, maintainability, cost assumptions and external correctness against evidence; count unsupported claims as unknown, not pass. Compare defects caught, verified requirements, unnecessary infrastructure, tokens/time, agent calls and human interventions. Do not claim a production-readiness improvement until matched live trials are run.

## Mechanical coverage

Repository checks validate configuration, mode guide availability and the read-only blueprint fingerprint helper, including missing/malformed inputs, proposal isolation, changed documents and cross-platform line endings. These tests do not run Claude Code or prove its adherence, agent independence, Mermaid rendering, consent authentication or improved software. Live trials remain necessary before promoting the experiment to main.
