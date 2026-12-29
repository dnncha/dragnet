import json
import os
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GUIDE = "skills/dragnet/SKILL.md"
REPO = "https://github.com/dnncha/dragnet"
OLD = "https://notchbird.com/testing/"


def valid(readme, homepage):
    match = re.search(r"\[field guide\]\(([^)]+)\)", readme, re.I)
    return bool(match and match[1].removeprefix("./") == GUIDE
                and (ROOT / match[1]).is_file() and homepage.rstrip("/") == REPO)


def sources():
    readme = (ROOT / "README.md").read_text()
    plugin = json.loads((ROOT / ".claude-plugin/plugin.json").read_text())
    return readme, plugin["homepage"]


class Guide(unittest.TestCase):
    def test_published_links(self):
        readme, homepage = sources()
        self.assertTrue(valid(readme, homepage))
        self.assertFalse(valid(readme.replace(GUIDE, OLD), homepage))
        self.assertFalse(valid(readme, OLD))
        print("\nPASS guide-links", flush=True)


if __name__ == "__main__":
    case = os.environ["DRAGNET_CASE"]
    readme, homepage = sources()
    if case == "original":
        readme = readme.replace("](" + GUIDE + ")", "](" + OLD + ")")
    elif case == "sibling":
        homepage = OLD
    elif case == "control":
        readme = "[Field guide](./skills/dragnet/SKILL.md)"
        homepage = REPO + "/"
    ok = valid(readme, homepage)
    print("PASS" if ok else "FAIL", "guide-links", case)
    sys.exit(0 if ok else 1)
