#!/usr/bin/env bash
# Runs the no-key mock. Add "ask" to type your own message and approve by hand.
cd "$(dirname "$0")" && python3 demo/viktor_mock.py "$@"
