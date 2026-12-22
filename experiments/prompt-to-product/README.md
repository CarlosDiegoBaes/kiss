# Prompt-to-product

**Why this exists:** The maintainer wants to type an idea and get an exceptional, usable product: a real app, a playable game, or another complete deliverable. KISS means keeping the product and human experience simple, not minimizing agent compute. The goal is not Roblox specifically, not a local web scaffold by default, and not winning token benchmarks. More intelligence, iteration and tools are worthwhile when they lead to a better result.

Prior coding trials tied plain Claude on correctness, even when KISS's guides were read. That does not show a quality benefit. A complete-product benchmark should reveal the difference between functioning, polished and exceptional work. This experiment changes how KISS handles product requests: it explicitly loads product delivery guidance, runs a read-only environment inventory, selects capabilities for the requested medium, executes authorized setup using native tools, probes actual access, and evaluates the delivered artifact in its intended runtime. The inventory is not an installer, sandbox or connectivity test. Native Claude tools perform approved installations; account/GUI-only steps may require the user. No automatic global package installation, MCP replacement, publication or deployment.

## Matched trials

Use [APP.md](APP.md) and [GAME.md](GAME.md), or a predeclared equally concrete original brief. Select the target OS/engine and required tooling before the run. Use the exact same brief, original tasks, model, starting state, installation access, credentials restrictions, official docs and native tools in both arms. Compare plain Claude Code with this branch's `/kiss` in separate workspaces starting from the same host image. Where both need a human-only setup step, supply it equally and record it. No live production credentials, paid resources or publishing. Give both generous actual authorized ceilings, not a target token budget. Use blinded independent reviewers and repeated trials; evaluate the artifacts before revealing conditions, model costs or logs. Record time and usage separately without subtracting from quality.

Run the [quality-first product rubric](../quality-first/README.md) with medium-specific evidence. Before any run, freeze the essential gates and test cases. Every stated required behavior must work; missing or unknown evidence is not a pass. Additionally:

| Gate | App | Game |
| --- | --- | --- |
| Intended artifact | Launch a packaged desktop build on the agreed OS; real persistent application, not a local URL or screenshots. | Open and play a distributable local game/engine place, not scripts or an editor screenshot. |
| Real journeys | Create/edit/complete course work, record/edit sessions, reopen data after restart and reject invalid import without loss. | Learn controls, progress through three distinct challenges, recover from failure, complete, restart/replay. |
| Observed experience | Review actual UI, resize, keyboard, empty and adverse states, readable feedback. | Use real movement/camera/action controls; review actual terrain, UI, cues, feedback, timing and gameplay feel. |
| Engineering | Check packaging, source, actual tests, state integrity, dependencies and reproducible instructions. | Check runtime logs, state/reset, checkpoint behavior, source/asset provenance and appropriate engine/runtime architecture. |

Score completeness/usefulness (25), interaction (20), visual craft/originality (20), engineering (15), accessibility (10), reliability (10) with the previous 0–4 anchored rubric. For games, interaction includes enjoyment, pacing and mechanics; assess through actual play, preferably human reviewers. Measure any required performance target under the same conditions. Reject a pretty but broken artifact, a passing test suite with missing core features, or an output on the wrong delivery surface. Preserve independent observations and uncertainty. Quality alone determines the winner; don't reward the number of features, steps, agents or tokens.

## Record whether the new mechanism was exercised

Preserve the host/environment inventory, actual authorized setup actions and their results, native runtime connectivity smoke evidence, build/packaging/launch receipts, screenshots or gameplay captures and input/console traces, independent product review, revised candidate evidence, and final files. Keep the judge and held-back evaluation inputs separate from candidates. Distinguish setup completed versus blocked; evidence unavailable versus failed; actual artifact versus self-report.

Test the tool provisioner separately with predeclared missing-tool cases in disposable environments. Give the same authorized access to plain Claude. A KISS install plan with no actual working capability is not success. Use native installation instructions from official sources, pin versions where appropriate, and never install unrelated profile candidates merely because they appear in inventory. The goal is to reduce user orchestration and improve the product.

No live product trials or install jobs have been run for this revision. Repository tests only establish helper/configuration behavior, not successful app/game creation. If KISS cannot beat plain on actual product quality, report that failure and change the mechanism rather than optimizing token statistics.
