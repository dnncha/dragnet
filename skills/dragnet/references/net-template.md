# Feedback log

Copy the block, replace the example commands and describe actual coverage. Keep the log short. Archive settled detail with a link, retaining class names, dates, outcomes and proof history for recurrence analysis.

```markdown
# Feedback net

Inner loop runs `python3 -m unittest`. The gate runs `bash scripts/gate.sh`.

## Signals

| Tier | Signal | Command | Runs | Time | Status |
|---|---|---|---|---|---|
| inner | Unit tests | python3 -m unittest | inner, gate | 2 s | deterministic |

## Risk surfaces

| Journey | Paths | Impact and likelihood | Observable outcome | Evidence gap |
|---|---|---|---|---|
| Import | src/import | high, recent fixes | Saved rows reopen intact | Recovery after cancel |

## Holes

1. Replay cancel during import and reopen the saved data.

## Escape log

| Date | Class | Symptom | Cause and fix | Guard | Outcome | Reach | Fidelity | Speed | Reliability | Proved | Review |
|---|---|---|---|---|---|---|---|---|---|---|---|
```

Append one row per incident. Use ISO dates and stable class names. Put a short guard ID in Guard and the user-visible invariant in Outcome. Speed includes measured time to first failure. Record the scope, environment, repeat results and remaining limits. Escape literal pipes with `\|`.

Proved takes `receipt: proofs/import.json` or `unverified: reason`. See [proof collection](escapes.md). On a repeat, put one of `bypassed`, `removed`, `incomplete`, `narrower` or `distinct` in Review followed by a colon, a space and the specific reason. A reviewed repeat requires fresh evidence. Same-day and undated matches need chronology checked. Use a distinct class for unrelated causes once verified.

Keep prior tables intact. Append a table in the new format under the same heading. Preserve missing proof as unverified. Run `python3 tools/netcheck.py NET.md` in the gate. It checks structure and any supplied receipts. Use `--strict` to also fail on outstanding reviews or missing evidence in a fully migrated log. Use `--fleet --json` with paths for an inventory. Scripts need Python 3.9 or newer.

Use Runs for real triggers such as compiler, inner, gate, release, live or scheduled operational monitoring with scheduler and cadence. List exploratory runs separately. Optional scored signals follow [the evaluation guide](sweeps-and-evals.md).
