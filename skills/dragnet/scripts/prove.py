#!/usr/bin/env python3
"""Run reviewed commands only. Never execute commands in a log or receipt."""
from __future__ import annotations

import argparse
import json
import os
import re
import shlex
import subprocess
import sys
import time
from pathlib import Path

from netcheck import CASES, fingerprint, marker, validate_receipt


def collect(guard: str, outcome: str, check: list[str], gate: list[str],
            files: list[str], timeout: float, bug: str, date: str) -> dict:
    root = Path.cwd()
    receipt = {
        "version": 1, "class": bug, "date": date, "guard": guard, "outcome": outcome,
        "check": check, "gate": gate,
        "files": {name: fingerprint(root, name) for name in files},
        "runs": {},
    }
    for case, code in CASES.items():
        env = os.environ.copy()
        env.pop("DRAGNET_CASE", None)
        if case != "gate":
            env["DRAGNET_CASE"] = case
        start = time.monotonic()
        result = subprocess.run(gate if case == "gate" else check, env=env, timeout=timeout,
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        elapsed = round((time.monotonic() - start) * 1000, 3)
        expected = marker(guard, case)
        lines = result.stdout.decode(errors="replace").splitlines()
        verdicts = [line for line in lines if re.match(rf"^(?:PASS|FAIL) {re.escape(guard)}(?: |$)", line)]
        if result.returncode != code or verdicts != [expected]:
            raise ValueError(f"{case}: exit {result.returncode}, expected {code} and exactly one '{expected}'. "
                             "Inspect the focused command separately.")
        receipt["runs"][case] = {"exit": code, "marker": expected, "ms": elapsed}
    validate_receipt(receipt, root, guard, outcome, bug, date)
    return receipt


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("guard", "bug", "date", "outcome", "check", "gate", "output"):
        parser.add_argument("--" + name, required=True)
    parser.add_argument("--file", action="append", required=True)
    parser.add_argument("--timeout", type=float, default=600)
    args = parser.parse_args()
    try:
        check, gate = shlex.split(args.check), shlex.split(args.gate)
        if not check or not gate:
            raise ValueError("supply both commands")
        receipt = collect(args.guard, args.outcome, check, gate, args.file, args.timeout, args.bug, args.date)
        with Path(args.output).open("x") as stream:
            json.dump(receipt, stream, indent=2, sort_keys=True)
            stream.write("\n")
        for case, run in receipt["runs"].items():
            print(f"{case}: {run['marker']} ({run['ms']} ms)")
    except (ValueError, OSError, subprocess.TimeoutExpired) as exc:
        print(f"proof incomplete: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
