#!/bin/sh
# Host test: paper-only drawdown circuit breaker (krakenbot/paper_drawdown.py).
set -eu
cd "$(dirname "$0")/.."
python3 krakenbot/tests/test_drawdown_circuit_breaker.py
