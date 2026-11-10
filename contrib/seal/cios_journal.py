"""CIOS 0.99.0 journal text.

Emits and parses the persisted telemetry log from
``docs/contracts/telemetry-log.md`` and ``kernel/journal.c``.

A stored line is ``TAG message\\n``. ``TAG`` is ``INF``, ``WRN``, ``ERR``,
or ``DBG``. The message is at most 79 characters (``JRN_LINE - 1``). The
file is oldest-first. ``journal_load`` keeps at most 2047 bytes, treats a
line as tagged only when the fourth byte is a space, and takes the level
from the first byte (``W``, ``E``, ``D``, otherwise info). This module
does not add timestamps, pids, sequence numbers, or another framing.
"""

from __future__ import annotations

INFO = 0
WARN = 1
ERR = 2
DBG = 3

JRN_MAX = 64
JRN_MSG_MAX = 79
LOAD_MAX = 2047

_TAGS = {
    WARN: "WRN",
    ERR: "ERR",
    DBG: "DBG",
}


def clip_message(message: str) -> str:
    """Match ``journal_log``: stop at the first NUL, then keep 79 chars."""
    if "\0" in message:
        message = message.split("\0", 1)[0]
    return message[:JRN_MSG_MAX]


def tag_for(level: int) -> str:
    return _TAGS.get(level, "INF")


def format_line(level: int, message: str) -> str:
    """One flushed line, including the trailing newline."""
    return f"{tag_for(level)} {clip_message(message)}\n"


class Journal:
    """In-memory ring with the same order rules as ``kernel/journal.c``."""

    def __init__(self) -> None:
        self._lines = [""] * JRN_MAX
        self._levels = [INFO] * JRN_MAX
        self._head = 0
        self._total = 0

    def count(self) -> int:
        return self._total

    def log(self, level: int, message: str | None) -> None:
        if message is None:
            return
        self._lines[self._head] = clip_message(message)
        self._levels[self._head] = level
        self._head = (self._head + 1) % JRN_MAX
        if self._total < JRN_MAX:
            self._total += 1

    def get(self, index: int) -> tuple[int, str]:
        """Return ``(level, message)``. Index 0 is the newest entry."""
        if index < 0 or index >= self._total:
            raise IndexError(index)
        pos = self._head - 1 - index
        while pos < 0:
            pos += JRN_MAX
        return self._levels[pos], self._lines[pos]

    def flush(self) -> str:
        """Oldest-first text, the blob ``journal_flush`` writes."""
        parts: list[str] = []
        for index in range(self._total - 1, -1, -1):
            level, message = self.get(index)
            parts.append(format_line(level, message))
        return "".join(parts)

    def load(self, blob: str | bytes) -> int:
        """Append records the way ``journal_load`` parses a file. Returns how many were kept."""
        added = 0
        for level, message in parse_records(blob):
            self.log(level, message)
            added += 1
        return added


def _prefix(blob: str | bytes) -> bytes:
    if isinstance(blob, str):
        raw = blob.encode("utf-8")
    elif isinstance(blob, (bytes, bytearray)):
        raw = bytes(blob)
    else:
        raise TypeError("journal blob must be str or bytes")
    return raw[:LOAD_MAX]


def parse_records(blob: str | bytes) -> list[tuple[int, str]]:
    """Records ``journal_load`` would append, oldest first.

    An empty message after a tag is dropped, matching the ``j > 0`` check.
    Bytes past 2047 are ignored. Lines whose fourth byte is not a space are
    kept as info with the raw text.
    """
    data = _prefix(blob)
    n = len(data)
    i = 0
    records: list[tuple[int, str]] = []
    while i < n:
        while i < n and data[i] in (10, 13):
            i += 1
        if i >= n:
            break
        level = INFO
        if i + 3 < n and data[i + 3] == 32:
            first = data[i]
            if first == ord("W"):
                level = WARN
            elif first == ord("E"):
                level = ERR
            elif first == ord("D"):
                level = DBG
            i += 4
        start = i
        while i < n and data[i] not in (10, 13) and (i - start) < JRN_MSG_MAX:
            i += 1
        chunk = data[start:i]
        if chunk:
            records.append((level, chunk.decode("utf-8", "replace")))
        if i < n and data[i] in (10, 13):
            i += 1
    return records


def is_canonical(blob: str | bytes) -> bool:
    """True when ``blob`` is exactly a ``flush`` of the records the loader keeps.

    The comparison uses the 2047-byte prefix ``journal_load`` would read.
    ``INF \\n`` is not canonical: the loader drops the empty message, so a
    fresh flush of that load is empty.
    """
    prefix = _prefix(blob)
    journal = Journal()
    journal.load(prefix)
    return journal.flush().encode("utf-8") == prefix
