#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/.."
if [ "${1:-}" = "--static" ]; then
  exec python3 -B skills/dragnet/scripts/netcheck.py --strict NET.md
fi
python3 -B tests/guard.py
python3 -B -m unittest discover -s tests
python3 -B skills/dragnet/scripts/netcheck.py --strict NET.md
