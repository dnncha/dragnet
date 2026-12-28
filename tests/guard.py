import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/dragnet/scripts"))
from netcheck import check

HEADER = """## Signals
| Tier | Signal | Runs |
|---|---|---|
| inner | test | gate |
## Escape log
"""
CASES = {
    "original": "| Class | Class guard | Rung |\n| Playback | | 4 |",
    "sibling": "| Class | Guard | Rung | Proved |\n| Audio | none yet | 1 | yes |",
    "fixed": "| Class | Guard | Rung | Proved |\n| Playback | pauseTest | 4 | pending |",
    "control": "| Class | Guard | Rung | Proved |\n| Dates | leapTest | 7 | red before, green after |",
}


def main():
    case = os.getenv("DRAGNET_CASE")
    for name in [case] if case else CASES:
        errors = check(HEADER + CASES[name]).problems
        if any("name the class and a concrete guard" not in p.message and "needs Class, Guard and Proved" not in p.message for p in errors):
            raise AssertionError((name, errors))
        if case:
            for problem in errors:
                print(f"NET.md:{problem.line}: {problem.message}")
            print(f"{'FAIL' if errors else 'PASS'} guard-required {case}")
            return int(bool(errors))
        if bool(errors) != (name in ("original", "sibling")):
            raise AssertionError((name, errors))
    print("PASS guard-required")
    return 0


if __name__ == "__main__":
    sys.exit(main())
