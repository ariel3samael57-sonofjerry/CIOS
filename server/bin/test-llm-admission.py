#!/usr/bin/env python3
"""Tests for cios-llm-admission decide() (#17275). Fails if the
admission script is absent (pre-fix state) or rules regress."""
import importlib.util
import sys
from importlib.machinery import SourceFileLoader

spec = importlib.util.spec_from_file_location(
    "admission", "/root/cios/bin/cios-llm-admission",
    loader=SourceFileLoader("admission", "/root/cios/bin/cios-llm-admission"))
assert spec and spec.loader, "cios-llm-admission missing"
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
d = mod.decide

# Incident replay: Mellum resident 3892MB + 7B est 5785MB, avail
# 3656MB, swap 2045/2047MB -> shed on all three rules.
r = d(3892, 5785, 3656, 2045, 2047)
assert len(r) == 3, r
# Mellum resident + 3B est 3328MB, plentiful avail, no swap:
# budget rule alone sheds (7220 > 6144) - one large model at a time.
r = d(3892, 3328, 9000, 0, 2047)
assert len(r) == 1 and "budget" in r[0], r
# No resident model, 7B alone, healthy host -> admit.
assert d(0, 5785, 9000, 100, 2047) == []
# No resident, 3B alone, healthy -> admit.
assert d(0, 3328, 6000, 0, 2047) == []
# Cold swap >50% but RAM plentiful -> admit (swap occupancy alone
# is not pressure; 2026-12-01 lesson).
assert d(0, 3328, 8000, 1800, 2047) == []
# Swap >50% and avail tight vs estimate -> shed.
r = d(0, 3328, 5000, 1800, 2047)
assert any("swap" in x for x in r), r
# MemAvailable below estimate+headroom, no swap, no resident -> shed.
r = d(0, 5785, 6000, 0, 2047)
assert len(r) == 1 and "MemAvailable" in r[0], r
# Boundary: resident+est exactly at budget admits (rule is >).
assert d(6144 - 3328, 3328, 9000, 0, 2047) == []
# Estimate: 7B file 4.4GiB + 1280MiB overhead lands near observed RSS.
est = mod.estimate_mb("/root/cios/models/qwen2.5-coder-7b-instruct-q4_k_m.gguf")
assert 5500 < est < 6100, est
print("test-llm-admission: all 9 checks passed")
