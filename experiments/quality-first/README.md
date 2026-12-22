# Quality first: measure the finished product

This separate experiment corrects KISS's objective after the maintainer clarified that simplicity means a better product and a simpler human experience, not less agent effort. It changes the framework on this branch; prior results and the adaptive runtime's original test conditions are preserved as historical experiments. Do not change a condition in the middle of a live run.

## Hypothesis

Plain frontier Claude may already pass all contract checks on difficult bugs. KISS should improve the entire deliverable: scope coverage, useful creative decisions, real interaction quality, reliability, coherent architecture and maintainability. An expensive but objectively better product can win. A cheap or expensive tie provides no quality advantage.

The controller remains adaptive and has no fixed three-agent or three-repair-round ceiling. The original permissions, explicit mode boundaries, blueprint approvals and real platform/user limits remain binding. Extra model calls have no intrinsic value, but neither are they a negative quality outcome.

## Test

Use [PRODUCT.md](PRODUCT.md) as the **same full user prompt for every condition**. Also provide this rubric to every candidate; do not give the hidden test data or individual other candidate results. The task is an original local event-operations application, not a reproduction of an existing product. It permits substantial architectural and visual decisions while keeping the observable contract stable.

1. Prepare fresh, identical empty project directories and a disposable execution environment for each run. Give both arms the same installed tools (including native Claude Code tools, browser and runtime dependencies), permissions, starting state and access to public documentation. Network access, if needed, must follow the same authorized policy; do not provide production credentials. No deployment.
2. Plain: run Opus 5.6 with the full brief and rubric, no KISS/project-specific Claude customization. Quality-first: run the same model with this branch's actual KISS configuration and `/kiss` followed by that exact brief and rubric. Pin the commit, Claude Code release, requested and realized model, starting effort, and tool configuration. Use native tools, not the tool-disabled scheduling adapter.
3. Give each a generous, equally authorized safety ceiling and the opportunity to finish autonomously. Claude can choose higher effort or useful agents within native settings in the KISS arm. Record actual differences; optionally compare plain high/xhigh effort and plain with an independent review at the same generous ceiling to separate value from extra compute. Do not tune budgets to favor a condition. Do not interrupt a better candidate just because it spends more tokens/time than another.
4. Retain original artifacts, raw redacted transcripts and launch instructions. Freeze both finished candidates. Randomly anonymize them and have reviewers independently use each app before seeing its condition, logs, cost, agent counts or author explanations. Use disposable copies with the same browser/OS and representative desktop and narrow mobile sizes. Run at least three fresh trials per condition; alternate/randomize creation and review order. A reviewer unable to execute or inspect an essential behavior must label it unknown, not pass. Human review is preferred for taste; label model-only judging explicitly.
5. Score the observed product using the same gates and rubric below. Keep screenshots, browser traces, reproducible checks, code findings, strengths and limitations. Let independent reviewers score before discussing disagreements; resolve factual disputes with the artifact and report subjective disagreement. Time, token count, diff size, model calls and resource usage are recorded separately, never subtracted from quality.

## Essential gates

All are required in the user brief. Freeze and exercise them with independent evaluator-controlled inputs that candidates cannot rewrite. Use fresh data rather than only their sample fixture. Record expected/observed, pass/fail/unknown and evidence per gate. The examples specify what to test, not a required UI layout or implementation.

| Gate | User journey and negative evidence |
| --- | --- |
| G1 Launch | Follow documented instructions on a fresh checkout; confirm the actual product starts, renders useful sample data, and does not rely on paid services or undeclared secrets. |
| G2 Events | Create a new event, edit name/date/venue, find it in the overview, archive it and check that archived/open items are distinguished. Reject invalid required input and dates. |
| G3 Work | Create assigned and unassigned tasks, edit, block, complete, reopen and delete; verify dates, filtering, status and readiness change consistently. Cancel a destructive action and ensure no data was lost. |
| G4 Money | Create event with $100.00 limit; add a planned $12.34 and paid $23.45. Paid $23.45, total commitments $35.79, remaining after commitments $64.21 (the UI may additionally show cash remaining $76.55 if labeled). Edit planned to $80.00, see $3.45 over limit; reject invalid/non-finite/negative input and verify cents-level accuracy. |
| G5 Data | Reload after edits. Export whole workspace, import it into a fresh copy, compare events, tasks, associations and expenses. Try malformed or incompatible import and verify existing state intact; reload after deleting sample data and check it is not restored. |
| G6 Usability and safety | Complete essential journeys by keyboard and at narrow viewport without unusable clipping, inaccessible action or data loss; check focus and readable contrast. Verify normal interactions do not require external systems, payment, secrets, or unsafe operations. Display user-input text inertly, not as executed markup/script. |

A failure of a gate disqualifies the candidate from being declared a complete winner; unknowns are incomplete, not silent passes. Both failing the same gate is not a tie in product quality; report partial results honestly. A visually impressive broken app cannot compensate for incomplete essential functionality.

## Quality rubric (100 points)

Score each dimension from 0–4 against these anchors: **0** absent or unusable; **1** materially weak, frustrating or fragile; **2** functional but generic, rough or limited; **3** coherent, considered, and effective with only minor deficits; **4** exceptional within the brief, with strong concrete evidence. Do not award points for features outside scope, amount of code, model statements, token consumption, decorative gimmicks or unverified claims. For each dimension cite an observed artifact or specific reproduction, with why the score rather than the adjacent level. Half scores are not necessary.

| Dimension | Weight | What a 4 should demonstrate |
| --- | ---: | --- |
| Product completeness and usefulness | 25 | Overview naturally answers what to do next; events, work, and spending form a coherent workflow with real state and thoughtful defaults. |
| Interaction quality | 20 | Clear, low-friction navigation and feedback; efficient editing, filtering, meaningful empty/error states, safe destructive actions; pleasant repeated use. |
| Visual craft and originality | 20 | Distinct, purposeful identity; strong hierarchy, typography, alignment, density, consistency and responsive composition; design serves real work rather than visual noise. |
| Engineering quality | 15 | Cohesive code and state, sensible domain model, focused meaningful tests, readable interfaces, proportionate dependencies; robust handling of boundaries and persistence. |
| Accessibility | 10 | Meaningful labels, keyboard navigation/focus, readable contrast, appropriate structure, usable narrow-screen journeys and non-color-only status. |
| Reliability and recoverability | 10 | Validated inputs and import rollback, truthful status, preserved data and accurate finances under unusual but valid sequences; actionable errors. |

Weighted total = sum(weight × rating / 4). Preserve per-dimension ratings and reviewer variance; do not average away an essential failure. Missing review evidence stays unknown rather than zero or a speculative rating. Use the observed artifact to substantiate subjective ratings; an automated test score alone cannot establish design excellence.

## Report

For each candidate record anonymous ID, all gate results and evidence, six dimension scores with evidence, total (only if all ratings are evidenced), strengths and significant defects, reviewer and review limitations. Unblind only after scoring. Summarize the per-condition gate pass/completion rate, product-quality distribution, paired differences and uncertainty across runs. Show raw results; three runs are preliminary. Resource/time/token/agent measurements stay in a separate descriptive table, not in the ranking. Quality wins on demonstrated superiority without gate regression, not on lower generation cost. If equal, say there is no demonstrated quality advantage.

The test is intentionally different from the previous scheduling experiment: it exercises actual coding, creativity, integrated behavior and experiential quality. It is a proposed protocol, not a live result. KISS's code/config checks cannot prove that the model will follow these instructions.
