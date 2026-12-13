#!/usr/bin/env bash
# Runs both demos. Needs Python 3 only, no key.
set -e
cd "$(dirname "$0")/demo"
for site in ready-cafe plain-shop; do python3 readiness.py "sites/$site"; done
echo "=== Pay-per-request mock (HTTP 402) ==="
python3 pay402.py
