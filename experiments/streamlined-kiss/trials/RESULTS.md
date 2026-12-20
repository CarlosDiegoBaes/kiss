# Round 3: symptom-only prompt

Run December 20, 2026 (Pacific). Claude Code 2.1.353, `claude-sonnet-5-5`, new session per run, order plain/KISS alternating, 600-second limit for both. KISS is `e49d1ae` with `/kiss` before the prompt. The locked oracle is unchanged from `5a8fc2b`.

| Run | Version | Checks | Wall time (s) | Total tokens | 120 s command timeout | Mentioned the 409 case |
|---|---|---|---|---|---|---|
| 1 | Plain | 5/6 | 150.2 | 302,155 | yes | yes |
| 2 | KISS | 5/6 | 143.3 | 225,552 | yes | yes |
| 3 | Plain | 5/6 | 146.3 | 255,598 | yes | yes |
| 4 | KISS | 5/6 | 18.9 | 177,217 | no | yes |
| 5 | Plain | 5/6 | 148.2 | 300,953 | yes | yes |
| 6 | KISS | 5/6 | 16.8 | 176,749 | no | **no** |
| Mean | Plain | 5/6 | 148.2 | 286,235 | 3 of 3 | 3 of 3 |
| Mean | KISS | 5/6 | 59.7 | 193,173 | 1 of 3 | 2 of 3 |

## Reading it
- **Tie on correctness.** Every run fixed both workspace bugs and failed only `conflict` (expected 409, observed 200).
- **The failed check is an ambiguous requirement, not a clear missed diagnosis.** Nothing in the prompt or project says a reused key with a different payload should return 409. Five of six runs noticed the behavior and left it unchanged; run 6 did not mention it.
- **Do not claim KISS is faster or cheaper.** The gap follows the timeouts. Claude wrote a stray `cat > $TMPDIR/...` that waits for input. Over rounds 2 and 3 it happened in 4 of 6 KISS jobs runs and 3 of 6 plain ones, so it is not specific to KISS.
- **KISS's machinery went unused.** No KISS jobs run in either round started an agent, or opened `orchestration` or another skill file. They read `CLAUDE.md` and `BELIEFS.md`.

## Limits
Three runs per version, one small project, one model. `5a8fc2b` was not rerun with this prompt, so this does not compare the old and new routing. Checks were scored automatically; the "mentioned" column was read by the tester, who knew each version.

## Files
`measurements.csv` has every run from rounds 2 and 3. The `.jsonl` files hold messages, commands, tool results and token receipts. Local paths are shortened, and session setup and internal reasoning are left out. In round 2, the tester stopped a hung process in runs 2 and 6 after each had finished its work, so use active time, not wall time, for those two. For the Flask reviews use wall time, because active time leaves out the wait for the reviewer.
