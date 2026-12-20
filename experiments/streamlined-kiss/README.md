# Streamlined KISS

Simple work should stay simple. Deep work should earn the extra time and tokens.

The [live trials](RESULTS.md) show no correctness advantage on the small jobs API. They do show that explicit blind review delegates more reliably. The optional task gate went unused and was removed in the previous revision.

## Cut before adding

Keep nine workflows: kiss, blind-review, fix-the-cause, verify-everything, test-the-test, inspect-the-product, parallel-think, reduce-complexity and learn-from-failure. These cover routing, independent review, debugging, executable proof, test quality, product behavior, uncertain design, simplification and prevention.

| Removed from the active experiment | Why |
| --- | --- |
| audit-decisions, simulate-before-build | Parallel-think and the acceptance contract already cover alternatives and risk. |
| build-break-fix, trace-the-impact | Fix-the-cause and verify-everything cover repair and consumer checks. |
| enforce-the-lesson, measure-before-claiming | Learn-from-failure and the evaluation protocol cover evidence and prevention. |
| divide-and-solve | The delegation contract already covers ownership and integration. |
| build-the-tool, create-skill | Ordinary implementation tasks, not mandatory workflows. |
| find-missing-expertise, recruit-specialist, improve-team | Meta-workflows without demonstrated value in these trials. |

Remove the three agents dedicated to skill creation, team selection and system improvement. Other agents remain available for specific difficult work. The previous set is preserved at [e49d1ae](https://github.com/CarlosDiegoBaes/kiss/commit/e49d1ae2b530523dfb019dcfae46475c646d684b). The cuts are a hypothesis about usefulness, not evidence that the removed skills never help.

## Next test

The [jobs fixture](queue-case/README.md) now includes its API contract without changing the six behavioral checks. Prefer the [real project comparison](bidoof/README.md) to another tiny fixture trial.

Compare plain Claude Code and the lean revision on identical tasks, model, settings, permissions and starting files. Alternate three fresh runs per condition. Keep raw traces, command and token receipts, failure and intervention records and actual wall times including timeouts. Hide the condition before grading; keep evaluator checks and results outside the candidate environment.

Keep changes that improve verified outcomes. Compare cost only among equally correct runs. No performance claim follows from a passing configuration check or an unadjusted comparison with confounding timeouts.
