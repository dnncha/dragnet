#!/usr/bin/env python3
"""Replay minimized incident logs and score optional independently reviewed field results."""
import argparse
import hashlib
import json
import math
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/dragnet/scripts"))
import netcheck

CORPUS = ROOT / "tests/incidents.json"
HEADER = """## Signals
| Tier | Signal | Runs |
|---|---|---|
| inner | fixture | gate |
## Escape log
| Date | Class | Symptom | Class guard | Rung | Proved |
|---|---|---|---|---|---|
"""


def replay():
    incidents = json.loads(CORPUS.read_text())
    cases = []
    for item in incidents:
        rows = (f"| 2026-01-01 | {item['first']} | initial | {item['prior']} | 2 | yes |\n"
                f"| 2026-01-02 | {item['next']} | {item['incident']} | regression | 7 | yes |\n")
        cases.append((item["id"], rows, item["repeat"]))
    cases.extend([
        ("empty-guard", "| 2026-01-01 | audio | silent | | 4 | yes |", True),
        ("missing-proof-column", "| 2026-01-01 | audio | silent | test | 4 |", True),
        ("no-claim", "| 2026-01-01 | audio | silent | test | 7 | pending |", False),
    ])
    hits, misses, false_positives = [], [], []
    first = None
    start = time.monotonic()
    with tempfile.TemporaryDirectory() as work:
        path = Path(work) / "NET.md"
        for name, rows, broken in cases:
            header = HEADER
            if name == "missing-proof-column":
                header = header.replace(" Proved |", "").replace("|---|---|---|---|---|---|", "|---|---|---|---|---|")
            path.write_text(header + rows)
            report = netcheck.summary(path)
            detected = bool(report["problems"] if name in ("empty-guard", "missing-proof-column") else report["open_classes"])
            if broken and detected:
                hits.append(name)
                if first is None:
                    first = round(1000 * (time.monotonic() - start), 3)
            elif broken:
                misses.append(name)
            elif detected or report["problems"]:
                false_positives.append(name)
    return {
        "identity": hashlib.sha256(CORPUS.read_bytes() + Path(__file__).read_bytes()).hexdigest(),
        "planted": len(hits) + len(misses), "detected": len(hits), "controls": len(cases) - len(hits) - len(misses),
        "misses": misses, "false_positives": false_positives, "first_detection_ms": first,
    }


def field_metrics(data):
    def elapsed(value):
        if type(value) not in (int, float) or not math.isfinite(value) or value < 0:
            raise ValueError("expected nonnegative milliseconds")
        return value

    findings = data["findings"]
    if not isinstance(findings, list):
        raise ValueError("expected a list of reviewed findings")
    ids = set()
    confirmed = []
    false = 0
    for item in findings:
        if not item["id"] or item["id"] in ids or not item["evidence"].strip():
            raise ValueError("each reviewed finding needs unique ID and evidence")
        ids.add(item["id"])
        if item["verdict"] == "new":
            confirmed.append(elapsed(item["at_ms"]))
        elif item["verdict"] == "false-positive":
            false += 1
        else:
            raise ValueError("expected new or false-positive")
    return {"new_defects": len(confirmed), "false_positives": false,
            "first_new_ms": min(confirmed, default=None),
            "gate_delta_ms": elapsed(data["gate_after_ms"]) - elapsed(data["gate_before_ms"])}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--field", type=Path)
    parser.add_argument("--log", type=Path)
    args = parser.parse_args()
    result = replay()
    metrics = {"replay": result, "field": None, "recurrence": None}
    if args.field:
        metrics["field"] = field_metrics(json.loads(args.field.read_text()))
    if args.log:
        report = netcheck.summary(args.log)
        if not report["ok"]:
            parser.error("resolve log errors before comparing recurrence")
        metrics["recurrence"] = {key: report[key] for key in
                                 ("verified_classes", "confirmed_repeat_classes", "confirmed_repeat_rate",
                                  "dated_classes", "later_repeat_classes", "repeat_rate")}
        metrics["recurrence"]["outstanding"] = len(report["open_classes"])
    print(json.dumps(metrics, indent=2))
    return int(bool(result["misses"] or result["false_positives"]))


if __name__ == "__main__":
    sys.exit(main())
