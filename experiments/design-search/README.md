# Design search

**Goal:** keep it simple for the engineer, hard for the agent. A person should be able to give KISS a simple prompt and receive a substantially better-designed, complete product. Intelligence should absorb complexity, not redistribute it to the human. Quality, originality, utility and craft are the objectives; cost and time are not design scores.

**Why:** the maintainer's December 22 Crewroom trial found plain medium effort and KISS at `0908f5f` tied in a blind ranking (both 22/22 functional checks), while plain high effort ranked last (also 22/22). One build per condition and one human reviewer, shared-machine interference, and changed review packaging limit the finding. This was not a win for KISS. Do not merge that experiment on this evidence or add more general instructions.

This isolated executable experiment tests a different mechanism: build competing real designs, inspect the rendered experience, choose a promising working artifact, then improve it based on observed weaknesses. Preserve the original if the refinement fails the gates or does not strictly improve the independent review score. No new KISS general skills, agents, hooks or startup instructions.

## Short prompt, complex agent work

[PROMPT.md](PROMPT.md) is the entire example human request. The benchmark automatically attaches [BRIEF.md](BRIEF.md), an evaluator-owned synthetic dataset and shared public interaction contract so every candidate can be tested identically. The engineer should not have to author that specification. Both arms receive the identical prompt and fixture. This first adapter is for the original **Signal Harbor** browser dashboard; it intentionally does not claim universal arbitrary-prompt product delivery. Other media (native desktop, mobile, playable 3D games) would need actual runtime/visual evidence adapters, not more prompting. The physical delivery format for this test is an offline, static dashboard, not a universal app architecture or public deployment.

## Executable behavior

| Stage | Plain | Search |
| --- | --- | --- |
| Construct | One independent full-brief build | Three independent full-brief builds, with different concept lenses |
| Observe | Fixed browser checks and PNG captures | Identical checks and captures for each |
| Select | The candidate, if all gates pass | Fresh reviewer compares randomized anonymous captures, not builder rationale |
| Refine | No controller-directed refinement | Clone the best passing candidate, give it actual captures and actionable findings, rebuild/recheck |
| Retain | Original artifact | Fresh randomized comparison; accept refinement only if all gates pass and its score is strictly higher |

All builders start in separate fresh temporary directories; refinement receives only a copy of the incumbent and its visual evidence/feedback. They may use their native authorized tools, but should not spawn detached processes or touch unrelated projects. The controller runs serially, owns its own ephemeral loopback server and uses a fresh browser context per candidate. It checks 13 real interactions/layout/state assertions, including keyboard filtering, acknowledgment, persistence and mobile filtering, and records desktop, alert, detail, acknowledged and mobile captures. It blocks nonlocal HTTP resources. These checks are a floor, not a complete UX/accessibility or security audit.

A separate read-only Claude Code invocation gets the screenshots and observations (anonymized, with no source, build logs, cost or author explanation) and rates each dimension using 0–4 anchors: absent, weak, generic/functional, polished/coherent, exceptional with evidence. The controller requires successful Read tool receipts for every screenshot and observation file before accepting a structured review. These internal model opinions and successful tool reads do not prove taste or genuine understanding.

| Dimension | Weight | Excellent result |
| --- | ---: | --- |
| Theme | 25 | A distinctive, consistent maritime visual language carried through every screen/state, not just a name, accent color or illustration |
| Visual craft | 25 | High-quality custom graphic composition, charts, typography, spacing, icons and detail; graphics support the product instead of generic card grids, gratuitous gradients or pasted decoration |
| Workflow | 25 | Operator can rapidly understand priority, find a station, inspect history and handle an alert without friction |
| Interaction/accessibility | 15 | Readable contrast, focus, responsive states, clear feedback and effective touch/keyboard interaction |
| Data graphics | 10 | Accurate, useful, well-crafted charts and domain-specific visualizations with meaningful scales/labels |

## Run

