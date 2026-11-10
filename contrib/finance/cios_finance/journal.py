"""CIOS journal binding for the financial arm.

Every record is the kernel's journal text: ``TAG message\\n`` where TAG is
``INF``, ``WRN``, ``ERR`` or ``DBG`` and the message is at most 79
characters. The implementation is ``contrib/seal/cios_journal.py``; this
module loads it the same way ``contrib/reptilian/cios_journal.py`` does.
When the package runs outside the CIOS tree (for example a standalone
checkout), a byte-identical fallback of ``format_line`` is used.

Finance messages start with a short subsystem word so they stay readable in
the 79-character budget, e.g. ``fin paper buy XBT/USD 0.020``.
No timestamps, pids or JSON are added; that is the contract.
"""

from __future__ import annotations

import importlib.util
import os
from pathlib import Path

_SEAL_PATH = Path(__file__).resolve().parents[2] / "seal" / "cios_journal.py"

if _SEAL_PATH.is_file():
    _spec = importlib.util.spec_from_file_location("cios_journal_seal", _SEAL_PATH)
    if _spec is None or _spec.loader is None:
        raise ImportError(f"cannot load {_SEAL_PATH}")
    _seal = importlib.util.module_from_spec(_spec)
    _spec.loader.exec_module(_seal)
    INFO, WARN, ERR, DBG = _seal.INFO, _seal.WARN, _seal.ERR, _seal.DBG
    JRN_MSG_MAX = _seal.JRN_MSG_MAX
    format_line = _seal.format_line
    SOURCE = "contrib/seal/cios_journal.py"
else:  # standalone fallback, same rules as kernel/journal.c
    INFO, WARN, ERR, DBG = 0, 1, 2, 3
    JRN_MSG_MAX = 79
    _TAGS = {WARN: "WRN", ERR: "ERR", DBG: "DBG"}

    def format_line(level: int, message: str) -> str:
        if "\0" in message:
            message = message.split("\0", 1)[0]
        return f"{_TAGS.get(level, 'INF')} {message[:JRN_MSG_MAX]}\n"

    SOURCE = "fallback"


class FinanceJournal:
    """Append-only journal sink. ``path=None`` keeps lines in memory only."""

    def __init__(self, path: str | os.PathLike | None = None, prefix: str = "fin"):
        self.path = Path(path) if path else None
        self.prefix = prefix
        self.lines: list[str] = []

    def log(self, level: int, message: str) -> str:
        line = format_line(level, f"{self.prefix} {message}" if self.prefix else message)
        self.lines.append(line)
        if self.path is not None:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with self.path.open("a", encoding="utf-8") as fh:
                fh.write(line)
        return line

    def info(self, message: str) -> str:
        return self.log(INFO, message)

    def warn(self, message: str) -> str:
        return self.log(WARN, message)

    def error(self, message: str) -> str:
        return self.log(ERR, message)

    def debug(self, message: str) -> str:
        return self.log(DBG, message)
