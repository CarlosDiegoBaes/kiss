# evaluations

Compare baseline Claude Code with KISS on identical tasks, model, tools and starting state. Record acceptance criteria, test outcomes, defects, elapsed time, token usage where available, agent count and human interventions. Repeat trials and retain failures. Do not claim improvement until measured.

Initial cases: small bug fix (avoid swarm overhead), ambiguous feature (intent), independent modules (parallel work), security regression (independent review), and failed agent (recovery).

## Consolidation evaluation

Static checks: verify active skill and agent counts, explicit agent references, tool allowlists, and absence of retired skill references. Runtime cases: simple edit (no swarm), risky feature (one checklist and one completion gate), blind review (author rationale withheld), parallel work (disjoint paths), and failed test (no false completion). Record actual transcripts and results; see the [Flask blind-review pilot](../experiments/blind-review-flask/README.md) for the first reported comparison and its limitations.
