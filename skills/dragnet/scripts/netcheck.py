#!/usr/bin/env python3
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import re
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence

UNWIRED = re.compile(
    r"\b(by hand|manual(ly)?|not scheduled|unscheduled|on demand|ad hoc|when someone remembers|occasional(ly)?)\b", re.IGNORECASE
)
SCHEDULED_TIERS = re.compile(r"^(nightly|weekly|daily|hourly|occasional|on demand|bench|scheduled|canary)", re.IGNORECASE)
WIRED_TRIGGERS = re.compile(
    r"\b(compiler|editor|save|hook|pre-commit|commit|inner|gate|merge|ci|release|deploy|scheduled|cron|launchd"
    r"|live|alert|human|per release|every change)\b",
    re.IGNORECASE,
)
SCHEDULED_RUNS = re.compile(r"scheduled\b.{3,}", re.IGNORECASE)
Row = tuple[int, list[str]]


@dataclass(frozen=True)
class Problem:
    line: int
    message: str


@dataclass(frozen=True)
class Signal:
    line: int
    tier: str
    runs: str
    signal: str


@dataclass(frozen=True)
class Escape:
    line: int
    bug_class: str
    date: str
    guard: str
    outcome: str
    proved: str
    reason: str
    review: str


@dataclass
class Net:
    signals: list[Signal] = field(default_factory=list)
    scored_signals: list[Signal] = field(default_factory=list)
    escapes: list[Escape] = field(default_factory=list)
    problems: list[Problem] = field(default_factory=list)


def cells(line: str) -> list[str]:
    body = line.strip().removeprefix("|").removesuffix("|")
    return [c.strip() for c in re.split(r"(?<!\\)\|", body)]


def tables(text: str) -> Iterator[tuple[str, list[Row]]]:
    heading = ""
    rows: list[Row] = []
    fence = ""
    for number, line in enumerate(text.splitlines(), 1):
        if fence:
            if line.strip() == fence:
                fence = ""
            continue
        if line.strip().startswith(("```", "~~~")):
            fence = line.strip()[:3]
            if rows:
                yield heading, rows
                rows = []
            continue
        if line.startswith("#"):
            if rows:
                yield heading, rows
                rows = []
            heading = line.lstrip("#").strip()
            continue
        if line.lstrip().startswith("|"):
            rows.append((number, cells(line)))
        elif rows:
            yield heading, rows
            rows = []
    if rows:
        yield heading, rows


def is_separator(row: list[str]) -> bool:
    return all(set(c) <= set("-: ") for c in row)


def column(header: list[str], *names: str) -> int | None:
    for index, name in enumerate(header):
        if any(name == n or name.startswith(n) for n in names):
            return index
    return None


def cell(row: list[str], index: int | None) -> str:
    return row[index] if index is not None and index < len(row) else ""


def check_signal(tier: str, runs: str, label: str) -> str | None:
    if tier.lower().startswith("human"):
        return None
    if not label.strip() or not tier:
        return "missing signal name or tier"
    if not runs:
        return f"signal '{label}' has an empty Runs cell"
    if UNWIRED.search(runs) or re.search(r"\b(not|never|no) (?:in )?(?:the )?(gate|ci|hook|inner)\b", runs, re.I):
        return f"signal '{label}' is written but not wired: Runs says '{runs[:60]}'. Schedule it, gate it, or move it to Holes"
    if SCHEDULED_TIERS.match(tier) and not SCHEDULED_RUNS.match(runs):
        return f"signal '{label}' is tier '{tier}' but Runs does not say 'scheduled: <where, when>'"
    if not WIRED_TRIGGERS.search(runs):
        return f"signal '{label}' Runs cell '{runs[:60]}' names no trigger (hook, inner, gate, release, scheduled, live)"
    return None


def read_signals(net: Net, heading: str, rows: list[Row], *, scored: bool = False) -> None:
    header = [h.lower() for h in rows[0][1]]
    tier_i = column(header, "tier")
    runs_i = column(header, "runs")
    name_i = column(header, "signal", "command")
    if runs_i is None:
        net.problems.append(Problem(rows[0][0], f"signals table under '{heading}' has no 'Runs' column naming what triggers each signal. "
                                                 "This NET.md predates it: add the column from net-template.md and fill one trigger per row"))
        return
    target = net.scored_signals if scored else net.signals
    for number, row in rows[1:]:
        if is_separator(row):
            continue
        tier = cell(row, tier_i) if tier_i is not None else ("scored" if scored else "")
        signal = Signal(number, tier, cell(row, runs_i), cell(row, name_i))
        target.append(signal)
        message = check_signal(signal.tier, signal.runs, signal.signal[:70])
        if message:
            net.problems.append(Problem(number, message))


CASES = {"original": 1, "sibling": 1, "fixed": 0, "control": 0, "gate": 0}
EMPTY = re.compile(r"^(?:[-—–. ]+|none|none yet|no guard|no|pending|todo|tbd|n/a|unknown|not yet|yes)?$", re.I)


