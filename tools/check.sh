#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/.."
python3 -B tests/guard.py
python3 -B -m unittest discover -s tests
python3 -B skills/dragnet/scripts/netcheck.py NET.md
