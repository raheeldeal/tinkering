#!/usr/bin/env bash
# Runs the tests, then prints the model output. Needs Python 3. Node is optional (checks the web page maths).
set -e
cd "$(dirname "$0")"
command -v python3 >/dev/null || { echo "Python 3 is required. Install it from python.org and run again."; exit 1; }
python3 tests/test_model.py
if command -v node >/dev/null; then node tests/check_js.js; else echo "(node not found, skipping the web page maths check)"; fi
echo
python3 demo/model.py
echo
echo "Web version: open demo/index.html in a browser. No server and no key needed."
