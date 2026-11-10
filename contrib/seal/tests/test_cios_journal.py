"""SEAL host hook for the CIOS journal text format."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import cios_journal as journal


class JournalFormatTest(unittest.TestCase):
    def test_flush_tags_and_order(self) -> None:
        ring = journal.Journal()
        ring.log(journal.INFO, "agent tick")
        ring.log(journal.WARN, "low memory")
        ring.log(journal.ERR, "disk")
        ring.log(journal.DBG, "learn update")
        text = ring.flush()
        self.assertEqual(
            text,
            "INF agent tick\nWRN low memory\nERR disk\nDBG learn update\n",
        )
        self.assertTrue(journal.is_canonical(text))
        self.assertEqual(ring.get(0), (journal.DBG, "learn update"))
        self.assertEqual(ring.get(3), (journal.INFO, "agent tick"))

    def test_unknown_level_flushes_as_info(self) -> None:
        ring = journal.Journal()
        ring.log(9, "other")
        self.assertEqual(ring.flush(), "INF other\n")

    def test_truncates_at_79_and_stops_at_nul(self) -> None:
        ring = journal.Journal()
        ring.log(journal.INFO, "x" * 90)
        ring.log(journal.WARN, "ab\0cdef")
        text = ring.flush()
        self.assertEqual(text, "INF " + ("x" * 79) + "\nWRN ab\n")
        self.assertTrue(journal.is_canonical(text))

    def test_empty_message_is_stored_but_not_reloaded(self) -> None:
        ring = journal.Journal()
        ring.log(journal.INFO, "")
        ring.log(journal.INFO, None)
        self.assertEqual(ring.count(), 1)
        self.assertEqual(ring.flush(), "INF \n")
        self.assertEqual(journal.parse_records("INF \n"), [])
        self.assertFalse(journal.is_canonical("INF \n"))

    def test_loader_rules(self) -> None:
        blob = "WRN hi\nERR no\nplain\nINF\nDBG yes\r\ninf kept\n"
        records = journal.parse_records(blob)
        self.assertEqual(
            records,
            [
                (journal.WARN, "hi"),
                (journal.ERR, "no"),
                (journal.INFO, "plain"),
                (journal.INFO, "INF"),
                (journal.DBG, "yes"),
                (journal.INFO, "kept"),
            ],
        )
        ring = journal.Journal()
        self.assertEqual(ring.load(blob), 6)
        self.assertEqual(ring.get(0)[1], "kept")

    def test_load_appends_and_keeps_64(self) -> None:
        ring = journal.Journal()
        ring.log(journal.INFO, "first")
        ring.load("INF second\n")
        self.assertEqual(ring.count(), 2)
        self.assertEqual(ring.get(0), (journal.INFO, "second"))
        for i in range(70):
            ring.log(journal.INFO, f"m{i}")
        self.assertEqual(ring.count(), journal.JRN_MAX)
        self.assertEqual(ring.get(0), (journal.INFO, "m69"))
        flushed = ring.flush().splitlines()
        self.assertEqual(len(flushed), journal.JRN_MAX)
        self.assertEqual(flushed[0], "INF m6")
        self.assertEqual(flushed[-1], "INF m69")

    def test_load_stops_at_2047_bytes(self) -> None:
        blob = b"INF a\n" * 341 + b"XINF z\n"
        self.assertGreater(len(blob), journal.LOAD_MAX)
        records = journal.parse_records(blob)
        messages = [message for _, message in records]
        self.assertEqual(messages.count("a"), 341)
        self.assertEqual(messages[-1], "X")
        self.assertNotIn("z", messages)
        self.assertNotIn("INF z", messages)

    def test_round_trip_matches_prefix_only(self) -> None:
        ring = journal.Journal()
        ring.log(journal.ERR, "diskfs")
        text = ring.flush()
        again = journal.Journal()
        again.load(text)
        self.assertEqual(again.flush(), text)
        self.assertNotIn("pid", text)
        self.assertNotIn("{", text)


if __name__ == "__main__":
    unittest.main()
