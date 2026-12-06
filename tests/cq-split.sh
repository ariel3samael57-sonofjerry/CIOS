#!/bin/sh
# Host test: cq split/rollup of code parents (server/queue/cq.py, job #2504).
set -eu
cd "$(dirname "$0")/.."
python3 server/queue/tests/test_cq_split.py
