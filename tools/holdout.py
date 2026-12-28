"""Run only on a reviewed throwaway challenge checkout."""
import argparse
import json
import sys
from pathlib import Path


def score(player, show_trial):
    findings = {}
    controls = {}
    tuner = player()
    controls["sustain"] = tuner.listen("E2", True) == "E2" and tuner.listen("E2", True) == "E2"
    findings["mute"] = tuner.listen(None, False) is None
    controls["next"] = tuner.listen("A2", True) == "A2"
    transport = player()
    pending = transport.prepare("A")
    transport.stop()
    transport.ready(pending)
    findings["cancel"] = not transport.playing and transport.phrase is None
    transport = player()
    old = transport.prepare("B")
    new = transport.prepare("C")
    transport.ready(old)
    sibling = not transport.playing
    transport.ready(new)
    controls["play"] = transport.playing and transport.phrase == "C"
    transport.ready(old)
    findings["supersede"] = sibling and transport.phrase == "C"
    findings["expired"] = not show_trial(True, True, False)
    controls["trial"] = show_trial(True, False, False) and not show_trial(False, False, False)
    controls["subscribed"] = not show_trial(True, False, True)
    return {"outcomes": findings, "controls": controls}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkout", type=Path)
    parser.add_argument("--baseline", action="store_true")
    args = parser.parse_args()
    sys.path.insert(0, str(args.checkout.resolve()))
    from player import Player
    from store import show_trial
    result = score(Player, show_trial)
    print(json.dumps(result, indent=2))
    if args.baseline:
        return int(any(result["outcomes"].values()) or not all(result["controls"].values()))
    return int(not all(result["outcomes"].values()) or not all(result["controls"].values()))


if __name__ == "__main__":
    sys.exit(main())