Python 3.12 and a current, separately authenticated Claude Code (the adapter uses the [print-mode CLI flags](https://code.claude.com/docs/en/cli-reference), including structured streaming results). Set up [Playwright Chromium](https://playwright.dev/python/docs/library) independently. The runner performs a real browser-render preflight before making paid model calls. It does not install tools automatically, bypass permissions or ask for a sign-in.

From the repository root:

```powershell
python -m pip install -r experiments/design-search/requirements.txt
python -m playwright install chromium
python -m unittest discover -s experiments/design-search -v
$env:KISS_BROWSER_TEST = "1"
python -m unittest discover -s experiments/design-search -v
```

If using a different installed Chromium executable, set `KISS_CHROMIUM` for browser tests and pass `--chromium PATH` to the runner. A failed preflight means no model calls. The browser test uses a deterministic, deliberately plain fixture, not a quality claim.

Choose a personally authorized estimated list-price ceiling and time ceiling; the two commands below authorize **up to an estimated $60 each** (not a guaranteed billing limit). Change those values to your actual authorization. Model usage may exceed the estimates; unknown spend or CLI errors halt the controller. Costs are recorded separately, not subtracted from scores. Use a clean disposable account/workspace, no production credentials, secrets or unrelated connected tools. Ordinary Claude Code permissions still apply; unknown permission prompts are denied. This experiment is not an OS sandbox, and executing generated browser content is not risk-free.

```powershell
python experiments/design-search/run.py --live --condition plain --budget 60 --output ../harbor-plain-01
python experiments/design-search/run.py --live --condition search --budget 60 --output ../harbor-search-01
```

Both default to Opus 5.6 medium effort and an equally authorized two-hour ceiling. `--prompt "Build me a premium-looking harbor dashboard with an atmospheric maritime theme"` substitutes a short request compatible with the fixed fixture; use exactly the same text in both conditions. `--model`, `--effort`, `--seed` and `--seconds` are configurable; pin them. For search, the controller shares the remaining allowance across the planned three builders, selection, refinement and comparison. A user-supplied, authorized `--builder-mcp PATH` optionally enables the same explicit connector configuration for every builder in both conditions (for instance, approved graphics or browser tooling); no auto-installation or blanket tool approvals. The reviewer remains restricted to reading the evidence. By default the adapter uses safe mode and no MCP; with an explicit builder config, safe mode is omitted for builders, so ensure a clean Claude profile without unrelated skills/memory, and confirm actual capabilities/permissions before the trial. Do not put credential contents in the recorded prompts/results.

## Judge the product, not the controller

Run separate sequential trials at the same generous ceilings, with identical real tool access, model, effort and OS/browser. Preserve original files and serve each original selected artifact as-is on independently assigned loopback ports; each is an offline browser deliverable, not a publicly hosted deployment. For a reviewer use a fresh profile and data state. Randomize A/B presentation, keep private mappings/logs hidden, and have at least three fresh builds per condition and multiple independent humans actually operate the applications at desktop and mobile widths. They must not see the internal model review, author or cost. Supplement automated checks with evaluator-owned held-back journeys, contrast/keyboard/focus checks and examination of graphics for accuracy and asset provenance; public test IDs are not a secure evaluator boundary. Do not repackage the app or disable its features for review.

Predeclare essential gates and a meaningful effect size (suggested: at least 10/100 points higher median blinded human quality, with no essential gate regression and repeated preference). Rate six dimensions from the original product rubric if desired, but use the five design ratings above consistently for the primary design comparison. Preserve per-reviewer scores, disagreement, raw observations, functional gates, costs and time separately. Report a tie as no demonstrated win. An optional equal-resource independent-restarts arm can separate the value of search and feedback from simply sampling more products. Internal selection scores are not outcome measures.

Each run records prompts, CLI commands/results, original candidate artifacts, screenshots, checks, anonymization mappings, model reviewer scores, comparison, selected product/evidence and summary. Scrub sensitive material before sharing raw traces. The latest controller tests exercise isolated candidate selection, successful refinement, tie/rejection behavior, missing image reads and unsafe artifact links; the actual browser smoke test is opt-in. No live Claude builds, real visual quality gains or working external MCP integrations are claimed. The local Chromium executable was unavailable and browser installation was blocked in the development executor, so live capture remains to be verified on the user's host.

If the search wins on independent product judgments, the next experiment should automate brief and art-direction research from a short arbitrary prompt and extend real evidence adapters to native games/apps. If it ties again, do not add generic instructions or promote the branch.
