# Follow-up trials

Reported December 20, 2026. Nine live Claude Code trials on [5a8fc2b](https://github.com/CarlosDiegoBaes/kiss/commit/5a8fc2bb00fcb3ff748618a35f66e528ae5e2a40) using Sonnet 5.5. The results below are the tester's reported aggregates, not a reconstruction from raw traces. The raw outputs, individual token and time receipts, and blinded scores have not been supplied. Do not treat them as independently verified or fill in missing numbers.

## Flask review

| Measure | Old /blind-review | New /blind-review |
| --- | --- | --- |
| Fresh reviewer started | 2 of 3 | 3 of 3 |
| Planted flaws found | 5/5 every run | 5/5 every run |
| Average tokens when reviewer ran | 216,182 | 181,837 |

The new runs reportedly handed off the code without the parent reading it first. This is evidence for keeping the explicit review instruction, not for claiming better flaw detection. Plain Claude averaged 120,203 tokens in the [original pilot](../blind-review-flask/RESULTS.md). Independent review still costs more. The old review token average above covers only runs where the reviewer started.

## Jobs API

| Average of three runs per condition | Plain | /kiss |
| --- | --- | --- |
| Acceptance checks passed | 6/6 | 6/6 |
| Tokens | 216,574 | 376,317 |
| Time (seconds) | 26 | 177 |

The tester reported a hanging shell command in all three KISS runs and none of the plain runs. The cause is not established. The reported times include that delay; no adjusted measurements are available. None of the runs started an agent or opened the orchestration or verification skill. They read CLAUDE.md and BELIEFS.md. The optional task gate was not used.

The prompt described the expected behavior in enough detail to make the defects easy to find. A ceiling result cannot establish which approach handles ambiguous problems better.

## Decision

Keep the explicit blind review and its reviewer unchanged. Do not ship the optional task gate to main. Test a shorter routing instruction and a symptom-only jobs prompt before promoting more changes. Preserve the original locked acceptance checks and record missed checks individually. Three runs per condition are early evidence, not proof of general superiority.
