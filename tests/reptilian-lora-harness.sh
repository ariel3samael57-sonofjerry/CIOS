#!/bin/sh
# Host test: Reptilian LoRA eval harness, offline (fixture backend, no GPU/network).
set -eu
cd "$(dirname "$0")/.."
python3 eval/tests/test_reptilian_lora_harness.py
