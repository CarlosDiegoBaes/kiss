# Verification lessons

## Do not confuse a passing review with an independent review

Evidence: [Flask pilot, December 19, 2026](../experiments/blind-review-flask/RESULTS.md). One of three KISS runs skipped the reviewer despite the explicit skill invocation. Both conditions caught all five planted flaws.

Change: explicit blind review requires a fresh reviewer or an honest report that independence was unavailable. Direct work can still stay direct.

Status: early live evidence. The [reported follow-up](../experiments/streamlined-kiss/RESULTS.md) started a reviewer in all three explicit requests; all five flaws were found. The supplied traces confirm a quality-judge invocation in each new review. This is not evidence of improved defect detection.

## A receipt belongs to the attempt that produced it

Evidence: a passing task receipt survived a subsequent attempt with a missing plan. An old green result is not evidence of a new green run.

Change: invalidate the previous receipt before starting a validated gate invocation. The new attempt must earn a pass.

Status: mechanically verified in 5a8fc2b, but no live trial used the gate. The hook and its tests were removed from the active experimental revision; the original commit preserves them if a demonstrated need returns.

## Test the behavior, not just the code

Evidence: the [jobs API control](../experiments/streamlined-kiss/queue-case/README.md) fails three runtime checks before repair and passes all six after repair under the original locked oracle. An altered oracle is rejected.

Change: for consequential work, exercise the actual interface and relevant failure and recovery paths using existing project tools.

Status: mechanically verified for this fixture. The extra runtime work is justified only where it changes the evidence; whether it improves agent outcomes and cost is still unmeasured.
