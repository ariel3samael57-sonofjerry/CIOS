"""Make the contrib/ tree importable for SEAL tests (seal.* package)."""

import sys
from pathlib import Path

CONTRIB = str(Path(__file__).resolve().parents[2])
if CONTRIB not in sys.path:
    sys.path.insert(0, CONTRIB)
