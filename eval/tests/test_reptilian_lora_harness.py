"""Offline tests for eval/reptilian_lora_harness.py (no GPU, no network)."""
import json
import os
import stat
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import reptilian_lora_harness as h

GOOD = {
    "gen-hello": "```rep\nfn main() {\n    print(\"hello world\")\n}\nmain()\n```",
    "gen-fib": "fn fib(n) {\n  if n < 2 { n } else { fib(n - 1) + fib(n - 2) }\n}\nfn main() { print(fib(10)) }",
    "gen-struct": "struct Point { x: Int, y: Int }\nlet p = Point { x: 1, y: 2 }\nprint(p.x)",
    "gen-generic": "struct Box<T> { value: T }\nfn unwrap<T>(b: Box<T>) -> T { b.value }",
    "gen-agent": "agent Counter {\n  state = 0\n  on Inc(n) { state = state + n }\n}\nlet c = spawn Counter()\nc ! Inc(5)",
    "gen-closure": "let add1 = |x| x + 1\nprint(add1(41))",
    "qa-file-ext": "Reptilian files use the .rep extension.",
    "qa-run": "Use `rept run file.rep`.",
    "qa-check": "rept check",
    "qa-kernel": "rept kernel builds a bootable ELF.",
    "qa-send": "The ! operator, e.g. c ! Inc(5).",
    "qa-version": "v1.6.2",
}


class PromptSetTests(unittest.TestCase):
    def test_prompt_file_is_valid(self):
        prompts = h.load_prompts(h.DEFAULT_PROMPTS)
        self.assertGreaterEqual(len(prompts), 12)
        kinds = {p["kind"] for p in prompts}
        self.assertEqual(kinds, {"codegen", "qa"})

    def test_rejects_bad_prompt_files(self):
        bad = [
            '{"id": "a", "kind": "qa", "prompt": "x"}',                       # no expect_any
            '{"id": "a", "kind": "codegen", "prompt": "x"}',                  # no must_contain
            '{"id": "a", "kind": "other", "prompt": "x", "expect_any": ["y"]}',
            ('{"id": "a", "kind": "qa", "prompt": "x", "expect_any": ["y"]}\n'
             '{"id": "a", "kind": "qa", "prompt": "x", "expect_any": ["y"]}'),  # duplicate
        ]
        for text in bad:
            with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False) as f:
                f.write(text)
            try:
                with self.assertRaises(ValueError):
                    h.load_prompts(Path(f.name))
            finally:
                os.unlink(f.name)


class ScoringTests(unittest.TestCase):
    def setUp(self):
        self.prompts = {p["id"]: p for p in h.load_prompts(h.DEFAULT_PROMPTS)}

    def test_good_answers_all_pass(self):
        for pid, reply in GOOD.items():
            r = h.score(self.prompts[pid], reply)
            self.assertTrue(r["pass"], (pid, r["reasons"]))

    def test_python_answer_fails_codegen(self):
        r = h.score(self.prompts["gen-fib"], "def fib(n):\n    return n\nprint(fib(10))")
        self.assertFalse(r["pass"])
        self.assertTrue(any("fn fib" in x for x in r["reasons"]))
        self.assertTrue(any("forbidden" in x for x in r["reasons"]))

    def test_rust_println_is_rejected(self):
        r = h.score(self.prompts["gen-hello"], 'fn main() { println!("hello world"); }')
        self.assertFalse(r["pass"])

    def test_wrong_qa_and_empty_fail(self):
        self.assertFalse(h.score(self.prompts["qa-file-ext"], "They use .py files.")["pass"])
        self.assertFalse(h.score(self.prompts["qa-run"], "")["pass"])

    def test_extract_code_prefers_fence(self):
        self.assertEqual(h.extract_code("text\n```rep\nfn main() {}\n```\nmore"), "fn main() {}")
        self.assertEqual(h.extract_code("fn main() {}"), "fn main() {}")


@unittest.skipIf(os.name != "posix", "needs a POSIX shell for the fake rept")
class ReptCheckTests(unittest.TestCase):
    def _fake_rept(self, rc):
        d = tempfile.mkdtemp()
        p = Path(d) / "rept"
        p.write_text(f"#!/bin/sh\necho 'check: rc {rc}' >&2\nexit {rc}\n")
        p.chmod(p.stat().st_mode | stat.S_IEXEC)
        return str(p)

    def test_rept_check_failure_fails_codegen(self):
        prompts = {p["id"]: p for p in h.load_prompts(h.DEFAULT_PROMPTS)}
        r = h.score(prompts["gen-hello"], GOOD["gen-hello"], rept=self._fake_rept(1))
        self.assertFalse(r["pass"])
        self.assertIs(r["rept_check"], False)
        r = h.score(prompts["gen-hello"], GOOD["gen-hello"], rept=self._fake_rept(0))
        self.assertTrue(r["pass"])

    def test_no_rept_is_not_a_failure(self):
        self.assertEqual(h.rept_check("fn main() {}", None)[0], None)


class EndToEndTests(unittest.TestCase):
    def test_fixture_run_writes_report_and_markdown(self):
        with tempfile.TemporaryDirectory() as d:
            replies = dict(GOOD)
            replies["qa-version"] = "I don't know"
            fx = Path(d) / "fx.json"
            fx.write_text(json.dumps(replies))
            out, md = Path(d) / "r.json", Path(d) / "r.md"
            rc = h.main(["--backend", "fixture", "--fixture", str(fx), "--out", str(out),
                         "--md", str(md), "--rept", "", "--min-pass-rate", "0.9"])
            self.assertEqual(rc, 0)
            rep = json.loads(out.read_text())
            self.assertEqual((rep["passed"], rep["total"]), (11, 12))
            self.assertIn("FAIL `qa-version`", md.read_text())
            rc = h.main(["--backend", "fixture", "--fixture", str(fx), "--out", str(out),
                         "--rept", "", "--min-pass-rate", "1.0"])
            self.assertEqual(rc, 1)

    def test_report_never_contains_token(self):
        os.environ["HF_TOKEN"] = "hf_" + "x" * 30
        try:
            with tempfile.TemporaryDirectory() as d:
                fx = Path(d) / "fx.json"
                fx.write_text(json.dumps(GOOD))
                out, md = Path(d) / "r.json", Path(d) / "r.md"
                h.main(["--backend", "fixture", "--fixture", str(fx), "--out", str(out), "--md", str(md), "--rept", ""])
                self.assertNotIn("hf_xxx", out.read_text() + md.read_text())
        finally:
            del os.environ["HF_TOKEN"]


if __name__ == "__main__":
    unittest.main()
