"""Pytest entry point for the X2 parity corpus.

Runs the parity runner end to end (regenerate, diff, compile, ABI
compare). Requires python3.11 (the Skynet package needs 3.10+),
solc 0.8.39, and cargo (for the Reptilian emitter). The first run
builds the rept-contract example, so it can take a few minutes.
"""

import subprocess
import sys
from pathlib import Path

RUNNER = Path(__file__).resolve().parents[1] / "run_parity.py"


def test_parity_runner_passes():
    proc = subprocess.run(
        [sys.executable, str(RUNNER)],
        capture_output=True, text=True, timeout=1800)
    print(proc.stdout)
    print(proc.stderr, file=sys.stderr)
    assert proc.returncode == 0, "parity runner failed (see output above)"
