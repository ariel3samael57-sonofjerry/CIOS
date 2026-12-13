#!/usr/bin/env python3
import subprocess, sys
def run_units():
    return subprocess.call([sys.executable, "-m", "pytest", "tests/unit/", "-q"])
if __name__ == "__main__":
    sys.exit(run_units())
