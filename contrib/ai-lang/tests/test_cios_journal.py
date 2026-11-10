"""ai-lang calls the SEAL journal helper. The build manifest is not a journal."""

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


class AiLangJournalTest(unittest.TestCase):
    def test_binding_is_the_seal_helper(self) -> None:
        seal_path = (_ROOT.parent / "seal" / "cios_journal.py").resolve()
        self.assertEqual(Path(journal.format_line.__code__.co_filename).resolve(), seal_path)
        self.assertEqual(Path(journal.Journal.flush.__code__.co_filename).resolve(), seal_path)
        self.assertEqual(Path(journal.parse_records.__code__.co_filename).resolve(), seal_path)

    def test_note_infer_is_a_journal_line(self) -> None:
        seal = _seal()
        line = journal.note_infer("greet", "Greeting")
        self.assertEqual(line, seal.format_line(seal.INFO, "infer greet Greeting"))
        self.assertEqual(line, "INF infer greet Greeting\n")
        self.assertNotIn("ai_version", line)
        self.assertNotIn("{", line)
        self.assertTrue(journal.is_canonical(line))

    def test_ring_round_trip(self) -> None:
        ring = journal.Journal()
        ring.log(journal.INFO, "hello from ai-lang")
        ring.log(journal.WARN, "schema rejected")
        text = ring.flush()
        self.assertEqual(text, "INF hello from ai-lang\nWRN schema rejected\n")
        again = journal.Journal()
        self.assertEqual(again.load(text), 2)
        self.assertEqual(again.flush(), text)

    def test_manifest_is_not_a_journal(self) -> None:
        manifest = (
            '{"ai_version":"0.1.1","source":"hello.ai",'
            '"source_hash":"sha256:ab","infer_calls":[],"effects":["infer"]}\n'
        )
        self.assertFalse(journal.is_canonical(manifest))
        ring = journal.Journal()
        ring.load(manifest)
        flushed = ring.flush()
        self.assertNotEqual(flushed, manifest)
        self.assertTrue(flushed.startswith("INF "))
        self.assertNotIn("ai_version", journal.note_infer("greet", "Greeting"))

    def test_long_infer_note_clips_to_79(self) -> None:
        line = journal.note_infer("f" * 40, "S" * 40)
        message = line.split(" ", 1)[1].rstrip("\n")
        self.assertEqual(len(message), journal.JRN_MSG_MAX)
        self.assertTrue(line.startswith("INF infer "))
        self.assertTrue(journal.is_canonical(line))


if __name__ == "__main__":
    unittest.main()