def marker(guard: str, case: str) -> str:
    verdict = "FAIL" if CASES[case] else "PASS"
    return f"{verdict} {guard}" + ("" if case == "gate" else f" {case}")


def local_file(root: Path, name: str) -> Path:
    if not isinstance(name, str) or Path(name).is_absolute():
        raise ValueError("expected a relative file path")
    path = (root / name).resolve()
    if not path.is_relative_to(root.resolve()) or not path.is_file():
        raise ValueError(f"missing or external file: {name}")
    return path


def fingerprint(root: Path, name: str) -> str:
    return hashlib.sha256(local_file(root, name).read_bytes()).hexdigest()


def validate_receipt(data: dict, root: Path, guard: str, outcome: str, bug: str, date: str) -> None:
    if not isinstance(data, dict) or type(data.get("version")) is not int or data.get("version") != 1 or data.get("guard") != guard or data.get("outcome") != outcome:
        raise ValueError("receipt version, guard or outcome mismatch")
    if not date or datetime.date.fromisoformat(date).isoformat() != date or data.get("date") != date or data.get("class") != bug:
        raise ValueError("receipt date or class mismatch")
    if not re.fullmatch(r"[a-zA-Z0-9._/-]+", guard) or EMPTY.fullmatch(outcome):
        raise ValueError("expected guard ID and observable outcome")
    for key in ("check", "gate"):
        cmd = data.get(key)
        if not isinstance(cmd, list) or not cmd or not all(isinstance(s, str) and s.strip() for s in cmd):
            raise ValueError(f"missing {key} command")
    if not isinstance(data.get("files"), dict) or not data["files"]:
        raise ValueError("missing fixture and guard fingerprints")
    for name, digest in data["files"].items():
        if fingerprint(root, name) != digest:
            raise ValueError(f"changed evidence input: {name}")
    runs = data.get("runs")
    if not isinstance(runs, dict) or runs.keys() != CASES.keys():
        raise ValueError("need original, sibling, fixed, control and gate")
    for case, code in CASES.items():
        run = runs[case]
        if (not isinstance(run, dict) or type(run.get("exit")) is not int or run["exit"] != code
                or run.get("marker") != marker(guard, case) or type(run.get("ms")) not in (int, float)
                or not 0 <= run["ms"] < float("inf")):
            raise ValueError(f"invalid {case} evidence")


def read_escapes(net: Net, heading: str, rows: list[Row], root: Path) -> None:
    header = [h.lower() for h in rows[0][1]]

    def index(*names: str) -> int | None:
        return next((header.index(name) for name in names if name in header), None)

    cls = index("class", "bug class")
    guard = index("guard", "class guard", "guard added", "added", "class fix", "fix")
    proof = index("proved", "proof")
    outcome = index("outcome")
    modern = outcome is not None
    if cls is None or guard is None or proof is None:
        net.problems.append(Problem(rows[0][0], f"'{heading}' needs Class, Guard and Proved columns"))
    if modern and index("date") is None:
        net.problems.append(Problem(rows[0][0], "Outcome table requires Date"))
    for number, row in rows[1:]:
        if is_separator(row):
            continue

        def issue(message: str) -> None:
            net.problems.append(Problem(number, message))

        if len(row) != len(header):
            issue("escape columns shifted, check unescaped pipes")
        bug = cell(row, cls)
        label = cell(row, guard).strip("`")
        evidence = cell(row, proof).strip("`")
        target = cell(row, outcome)
        if not modern and index("rung") is None:
            issue("expected Outcome or legacy Rung column")
        if not class_key(bug) or EMPTY.fullmatch(bug) or EMPTY.fullmatch(label):
            issue("name the class and a concrete guard")
        date = cell(row, index("date"))
        try:
            date = datetime.date.fromisoformat(date).isoformat()
        except ValueError:
            date = ""
        if modern and (not date or EMPTY.fullmatch(target)):
            issue("supply ISO date and observable outcome")
        reason = "no receipt"
        if evidence.startswith("receipt:"):
            try:
                path = local_file(root, evidence.removeprefix("receipt:").strip())
                validate_receipt(json.loads(path.read_text()), root, label, target, bug, date)
                reason = ""
            except (OSError, ValueError, RuntimeError) as exc:
                reason = str(exc)
                issue("invalid receipt: " + reason)
        elif modern and not re.fullmatch(r"unverified: .+", evidence, re.I):
            issue("use receipt: path or unverified: reason")
        net.escapes.append(Escape(number, bug, date, label, target, evidence, reason, cell(row, index("review"))))


