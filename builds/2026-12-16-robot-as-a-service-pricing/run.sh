#!/usr/bin/env bash
# Prints the full comparison, then runs the tests. Needs only Python 3 (Node is optional, for one extra check).
# No key, no network. Browser version: open demo/index.html.
set -e
cd "$(dirname "$0")"
python3 demo/model.py
echo
echo "--- tests ---"
python3 tests/test_model.py 2>&1 | tail -4
python3 tests/test_parity.py
