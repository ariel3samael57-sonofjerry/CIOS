"""Reptilian host binding for the CIOS journal.

Lines are the text ``kernel/journal.c`` writes. The implementation is
``contrib/seal/cios_journal.py``. This module does not emit the
``rept-wire`` JSON frame.
"""

from __future__ import annotations

import importlib.util
from pathlib import Path

_SEAL_PATH = Path(__file__).resolve().parents[1] / "seal" / "cios_journal.py"
_spec = importlib.util.spec_from_file_location("cios_journal_seal", _SEAL_PATH)
if _spec is None or _spec.loader is None:
    raise ImportError(f"cannot load {_SEAL_PATH}")
_seal = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_seal)

INFO = _seal.INFO
WARN = _seal.WARN
ERR = _seal.ERR
DBG = _seal.DBG
JRN_MAX = _seal.JRN_MAX
JRN_MSG_MAX = _seal.JRN_MSG_MAX
LOAD_MAX = _seal.LOAD_MAX

Journal = _seal.Journal
clip_message = _seal.clip_message
tag_for = _seal.tag_for
format_line = _seal.format_line
parse_records = _seal.parse_records
is_canonical = _seal.is_canonical


def runtime_log(level: int, message: str) -> str:
    """One journal line a Reptilian host tool can append."""
    return format_line(level, message)
