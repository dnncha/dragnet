import contextlib
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from guard import HEADER, CASES
import netcheck
import prove

ROOT = Path(__file__).resolve().parents[1]
OUTCOME = "Reject unnamed guards"
MODERN = HEADER + "| Date | Class | Guard | Outcome | Proved | Review |\n"
ROW = "| 2026-12-28 | Evidence | guard-required | Reject unnamed guards | receipt: proof.json | |\n"
LEGACY = HEADER + "| Date | Class | Class guard | Rung | Proved |\n"
FIRST = "| 2026-12-13 | Stale tracking | reset | 2 deleted path | yes |\n"
LAST = "| 2026-12-20 | stale-tracking | mute | 7 regression | yes |\n"


class Checks(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.path = self.root / "NET.md"
        self.receipt = self.root / "proof.json"
        (self.root / "source").write_text("v1")
        self.data = {
            "version": 1, "date": "2026-12-28", "class": "Evidence", "outcome": OUTCOME,
            "guard": "guard-required", "files": {"source": netcheck.fingerprint(self.root, "source")},
            "check": ["test"], "gate": ["gate"],
            "runs": {case: {"exit": code, "ms": 1, "marker": netcheck.marker("guard-required", case)}
                     for case, code in netcheck.CASES.items()},
        }

    def read(self, text=MODERN + ROW, strict=False):
        self.path.write_text(text)
        self.receipt.write_text(json.dumps(self.data))
        return netcheck.summary(self.path, strict)

    def test_false_claims(self):
        for case in ("original", "sibling"):
            self.assertFalse(self.read(HEADER + CASES[case])["ok"])
        self.assertFalse(self.read(HEADER + "| Class | Guard | Rung |\n| Audio | real | 4 |")["ok"])
        self.assertFalse(self.read(LEGACY + FIRST.replace("reset", ""))["ok"])
        self.assertFalse(self.read(HEADER.replace("gate", "manual") + CASES["fixed"])["ok"])

    def test_legacy_and_strict(self):
        for claim in ("yes", "green", "pending", "no", ""):
            log = LEGACY + FIRST.replace("yes", claim)
            self.assertTrue(self.read(log)["ok"])
            self.assertEqual(self.read(log)["verified"], 0)
            self.assertFalse(self.read(log, True)["ok"])

    def test_repeat_order_and_split_table(self):
        for rows in (FIRST + LAST, LAST + FIRST, FIRST + "\n" + LAST):
            result = self.read(LEGACY + rows)
            self.assertEqual(result["repeat_rate"], 1)
            self.assertEqual(len(result["open_classes"]), 1)
            self.assertTrue(result["recurrences"][0]["later"])
        self.assertIsNone(self.read(HEADER + CASES["fixed"])["repeat_rate"])
        self.assertEqual(self.read(LEGACY + FIRST * 2)["repeat_rate"], 0)
        self.assertFalse(self.read(LEGACY + FIRST + LAST.replace("stale-tracking", "Tracking"))["recurrences"])

    def test_review_needs_new_proof(self):
        prefix = LEGACY + FIRST.replace("Stale tracking", "Evidence") + "\n" + MODERN
        self.assertTrue(self.read(prefix + ROW)["open_classes"])
        reviewed = ROW.replace(" | |", " | narrower: guard missed a second table |")
        self.assertFalse(self.read(prefix + reviewed)["open_classes"])
        self.assertTrue(self.read(prefix + reviewed.replace("receipt: proof.json", "unverified: pending"))["open_classes"])

    def test_confirmed_rate_excludes_distinct_causes(self):
        older = dict(self.data, date="2026-12-01")
        (self.root / "old.json").write_text(json.dumps(older))
        prefix = MODERN + ROW.replace("12-28", "12-01").replace("proof.json", "old.json")
        current = ROW.replace(" | |", " | incomplete: alternate route missed |")
        self.assertEqual(self.read(prefix + current)["confirmed_repeat_rate"], 1)
        self.assertEqual(self.read(prefix + current.replace("incomplete", "distinct"))["confirmed_repeat_rate"], 0)
        self.assertIsNone(self.read(LEGACY + FIRST)["confirmed_repeat_rate"])

    def test_ignored_examples_and_negation(self):
        self.assertFalse(self.read("```markdown\n" + LEGACY + FIRST + "```")["ok"])
        self.assertFalse(self.read(LEGACY.replace("gate", "not in gate") + FIRST)["ok"])

    def test_receipt_is_data_only(self):
        with patch("subprocess.run", side_effect=AssertionError):
            self.assertTrue(self.read(strict=True)["ok"])
            self.assertFalse(self.read(MODERN + ROW.replace("Evidence", "Wrong"))["ok"])
            self.assertFalse(self.read(MODERN + ROW.replace(OUTCOME, "Different"))["ok"])
            self.assertFalse(self.read(MODERN + ROW.replace("proof.json", "../proof.json"))["ok"])
            self.assertFalse(self.read(MODERN + ROW.replace("receipt: proof.json", "yes"))["ok"])
            (self.root / "source").write_text("changed")
            self.assertFalse(self.read()["ok"])

    def test_all_stages_required(self):
        for case, run in list(self.data["runs"].items()):
            del self.data["runs"][case]
            self.assertFalse(self.read()["ok"])
            self.data["runs"][case] = run
            for key, invalid in (("exit", 2), ("marker", "driver error"), ("ms", -1)):
                with patch.dict(run, {key: invalid}):
                    self.assertFalse(self.read()["ok"])

    def test_fleet(self):
        self.read(LEGACY + FIRST + LAST)
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            self.assertEqual(netcheck.main(["--fleet", "--json", "--strict", str(self.root)]), 1)
        self.assertEqual(json.loads(output.getvalue())[0]["repeat_rate"], 1)

    def test_runner_and_skipped_gate(self):
        command = [sys.executable, "tests/guard.py"]
        args = ["guard-required", OUTCOME, command]
        rest = [["tests/guard.py"], 10, "Evidence", "2026-12-28"]
        receipt = prove.collect(*args, command, *rest)
        self.assertEqual(len(receipt["runs"]), 5)
        with self.assertRaisesRegex(ValueError, "gate"):
            prove.collect(*args, [sys.executable, "-c", "pass"], *rest)
        with self.assertRaisesRegex(ValueError, "original"):
            prove.collect("guard-required", OUTCOME, [sys.executable, "-c", "raise SystemExit(1)"], command, *rest)

    def test_contradictory_markers(self):
        command = [sys.executable, "-c", "print('FAIL guard-required original'); print('PASS guard-required original'); raise SystemExit(1)"]
        with self.assertRaisesRegex(ValueError, "original"):
            prove.collect("guard-required", OUTCOME, command, command, ["tests/guard.py"], 10, "Evidence", "2026-12-28")

    def test_generated_and_policy(self):
        sys.path.insert(0, str(ROOT / "tools"))
        import build
        for name, render in (("catalog", build.catalog), ("catch-map", build.catch_map)):
            self.assertEqual((build.REFS / (name + ".md")).read_text(), render())
        for item in build.DATA["techniques"]:
            if item["name"] in ("Mutation testing", "Fuzzing", "Model checking", "Property-based UI exploration"):
                self.assertEqual(item["tier"], "on-demand")
        template = (build.REFS / "net-template.md").read_text().split("```markdown")[1].split("```")[0]
        self.assertTrue(self.read(template)["ok"])

    def test_recon(self):
        self.read(LEGACY + FIRST + LAST)
        result = subprocess.run(["bash", str(ROOT / "skills/dragnet/scripts/recon.sh"), str(self.root)],
                                capture_output=True, text=True, check=True)
        self.assertIn("investigate stale-tracking", result.stdout)

    def test_field_scores(self):
        sys.path.insert(0, str(ROOT / "tools"))
        import benchmark
        data = {"gate_before_ms": 100, "gate_after_ms": 130, "findings": [
            {"id": "a", "verdict": "new", "at_ms": 25, "evidence": "replay"},
            {"id": "b", "verdict": "false-positive", "evidence": "control"},
        ]}
        self.assertEqual(benchmark.field_metrics(data), {
            "new_defects": 1, "false_positives": 1, "first_new_ms": 25, "gate_delta_ms": 30,
        })
        data["findings"].append(data["findings"][0])
        with self.assertRaises(ValueError):
            benchmark.field_metrics(data)
