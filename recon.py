"""Recon module for lab-only network scanning.

Provides functionality to parse static ``.northwater.lab`` files which
contain pre‑generated network scan results.  The parser does **not**
perform any network I/O; it simply reads the file and returns a list of
host specifications.
"""

from __future__ import annotations

from pathlib import Path
from typing import List, Tuple

def parse_northwater_lab(file_path: str | Path) -> List[Tuple[str, int]]:
    """Parse a ``.northwater.lab`` file.

    The file is expected to contain one host per line in the form
    ``IP:PORT``. Blank lines and lines starting with ``#`` are ignored.

    Returns:
        A list of ``(ip, port)`` tuples.
    """
    path = Path(file_path)
    results: List[Tuple[str, int]] = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            try:
                ip, port_str = line.split(":")
                port = int(port_str)
                results.append((ip, port))
            except ValueError:
                # Skip malformed lines silently; in a real implementation we
                # might log or raise an error.
                continue
    return results

__all__ = ["parse_northwater_lab"]
