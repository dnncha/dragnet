# Dragnet feedback net

Run `python3 -B tests/guard.py` for a focused check and `bash scripts/gate.sh` for the gate.

## Signals

| Tier | Signal | Command | Runs |
|---|---|---|---|
| inner | Malformed and valid log fixtures | python3 -B tests/guard.py | inner, gate |
| gate | Receipt, recurrence, recon and policy regressions | bash scripts/gate.sh | gate |

## Risk surfaces

A false proof can hide every later recurrence. Replay empty guards and incomplete evidence before accepting changes. Treat the gate marker as local evidence, with the adapter and gate subject to review.

## Holes

1. Check unfamiliar project adapters for false completion markers when onboarding them.

## Escape log

| Date | Class | Symptom | Cause and fix | Guard | Outcome | Reach | Fidelity | Speed | Reliability | Proved | Review |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2026-12-28 | False proof | Empty guards received credit | Missing columns implied success. Require named guards and check receipts. | guard-required | Reject unnamed guards | Missing proof and placeholder guard | Real parser on minimized logs | 113 ms | Both faults rejected on repeated Agent37 runs, two valid controls passed | receipt: proofs/guard-required.json | |
| 2026-12-29 | Broken help links | README and plugin sent readers to a 404 | Retired external page. Use the bundled guide and repository. | guide-links | Open the bundled guide and repository | README and plugin | Parse both published files and require a local target | 103 ms | Both broken links rejected, valid relative links passed | receipt: proofs/guide-links.json | |
