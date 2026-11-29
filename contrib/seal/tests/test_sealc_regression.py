"""Regression harness for contrib/seal/sealc.py.

Restored from SEAL 0.10.0-0.50.0 ``tests/test_seal.py`` (dropped in 0.62.0,
when ``sealc.py test`` took over for ``tests/*.seal``). The original drove
the interpreter in-process; this version keeps those three checks and adds
a CLI check that a compile error prints ``sealc: error: ...`` instead of a
Python traceback.

Run: ``python3 -m pytest contrib/seal/tests/test_sealc_regression.py``
or ``python3 contrib/seal/tests/test_sealc_regression.py``.
"""
import contextlib
import os
import io
import pathlib
import subprocess
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import sealc  # noqa: E402


def run_file(rel: str) -> str:
    prog = sealc.load_and_resolve(ROOT / rel)
    sealc.check_program(prog)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        sealc.Interpreter(prog).run()
    return buf.getvalue().strip()


class SealcRegression(unittest.TestCase):
    def test_systems50(self):
        out = run_file("examples/systems50.seal")
        self.assertIn("42", out)
        self.assertIn("100", out)

    def test_multifile(self):
        # Needs `pub fn util_double` in examples/libutil.seal (3.x visibility rule).
        self.assertEqual(run_file("examples/multifile.seal"), "42")

    def test_export_flag(self):
        src = "export fn foo() -> Int { return 1; } fn main() -> Unit { print(foo()); }"
        p = sealc.Parser(sealc.Lexer(src).tokenize()).parse()
        self.assertTrue(any(f.exported for f in p.functions if f.name == "foo"))

    def test_regex_engine(self):
        out = run_file("examples/regex.seal")
        self.assertEqual(out.splitlines(), [
            "true", "true", "false", "true", "true", "false",
            "true", "true", "true", "true", "true", "true", "true",
            "true", "42", "dog", "", "42", "42",
            "abc", "ababc", "true", "true", "aa", "ab", "xyxyz", "false",
            "false",
        ])

    def test_regex_native_parity(self):
        # The compiled C backend must agree with the interpreter, and
        # compiling must succeed (it used to fail: seal_args_get emitted
        # `return ;` instead of `return "";` in generated C).
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            prog = os.path.join(td, "regex_prog")
            r = subprocess.run(
                [sys.executable, str(ROOT / "sealc.py"), "compile",
                 str(ROOT / "examples" / "regex.seal"), "-o", prog],
                capture_output=True, text=True, timeout=120)
            self.assertEqual(r.returncode, 0, r.stderr)
            r2 = subprocess.run([prog], capture_output=True, text=True, timeout=30)
            self.assertEqual(r2.returncode, 0, r2.stderr)
            self.assertEqual(r2.stdout.strip(), run_file("examples/regex.seal"))

    def test_cli_error_is_clean(self):
        # A SealError inside main() must print "sealc: error" and exit 1,
        # not die with UnboundLocalError on `sys` (3.5.0 bug: a local
        # `import json, sys, os` in the lsp branch shadowed the module).
        bad = ROOT / "tests" / "_tmp_bad.seal"
        bad.write_text("fn main() -> Unit { print(nope()); }\n")
        try:
            r = subprocess.run([sys.executable, str(ROOT / "sealc.py"), "run", str(bad)],
                               capture_output=True, text=True, timeout=30)
        finally:
            bad.unlink()
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertIn("sealc:", r.stderr)
        self.assertNotIn("UnboundLocalError", r.stderr)

    def test_seal_suite(self):
        r = subprocess.run([sys.executable, str(ROOT / "sealc.py"), "test"],
                           capture_output=True, text=True, timeout=300, cwd=ROOT)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
