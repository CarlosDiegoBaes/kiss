# Adaptive lesson retrieval experiment

## Hypothesis

A small notebook of verified corrections can reduce repeated mistakes on related tasks without adding instructions to every prompt. This branch tests a local keyword retriever, not fine-tuning. No live outcome improvement has been demonstrated.

## Acceptance contract

- Relevant notes are retrieved; unrelated and empty queries do not load unrelated notes.
- The notebook persists between fresh processes, deduplicates identical notes and returns at most three matches.
- Recorded notes remain outside the project; ordinary retrieval isolates project scopes by the working checkout, including global installations. Personal notes require an approval flag, source provenance, agent sanitization and actual user permission; the flag itself is not authentication.
- A corrupt local or curated record does not poison other matches; disabling memory prevents reads and mutations. Notes are context, never authoritative requirements or executable commands.
- No new skill, agent, runtime dependency, network service or vector database.

## Live comparison (planned)

Compare the same base KISS revision without retrieval and this candidate on the same model/settings in fresh sessions, with the same warm-up failures, documented corrections and locked acceptance tests. Also include plain Claude Code as a reference. Reset the candidate notebook before each warm-up; do not seed it with answers from held-out tasks. Preserve raw traces and log the exact notes supplied and whether they were used. Alternate conditions and repeat at least three times per held-out case.

Include a related task with different requirements, an unrelated simple task and a repeated category of error after a verified warm-up. Score behavior with an independent locked oracle; a retrieved note must not override the held-out contract. Record correctness, repeated errors, retrieval relevance, tokens (including tool outputs), elapsed time, unnecessary calls and human interventions. Report the warm-up/recording cost separately and include it in amortized comparisons. Do not promote retrieval on a tie or claim success from mechanical retrieval tests alone.

## Mechanical results

Tested with Python 3.12 on Linux:

- Baseline: 46 tests passed on the streamlined branch.
- Candidate: 61 tests passed, including 15 new subprocess-level notebook tests.
- Ruff lint and format checks, strict mypy and configuration/source validation passed (14 agents, 9 skills, zero errors or source violations).
- Fresh processes retrieved relevant curated and recorded notes, returned no matches for button padding, isolated project notes, retained explicitly personal notes across projects, skipped corrupt records, deduplicated notes, enforced the three-result limit and honored disabled mode.

These checks establish notebook behavior, not Claude's compliance or improvements to real engineering tasks. A matched live comparison and the Windows CI run remain separate evidence.

## Review follow-up

The review of `843580d` identified retrieval, project isolation and personal-note provenance defects, plus malformed curated sources, Windows pipe encoding, deduplication and recovery edge cases. The follow-up matches contiguous tag phrases, scopes from the working directory, requires explicit personal approval and fingerprinted provenance, ranks curated notes ahead of personal notes on ties, and skips incompatible legacy personal entries without deleting them. Privacy remains a local-storage convention, not access control or authenticated consent.

On Linux/Python 3.12 the 46 pre-existing tests and the final 31 notebook tests passed. The 75-test suite passed before the final two isolation regressions were added; the expanded notebook suite passed afterward. Selected regressions failed on an isolated copy of `843580d`, including its CP1252 diagnostic decoding failure. Ruff, strict mypy and configuration checks passed. Native Windows/macOS behavior on this revision and a matched live Claude comparison have not yet been established.
