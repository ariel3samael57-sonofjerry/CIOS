"""Reptilian calls the SEAL journal helper. It does not log via rept-wire."""

from __future__ import annotations

import importlib.util
import sys
import unittest
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(_ROOT))

import cios_journal as journal


def _seal():
    path = _ROOT.parent / "seal" / "cios_journal.py"
    spec = importlib.util.spec_from_file_location("cios_journal_seal_test", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class ReptilianJournalTest(unittest.TestCase):
    def test_binding_is_the_seal_helper(self) -> None:
        seal_path = (_ROOT.parent / "seal" / "cios_journal.py").resolve()
        self.assertEqual(Path(journal.format_line.__code__.co_filename).resolve(), seal_path)
        self.assertEqual(Path(journal.Journal.flush.__code__.co_filename).resolve(), seal_path)
        self.assertEqual(Path(journal.parse_records.__code__.co_filename).resolve(), seal_path)

    def test_runtime_log_matches_seal_flush(self) -> None:
        seal = _seal()
        line = journal.runtime_log(journal.WARN, "serial timeout")
        self.assertEqual(line, seal.format_line(seal.WARN, "serial timeout"))
        self.assertEqual(line, "WRN serial timeout\n")
        self.assertNotIn("{", line)
        self.assertTrue(journal.is_canonical(line))

    def test_ring_round_trip(self) -> None:
        ring = journal.Journal()
        ring.log(journal.INFO, "hello from reptilian")
        ring.log(journal.ERR, "elf load")
        text = ring.flush()
        self.assertEqual(text, "INF hello from reptilian\nERR elf load\n")
        again = journal.Journal()
        self.assertEqual(again.load(text), 2)
        self.assertEqual(again.flush(), text)
        self.assertEqual(again.get(0), (journal.ERR, "elf load"))

    def test_wire_frame_is_not_a_journal(self) -> None:
        frame = '{"kind":"Invoke","agent_id":1,"msg":"ping","args":[],"reply":true}\n'
        self.assertFalse(journal.is_canonical(frame))
        ring = journal.Journal()
        ring.load(frame)
        flushed = ring.flush()
        self.assertNotEqual(flushed, frame)
        self.assertTrue(flushed.startswith("INF "))
        self.assertNotIn('"kind"', journal.runtime_log(journal.INFO, "spawn counter"))

    def test_clip_matches_kernel_limit(self) -> None:
        line = journal.runtime_log(journal.DBG, "m" * 120)
        message = line.split(" ", 1)[1]
        self.assertEqual(len(message.rstrip("\n")), journal.JRN_MSG_MAX)
        self.assertTrue(line.startswith("DBG "))


if __name__ == "__main__":
    unittest.main()
