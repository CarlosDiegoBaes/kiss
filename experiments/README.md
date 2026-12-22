# experiments

Document hypotheses, setup, observations and limitations. Keep experimental changes separate from stable instructions until reviewed.

- [Flask blind-review pilot](blind-review-flask/README.md): tied detection, higher KISS resource usage; study limitations documented.

- [BIDOOF real project trial](streamlined-kiss/bidoof/README.md): the next live comparison.
- [Self-improvement prototype](https://github.com/CarlosDiegoBaes/kiss/tree/b2ea1d137102fdd68c84f4bacd8074b47650c0b6/experiments/self-improvement): set aside until a real evaluation shows a reason to use it. The archived proposer uses `--bare`, which [does not use subscription login](https://code.claude.com/docs/en/headless#start-faster-with-bare-mode); Anthropic API use in that mode requires API authentication. No live improvement has been demonstrated.

- [Adaptive lesson retrieval](adaptive-memory/README.md): local keyword retrieval, with a matched evaluation planned.

- [Unslop](unslop/README.md): seven explicit modes, an engineering blueprint and independent debate, with a matched evaluation planned.

- [Quality-first product benchmark](quality-first/README.md): evaluate finished-product quality, not token or time optimization; separate experimental configuration.

- [Adaptive runtime](adaptive-runtime/README.md): opt-in, budget-aware candidate feedback and independent scoring; live comparisons pending.

- [Prompt-to-product](prompt-to-product/README.md): compare actual complete, playable/installable products; require real tool setup and product experience, not code generation or token savings.

- [Design search](design-search/README.md): one short user prompt, competing real visual directions, grounded independent design evaluation and refinement; finished-product quality is the only win.
