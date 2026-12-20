# Follow-up trials

December 20, 2026 (Pacific). The tester supplied 15 live Claude Code trials using Sonnet 5.5: nine on [5a8fc2b](https://github.com/CarlosDiegoBaes/kiss/commit/5a8fc2bb00fcb3ff748618a35f66e528ae5e2a40) and six with the symptom-only prompt on [e49d1ae](https://github.com/CarlosDiegoBaes/kiss/commit/e49d1ae2b530523dfb019dcfae46475c646d684b) or plain Claude. See the [per-run measurements](trials/measurements.csv), [tester report](trials/RESULTS.md), and supplied traces in [round 2](trials/round-2-detailed-prompt/) and [round 3](trials/round-3-symptom-prompt/).

All 15 token totals match the final usage receipts (input, cached input, cache creation and output). The traces omit session setup and internal reasoning, and paths were shortened by the tester. Five lines in the three round-2 Flask trace files have invalid JSON escapes; the supplied files are preserved unchanged. We did not rerun Claude or independently reproduce the acceptance scores.

## Flask review

| Measure | Old /blind-review | New /blind-review |
| --- | --- | --- |
| Fresh reviewer started | 2 of 3 | 3 of 3 |
| Planted flaws found | 5/5 every run | 5/5 every run |
| Average tokens when reviewer ran | 216,182 | 181,837 |

The new traces show the main session handed off to quality-judge before inspecting app.py. Independent review is reliably requested in this sample, but it found no additional planted flaws. Plain Claude averaged 120,203 tokens in the [original pilot](../blind-review-flask/RESULTS.md). The old review token average covers only the runs where a reviewer started.

## Jobs API

| Measure | Round 2 plain | Round 2 KISS | Round 3 plain | Round 3 KISS |
| --- | ---: | ---: | ---: | ---: |
| Checks passed | 6/6 | 6/6 | 5/6 | 5/6 |
| Mean total tokens | 216,574 | 376,317 | 286,235 | 193,173 |
| Mean wall time (s) | 26.4 | 368.0 | 148.2 | 59.7 |
| Mean active time (s) | 25.9 | 176.8 | 147.8 | 59.1 |
| Runs with 120 s command timeout | 0/3 | 3/3 | 3/3 | 1/3 |

The earlier round-2 comparison mixed active time with wall time. Two KISS trials had to be stopped after completing their work; both measures are reported here. Across both rounds, the timeout appeared in four of six KISS runs and three of six plain runs. There is no basis to attribute it to KISS or claim a speed or token advantage. The prompt and KISS revision also changed between rounds.

All six round-3 runs failed the conflict check: it expected 409 for reuse of an idempotency key with different data. That behavior was not specified in the project or prompt. Five runs noticed it and left it unchanged; one KISS run did not mention it. Retain the original 5/6 scores, but do not treat the ambiguous requirement as an unambiguous missed fix.

Neither jobs round used additional KISS skills, orchestration or agents. The observed trace evidence does not establish an advantage on this small task.

## Decision

Keep the tested blind-review change. Add the missing API contract before the next jobs trial without changing the behavioral oracle. The next useful comparison is on a real project, with a fair acceptance contract, fresh sessions and raw evidence. No general quality, speed or cost improvement has been established.
