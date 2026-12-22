# Deliver the product, not a scaffold

Load this only for an authorized request to create or substantially improve a complete product, regardless of medium. Do not turn a plan-only request into implementation.

## Understand the outcome

Translate the prompt into the intended user, core experience, meaningful quality bar and delivery surface. A native app, game, desktop program, service, site and library are different products. Choose an appropriate platform from intent and context; do not silently turn a game or native app into a web mockup, or assume deployment is authorized. State reversible assumptions. Batch genuinely blocking decisions and installation/permission needs before work; do not expect the user to orchestrate tools.

Consider distinctive, viable creative directions and tradeoffs. Where useful, compare working prototypes or rendered alternatives, not merely persuasive descriptions. Keep scope coherent: one polished, complete core product is better than many fake or unfinished features.

## Prepare the actual environment

Run `python .claude/skills/kiss/product_env.py --project . --target TARGET` (use KISS's installed script path when global; add `--require NAME` for selected executables). This is a starting inventory, not a readiness verdict or a mandatory stack. Inspect existing project files, actual host tools and available native MCP/connectors. Identify what the chosen product needs to **build, run, observe, interact, test and deliver**. For each missing capability, decide the simplest credible tool, installation source, exact approved installation/configuration action and a real smoke check.

Read the current official installation docs. Prefer the project's pinned tooling and existing tools; do not install all suggested candidates. With the user's authorization, execute the applicable installer or configuration through native tools in the target workspace, then probe the real capability. Do not just hand the user setup commands if authorized execution is available. Never bypass permissions, run unreviewed remote scripts, overwrite existing MCP configuration, expose credentials, buy assets, publish, deploy or sign in as the user without authorization. Batch necessary approvals. When a GUI installer, restart, account action or unsupported host requires the human, finish independent work and explain that one required step. A PATH hit or installed package is not proof of working access.

Examples (choose the actual medium; use official current docs):
- Web: real browser, network/console observations, keyboard/mobile views, actual build and deployable artifact; local server is a preview, not automatic release.
- Desktop/mobile: intended OS SDK, emulator/device, packaging and installation/launch test; browser preview does not prove native behavior.
- Game: chosen engine/editor, native runtime/scene tools, player input, playtest and visual/audio feedback. For Roblox, use the [official Studio MCP](https://create.roblox.com/docs/studio/mcp) if available; probe state and tree, confirm the authorized local place, use real input and screenshots, check output, save a playable local artifact. Rojo or asset tools are optional when justified. Do not mutate unrelated places or publish.
- Service/library: real interfaces, runtime state, integration/adverse cases, build/package and usage instructions.

## Build, experience, challenge, refine

Work toward an integrated artifact, not a list of scripts. Use the native engine/runtime and available asset-authoring tools with appropriate licenses; create original cohesive content. Inspect what the user actually experiences: exercise complete journeys or game loops, failure states, actual rendered output or packaged executable. For a visual product, inspect composition, state, readable controls, motion and interaction where applicable; gameplay must be played, not judged by script review. Fresh independent critique is useful where it can uncover material quality gaps; give reviewers the actual artifact and original brief before author rationale. Improve real weaknesses and retest changed behavior. Use human feedback for subjective experience where available; label model-only judgments.

Proceed until the authorized product meets its meaningful quality bar or actual constraints prevent further progress. Preserve a best working version during risky experimentation. Time, tokens and agent count are not quality criteria. A passing test, static screenshot, launched server or generated file alone is not completion.

## Deliver and prove

Return an actual runnable/usable artifact at the requested delivery surface: packaged/installable build or playable place where appropriate, source and reproducible launch instructions, verified behavior and limitations. Release or deployment requires separate authorization when applicable. Demonstrate actual launch/interaction plus relevant quality evidence from the final candidate; use [verification receipts](../verify-everything/RUNNER.md) for executable checks when applicable; distinguish local preview, build, installation, deployment and production verification. Report unverified capabilities, incomplete requirements and real blockers as such. Never represent a local mockup as a finished native product.