def check(text: str, root: Path = Path(".")) -> Net:
    net = Net()
    saw_signals = saw_escapes = False
    previous_header = None
    for heading, rows in tables(text):
        lowered = heading.lower()
        if "scored" in lowered or "benchmark" in lowered:
            read_signals(net, heading, rows, scored=True)
            continue
        if "signal" in lowered or lowered.startswith("commands"):
            saw_signals = True
            read_signals(net, heading, rows)
        if "escape" in lowered:
            if previous_header and re.fullmatch(r"\d{4}-\d{2}-\d{2}", rows[0][1][0]):
                rows = [previous_header, *rows]
            previous_header = rows[0]
            saw_escapes = True
            read_escapes(net, heading, rows, root)
    if not saw_signals:
        net.problems.append(Problem(0, "no signals table found"))
    elif not net.signals:
        net.problems.append(Problem(0, "no signals recorded"))
    if not saw_escapes:
        net.problems.append(Problem(0, "no escape log found"))
    return net


def class_key(text: str) -> str:
    return " ".join(re.findall(r"[^\W_]+", text.casefold()))


def summary(path: Path, strict: bool = False) -> dict:
    net = check(path.read_text(), path.parent)
    unproved = [e for e in net.escapes if e.reason]
    groups: dict[str, list[Escape]] = {}
    for entry in net.escapes:
        groups.setdefault(class_key(entry.bug_class), []).append(entry)
    repeats = []
    opened = []
    for group in groups.values():
        if len(group) < 2:
            continue
        group.sort(key=lambda e: (not e.date, e.date))
        unresolved = False
        for previous, current in zip(group, group[1:]):
            later = bool(previous.date and current.date and previous.date < current.date)
            reviewed = bool(not current.reason and current.proved != previous.proved
                            and re.fullmatch(r"(bypassed|incomplete|removed|narrower|distinct): .+", current.review))
            repeats.append({"cause": current.review.split(":")[0] if reviewed else None,
                            "class": current.bug_class, "prior": previous.line, "line": current.line,
                            "later": later, "reviewed": reviewed, "prior_verified": not previous.reason})
            unresolved |= not reviewed
        if unresolved:
            opened.append([e.line for e in group])
    repeats.sort(key=lambda item: (item["reviewed"], not item["later"], item["line"]))
    dated = {key for key, group in groups.items() if any(e.date for e in group)}
    repeated = {class_key(hit["class"]) for hit in repeats if hit["later"]}
    verified_classes = {key for key, group in groups.items() if any(not e.reason for e in group)}
    confirmed = {class_key(hit["class"]) for hit in repeats
                 if hit["prior_verified"] and hit["later"] and hit["reviewed"] and hit["cause"] != "distinct"}
    return {
        "confirmed_repeat_classes": len(confirmed), "verified_classes": len(verified_classes),
        "confirmed_repeat_rate": len(confirmed) / len(verified_classes) if verified_classes else None,
        "dated_classes": len(dated), "later_repeat_classes": len(repeated),
        "repeat_rate": len(repeated) / len(dated) if dated else None,
        "repo": path.absolute().parent.name, "file": str(path),
        "ok": not net.problems and not (strict and (unproved or opened)),
        "signals": len(net.signals), "scored_signals": len(net.scored_signals),
        "escapes": len(net.escapes), "verified": len(net.escapes) - len(unproved),
        "unproved": [asdict(e) for e in unproved], "open_classes": opened,
        "recurrences": repeats, "problems": [asdict(p) for p in net.problems],
    }


def report(result: dict, fleet: bool) -> None:
    name = result["repo"] if fleet else result["file"]
    status = "FAIL" if not result["ok"] else "PASS"
    print(f"{name}: {status} format/checks, {result['signals']} signals, "
          f"{result['verified']}/{result['escapes']} receipts verified, "
          f"{len(result['open_classes'])} repeated classes need review, {len(result['problems'])} errors")
    if fleet:
        return
    if result["verified_classes"]:
        print(f"  Confirmed later repeats: {result['confirmed_repeat_classes']}/{result['verified_classes']} verified classes")
    for hit in result["recurrences"]:
        status = "reviewed" if hit["reviewed"] else "investigate" if hit["later"] else "check chronology"
        print(f"{name}:{hit['line']}: {status} {hit['class']} (also line {hit['prior']})")
    for p in result["problems"]:
        print(f"{name}:{p['line']}: {p['message']}")
    for e in result["unproved"][:5]:
        print(f"{name}:{e['line']}: unverified {e['guard'][:65]} ({e['reason']})")
    if len(result["unproved"]) > 5:
        print("More unverified rows available with --json")


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate NET.md and identify repeat escapes without running project code.")
    parser.add_argument("paths", nargs="*", default=["NET.md"])
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--fleet", action="store_true")
    parser.add_argument("--strict", action="store_true", help="also fail unverified guards and unresolved repeats")
    args = parser.parse_args(argv)
    results = []
    for raw in args.paths:
        path = Path(raw)
        if path.is_dir():
            path /= "NET.md"
        try:
            results.append(summary(path, args.strict))
        except (OSError, UnicodeError) as exc:
            print(f"{path}: {exc}", file=sys.stderr)
            return 1
    if args.json:
        print(json.dumps(results if args.fleet or len(results) != 1 else results[0], indent=2))
    else:
        for result in results:
            report(result, args.fleet)
    return int(not all(r["ok"] for r in results))


if __name__ == "__main__":
    sys.exit(main())
