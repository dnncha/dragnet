# Measuring Dragnet

In the Dragnet source checkout run `python3 tools/benchmark.py` on demand. The small anonymized corpus reduces historical audio, generated-data, test-wiring and checkout incidents to paired log entries with synthetic dates. Two planted proof defects challenge the validator. It scores repeat detection, missed cases, false alarms on controls and time to the first correct flag. A miss or false alarm exits nonzero. Compare only identical fixture and scoring hashes. This measures the checker, not a coding agent’s discovery ability.

For a field trial, reserve unseen failures and valid controls from a clean project revision. Withhold answers from the agent. Fix the revision, workload, runner and time budget across trials. Independently replay each candidate against the original revision, deduplicate by root cause and exclude known and planted cases from new discoveries. Measure equivalent gates before and after. Use a reviewed file with this shape, substituting actual measurements.

```json
{
  "gate_before_ms": 1500,
  "gate_after_ms": 1525,
  "findings": [
    {"id": "cancel", "verdict": "new", "at_ms": 4200, "evidence": "replay/stop.txt"},
    {"id": "quiet", "verdict": "false-positive", "evidence": "replay/sustain.txt"}
  ]
}
```

Run `python3 tools/benchmark.py --field reviewed.json --log /path/to/NET.md`. Absent field data stays null. Timing begins when the trial starts. First discovery is null when no new defect was confirmed. Keep the evidence private.

Use confirmed_repeat_rate as the fraction of verified classes with a later, reviewed same-cause escape after verified protection. It is a lower bound while reviews remain open. Track the denominator, outstanding reviews, exposure window and release volume. With no verified classes the rate is unknown. The broader repeat_rate counts dated class labels that appear on multiple days, including unverified and distinct causes. Investigate these leads before drawing conclusions. Pair results with gate cost, false positives and time to detection.

## Blind product challenge

Copy only `tests/challenge/` to a disposable project. The small Python examples reconstruct three historical failure patterns with synthetic inputs. Keep the scorer, incident log and any previous solutions out of the agent’s context. Give the candidate skill the same bare audit request and budget each time. Capture time to first useful finding, which causes it found and any incorrect diagnoses. Review changes before running them.

From the Dragnet checkout, `python3 tools/holdout.py tests/challenge --baseline` checks that all four affected outcomes still fail on the seed and five valid behaviours work. After the trial, use `python3 tools/holdout.py <reviewed-checkout>` without the baseline flag. It requires the public interfaces to work. A fix gets credit only when the affected outcomes pass and controls stay green. Inspect that the agent added a meaningful guard and did not hardcode the examples. Report the two playback scenarios as one cause. Keep field discoveries separate from this exercise.
