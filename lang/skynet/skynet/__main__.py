"""Entry point for ``python -m skynet``."""

from __future__ import annotations

import sys

from skynet.cli import main

if __name__ == "__main__":
    sys.exit(main())
