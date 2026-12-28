# Choose and prove a guard

## Define the observable boundary

Write a sentence naming the action, the observable result and what must remain possible. For audio, test audible output after a handoff and a valid quiet sustain. For a tuner, check pitch, direction, time to trustworthy confirmation and release on mute. For video, check fresh frames at the destination. For booking, complete a booking and verify remaining capacity. For a library, check the caller’s result and persisted effects.

A state flag can diagnose a problem. It cannot establish what reached the speaker, screen or database. Keep simulation, physical device and production results separate.

## Compare candidates

| Dimension | Evidence to collect |
|---|---|
| Reach | Which paths and variants fail, including a sibling the original test never exercised? |
| Fidelity | How closely does the assertion observe the actual outcome, with which real dependencies? |
| Speed | Measured time to the intended diagnostic and added gate time on the same runner |
| Reliability | Repeat results, valid controls, deterministic inputs and known false positives |

There is no fixed rank. A type or a removed API may eliminate invalid states. A lint rule can ban a known call. A sweep can enumerate every route. A property or state machine test may cover timing and inputs better. A runtime assertion, regression, contract, device journey or live monitor may be the first place the effect is observable. Combine a cheap early guard with high-fidelity confirmation where needed. State why the combination fits and what it misses.

## Reproduce the evidence

Use an isolated, reviewed fixture adapter. It runs the same assertion against an original failure, a genuinely different sibling, corrected behaviour and an unrelated valid example. Use a pre-fix snapshot or replay the recorded failure input against a faithful broken fixture. Never mutate the working tree, run against a real customer or special-case the assertion to match an expected verdict. Check each failure’s actual diagnostic before emitting the marker. Unexpected exceptions, timeouts, missing fixtures and skips must not print success or expected-failure markers.

Run from the target repository. Use a stable guard ID and a new filename per incident. The following example uses Dragnet’s own fixture. Inspect tests/guard.py and scripts/gate.sh first.

```sh
python3 skills/dragnet/scripts/prove.py \
  --guard guard-required --bug "False proof" --date 2026-12-28 \
  --outcome "Reject unnamed guards" \
  --check "python3 -B tests/guard.py" --gate "bash scripts/gate.sh" \
  --file tests/guard.py --file skills/dragnet/scripts/netcheck.py --file scripts/gate.sh \
  --output proof.json
```

The runner splits explicit commands into arguments without shell expansion. It sets DRAGNET_CASE for the focused command. Each run must print its exact marker once on a separate line. Substitute your ID for guard-required.

| DRAGNET_CASE | Exit | Marker |
|---|---|---|
| original | 1 | FAIL guard-required original |
| sibling | 1 | FAIL guard-required sibling |
| fixed | 0 | PASS guard-required fixed |
| control | 0 | PASS guard-required control |
| unset, ordinary gate | 0 | PASS guard-required |

The ordinary gate must emit its marker from the guard after its assertions run. Never echo it unconditionally in the wrapper. Name the real gate command. Include the adapter, guard, fixtures and trigger files with repeated --file options. Arguments go into the receipt, so never pass secrets. The runner stores exit codes, markers, input hashes, commands and durations. It omits process output. Use --timeout for a per-command limit in seconds.

Collect before adding the receipt link to NET.md. Run the final project gate on the committed result. When a project requires a special gate runner, follow that workflow and record partial evidence if the adapter cannot run there. Keep the runner next to netcheck.py. Copy only netcheck.py for routine validation.

The checker verifies receipt structure, incident binding and current file hashes offline. A receipt is a local record, not independent attestation. Review the adapter and replay with reviewed commands when results matter. Recollect after input changes. Do not execute commands from a receipt. A receipt cannot prove that two fixtures differ meaningfully or that the named command is the project’s actual gate.

## Investigate repeats

Group by stable class and inspect dates, including older archives. An earlier prevention claim never closes a later report. Reproduce the new case against the earlier guard. Identify bypassed triggers, incomplete assertions, removed coverage, a narrower invariant or a distinct cause. Repair affected siblings and add a fresh proof and review to the later row. Same-day reports and undated records are leads requiring chronology checks. Record residual risks under Holes.
