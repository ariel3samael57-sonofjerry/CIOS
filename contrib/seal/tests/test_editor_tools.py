"""E5 tests: LSP diagnostics, AST linter, real formatter, VS Code files.

Run: ``python3 -m pytest contrib/seal/tests/test_editor_tools.py``
"""
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import seal_format  # noqa: E402
import seal_linter  # noqa: E402
from ast_nodes import SEAL_VERSION, SealError  # noqa: E402
from lsp import diagnose, handle_initialize  # noqa: E402


def findings(source, kind=None):
    out = seal_linter.lint_source(source)
    if kind:
        out = [f for f in out if f.kind == kind]
    return [(f.line, f.message) for f in out]


class LspDiagnose(unittest.TestCase):
    def test_clean_source_has_no_diagnostics(self):
        self.assertEqual(diagnose("fn main() -> Unit { print(1); }\n"), [])

    def test_parse_error_points_at_the_line(self):
        diags = diagnose("fn main() -> Unit {\n    print(1 +\n}\n")
        self.assertEqual(len(diags), 1)
        # Parser reports 3:1 (1-based); LSP is 0-based.
        self.assertEqual(diags[0]["range"]["start"]["line"], 2)
        self.assertEqual(diags[0]["severity"], 1)
        self.assertIn("expected expression", diags[0]["message"])

    def test_checker_error_points_at_the_identifier(self):
        diags = diagnose("fn main() -> Unit {\n    print(nosuchfn(1));\n}\n")
        self.assertEqual(len(diags), 1)
        self.assertEqual(diags[0]["range"]["start"]["line"], 1)
        self.assertIn("undefined function 'nosuchfn'", diags[0]["message"])
        self.assertIn("hint:", diags[0]["message"])

    def test_use_imports_resolve_from_disk(self):
        path = ROOT / "examples" / "multifile.seal"
        # Standalone text: util_double is undefined without its file.
        self.assertEqual(len(diagnose(path.read_text())), 1)
        # With the file path, `use` resolves and there is no diagnostic.
        self.assertEqual(diagnose(path.read_text(), path), [])

    def test_project_entry_diagnoses_clean(self):
        # pkg_app's main calls answer() from the pkg_lib dep (Seal.toml).
        path = ROOT / "examples" / "pkg_app" / "src" / "main.seal"
        self.assertEqual(diagnose(path.read_text(), path), [])

    def test_buffer_text_wins_over_disk_in_a_project(self):
        # Unsaved edits are what gets checked, not the on-disk copy.
        path = ROOT / "examples" / "pkg_app" / "src" / "main.seal"
        edited = path.read_text().replace("answer()", "nosuchfn()")
        diags = diagnose(edited, path)
        self.assertEqual(len(diags), 1)
        self.assertIn("undefined function 'nosuchfn'", diags[0]["message"])

    def test_initialize_advertises_version_and_formatting(self):
        result = handle_initialize({})
        self.assertEqual(result["serverInfo"]["version"], SEAL_VERSION)
        self.assertTrue(result["capabilities"]["documentFormattingProvider"])


class LspSession:
    """Minimal LSP client over a subprocess's stdio pipes."""

    def __init__(self, argv):
        self.proc = subprocess.Popen(
            argv, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.PIPE)
        self.next_id = 1

    def send(self, message):
        body = json.dumps(message).encode("utf-8")
        self.proc.stdin.write(
            b"Content-Length: " + str(len(body)).encode() + b"\r\n\r\n" + body)
        self.proc.stdin.flush()

    def request(self, method, params):
        rid = self.next_id
        self.next_id += 1
        self.send({"jsonrpc": "2.0", "id": rid, "method": method,
                   "params": params})
        return rid

    def notify(self, method, params):
        self.send({"jsonrpc": "2.0", "method": method, "params": params})

    def read_one(self):
        headers = {}
        while True:
            line = self.proc.stdout.readline()
            if not line:
                raise EOFError("lsp closed stdout")
            line = line.decode("utf-8")
            if line in ("\r\n", "\n"):
                break
            key, value = line.split(":", 1)
            headers[key.strip().lower()] = value.strip()
        length = int(headers["content-length"])
        body = self.proc.stdout.read(length)
        return json.loads(body.decode("utf-8"))

    def wait_for(self, predicate, tries=20):
        for _ in range(tries):
            msg = self.read_one()
            if predicate(msg):
                return msg
        raise AssertionError("expected LSP message never arrived")

    def close(self):
        self.proc.stdin.close()
        return self.proc.wait(timeout=30)


class LspStdio(unittest.TestCase):
    URI = "file:///tmp/seal_lsp_test.seal"

    def _session(self, argv):
        s = LspSession(argv)
        rid = s.request("initialize", {"capabilities": {}})
        resp = s.wait_for(lambda m: m.get("id") == rid)
        self.assertEqual(resp["result"]["serverInfo"]["version"], SEAL_VERSION)
        s.notify("initialized", {})
        return s

    def test_full_session_lsp_py(self):
        self._run_session([sys.executable, str(ROOT / "lsp.py")])

    def test_full_session_sealc_lsp(self):
        self._run_session([sys.executable, str(ROOT / "sealc.py"), "lsp"])

    def _run_session(self, argv):
        s = self._session(argv)
        broken = "fn main() -> Unit {\n    print(nosuchfn(1));\n}\n"
        s.notify("textDocument/didOpen", {
            "textDocument": {"uri": self.URI, "languageId": "seal",
                             "version": 1, "text": broken}})
        notif = s.wait_for(
            lambda m: m.get("method") == "textDocument/publishDiagnostics")
        self.assertEqual(len(notif["params"]["diagnostics"]), 1)
        fixed = "fn main() -> Unit {\n    print(1);\n}\n"
        s.notify("textDocument/didChange", {
            "textDocument": {"uri": self.URI, "version": 2},
            "contentChanges": [{"text": fixed}]})
        notif = s.wait_for(
            lambda m: m.get("method") == "textDocument/publishDiagnostics")
        self.assertEqual(notif["params"]["diagnostics"], [])
        # Formatting over LSP.
        messy = "fn main()->Unit{print(1);}\n"
        s.notify("textDocument/didChange", {
            "textDocument": {"uri": self.URI, "version": 3},
            "contentChanges": [{"text": messy}]})
        s.wait_for(lambda m: m.get("method") == "textDocument/publishDiagnostics")
        rid = s.request("textDocument/formatting", {
            "textDocument": {"uri": self.URI},
            "options": {"tabSize": 4, "insertSpaces": True}})
        resp = s.wait_for(lambda m: m.get("id") == rid)
        self.assertEqual(len(resp["result"]), 1)
        self.assertEqual(resp["result"][0]["newText"],
                         "fn main() -> Unit { print(1); }\n")
        # Clean shutdown: shutdown then exit -> exit code 0.
        rid = s.request("shutdown", None)
        s.wait_for(lambda m: m.get("id") == rid)
        s.notify("exit", None)
        self.assertEqual(s.close(), 0)


class Linter(unittest.TestCase):
    def test_parse_error_is_an_error_with_line(self):
        errs = findings("fn main() -> Unit {\n    print(1 +\n}\n", "error")
        self.assertEqual(len(errs), 1)
        self.assertEqual(errs[0][0], 3)

    def test_checker_error_is_an_error(self):
        errs = findings("fn main() -> Unit { print(nosuchfn(1)); }\n", "error")
        self.assertEqual(len(errs), 1)
        self.assertIn("undefined function", errs[0][1])

    def test_unused_let_warns_used_let_does_not(self):
        warns = findings("fn main() -> Unit { let u = 1; print(2); }\n",
                         "warning")
        self.assertTrue(any("unused variable 'u'" in m for _l, m in warns))
        self.assertEqual(
            findings("fn main() -> Unit { let u = 1; print(u); }\n", "warning"),
            [])

    def test_unused_param_warns(self):
        warns = findings("fn f(x: Int) -> Int { return 1; }\n"
                         "fn main() -> Unit { print(f(2)); }\n", "warning")
        self.assertTrue(any("unused parameter 'x'" in m for _l, m in warns))

    def test_unused_private_fn_warns(self):
        warns = findings("fn dead() -> Int { return 1; }\n"
                         "fn main() -> Unit { print(2); }\n", "warning")
        self.assertTrue(any("unused function 'dead'" in m for _l, m in warns))

    def test_pub_main_called_method_thread_and_funcref_not_flagged(self):
        src = ("pub fn api() -> Int { return 1; }\n"
               "fn helper() -> Int { return 2; }\n"
               "fn dist(p: Int) -> Int { return p; }\n"
               "fn bg() -> Unit { print(1); }\n"
               "fn val() -> Int { return 3; }\n"
               "struct P { x: Int }\n"
               "fn main() -> Unit {\n"
               "    print(helper());\n"
               "    let p = P { x: 1 };\n"
               "    print(p.dist());\n"
               "    let t = thread_spawn(bg);\n"
               "    thread_join(t);\n"
               "    let f = val;\n"
               "    print(f());\n"
               "}\n")
        warns = findings(src, "warning")
        self.assertEqual(warns, [])

    def test_empty_fn_and_unreachable_warn(self):
        warns = findings("fn empty() -> Unit { }\n"
                         "fn f() -> Int { return 1; print(2); return 3; }\n"
                         "fn main() -> Unit { print(f()); }\n", "warning")
        msgs = [m for _l, m in warns]
        self.assertTrue(any("empty body" in m for m in msgs))
        self.assertTrue(any("unreachable code after return" in m for m in msgs))

    def test_unused_match_binding_warns(self):
        src = ("fn main() -> Unit {\n"
               "    let r = try_read_to_string(\"/tmp/nope_xyz\");\n"
               "    match r {\n"
               "        Ok(data) => { print(1); }\n"
               "        Err(e) => { print(2); }\n"
               "    }\n"
               "}\n")
        warns = findings(src, "warning")
        self.assertTrue(any("unused match binding 'data'" in m for _l, m in warns))
        self.assertTrue(any("unused match binding 'e'" in m for _l, m in warns))

    def test_braces_in_strings_and_comments_do_not_confuse(self):
        # The old linter counted delimiters per line and flagged these.
        src = ("fn main() -> Unit {\n"
               "    print(\"{\");\n"
               "    print(\"}\");\n"
               "    // a } brace in a comment {\n"
               "}\n")
        self.assertEqual(findings(src, "error"), [])

    def test_style_warnings(self):
        src = "fn main() -> Unit { \n\tprint(1);\n}\n"
        warns = findings(src, "warning")
        msgs = [m for _l, m in warns]
        self.assertTrue(any("trailing whitespace" in m for m in msgs))
        self.assertTrue(any("tab character" in m for m in msgs))
        long_src = "fn main() -> Unit { print(\"" + "x" * 100 + "\"); }\n"
        self.assertTrue(any("line too long" in m for _l, m in
                            findings(long_src, "warning")))

    def test_repeated_bindings_get_successive_lines(self):
        found = seal_linter.lint_file(str(ROOT / "tests" / "test_io_result.seal"))
        msgs = [(f.line, f.message) for f in found if "unused match binding 'msg'" in f.message]
        self.assertEqual([ln for ln, _m in msgs], [10, 15])

    def test_no_errors_anywhere_in_corpus(self):
        files = sorted(ROOT.glob("examples/**/*.seal")) + \
            sorted(ROOT.glob("tests/*.seal"))
        for f in files:
            with self.subTest(file=str(f.relative_to(ROOT))):
                errs = [x for x in seal_linter.lint_file(str(f))
                        if x.kind == "error"]
                self.assertEqual(errs, [])

    def test_project_entries_lint_clean(self):
        # Project entries resolve names via Seal.toml (sources + deps),
        # not just `use` — the linter must not flag them.
        for rel in ("examples/pkg_app/src/main.seal",
                    "examples/pkg_priv/src/main.seal",
                    "examples/project/src/main.seal"):
            with self.subTest(file=rel):
                errs = [x for x in seal_linter.lint_file(str(ROOT / rel))
                        if x.kind == "error"]
                self.assertEqual(errs, [])

    def test_cli_exit_codes(self):
        with tempfile.TemporaryDirectory() as td:
            good = pathlib.Path(td) / "good.seal"
            good.write_text("fn main() -> Unit { print(1); }\n")
            bad = pathlib.Path(td) / "bad.seal"
            bad.write_text("fn main() -> Unit {\n    print(1 +\n}\n")
            r = subprocess.run([sys.executable, str(ROOT / "seal_linter.py"),
                                str(good)], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0)
            r = subprocess.run([sys.executable, str(ROOT / "seal_linter.py"),
                                str(bad)], capture_output=True, text=True)
            self.assertEqual(r.returncode, 1)
            self.assertIn("bad.seal:3: error:", r.stdout)
            r = subprocess.run([sys.executable, str(ROOT / "seal_linter.py")],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 2)


class Formatter(unittest.TestCase):
    CASES = [
        ("fn f(x:Int)->Int{return x+1;}\n",
         "fn f(x: Int) -> Int { return x + 1; }\n"),
        ("fn main()->Unit{let x=1+2*3;print(x);}\n",
         "fn main() -> Unit { let x = 1 + 2 * 3; print(x); }\n"),
        ("fn f()->Int{return(1);}\n",
         "fn f() -> Int { return (1); }\n"),
        ("fn main()->Unit{let t=(10,20);print(t.0);}\n",
         "fn main() -> Unit { let t = (10, 20); print(t.0); }\n"),
        # One-line input stays one line: the formatter never splits lines.
        ("fn main()->Unit{let x=1;if(x==1){print(1);}else{print(2);}}\n",
         "fn main() -> Unit { let x = 1; if (x == 1) { print(1); } else { print(2); }}\n"),
        ("fn main()->Unit{for i in 0..3{print(i);}}\n",
         "fn main() -> Unit { for i in 0..3 { print(i); }}\n"),
        ("fn main()->Unit{for x in[1,2]{print(x);}}\n",
         "fn main() -> Unit { for x in [1, 2] { print(x); }}\n"),
        # Multi-line input gets canonical indentation.
        ("fn main() -> Unit {\nlet x = 1;\nif (x == 1) {\nprint(1);\n} else {\nprint(2);\n}\n}\n",
         "fn main() -> Unit {\n    let x = 1;\n    if (x == 1) {\n        print(1);\n    } else {\n        print(2);\n    }\n}\n"),
        ("fn main()->Unit{let xs=[1,2];print(xs[0]);}\n",
         "fn main() -> Unit { let xs = [1, 2]; print(xs[0]); }\n"),
        ("fn f()->*u8{return 0;}\n",
         "fn f() -> *u8 { return 0; }\n"),
        ("fn main()->Unit{let mut v=42;let p=&v;print(*p);print(-5);}\n",
         "fn main() -> Unit { let mut v = 42; let p = &v; print(*p); print(-5); }\n"),
        ("fn main()->Unit{let x=1|(2<<3);print(x);}\n",
         "fn main() -> Unit { let x = 1 | (2 << 3); print(x); }\n"),
        ("fn main()->Unit{print(math::square(4));}\n",
         "fn main() -> Unit { print(math::square(4)); }\n"),
        ("fn main()->Unit{print(\"a\\tb\");}\n",
         "fn main() -> Unit { print(\"a\\tb\"); }\n"),
        ("fn main()->Unit{print(\"a\\\"b\");}\n",
         "fn main() -> Unit { print(\"a\\\"b\"); }\n"),
    ]

    def test_spacing_cases(self):
        for src, expected in self.CASES:
            with self.subTest(src=src):
                self.assertEqual(seal_format.format_seal_source(src), expected)

    def test_braces_in_strings_do_not_change_indent(self):
        src = ("fn main() -> Unit {\n"
               "    print(\"{\");\n"
               "    print(\"}\");\n"
               "    print(1);\n"
               "}\n")
        self.assertEqual(seal_format.format_seal_source(src), src)

    def test_braces_in_comments_do_not_change_indent(self):
        src = ("fn main() -> Unit {\n"
               "    // open { and close } in a comment\n"
               "    print(1);\n"
               "}\n")
        self.assertEqual(seal_format.format_seal_source(src), src)

    def test_comment_spacing_normalized(self):
        src = "fn main() -> Unit {\n    print(1);   // note\n}\n"
        self.assertEqual(seal_format.format_seal_source(src),
                         "fn main() -> Unit {\n    print(1);  // note\n}\n")

    def test_blank_lines_collapse_and_trailing_newline(self):
        src = "fn a() -> Unit { print(1); }\n\n\n\nfn main() -> Unit { print(2); }"
        self.assertEqual(
            seal_format.format_seal_source(src),
            "fn a() -> Unit { print(1); }\n\nfn main() -> Unit { print(2); }\n")

    def test_refuses_broken_code(self):
        with self.assertRaises(SealError):
            seal_format.format_seal_source("fn main() -> Unit { print(1 +\n}\n")

    def test_corpus_idempotent_and_check_preserving(self):
        import sealc

        def check_ok(text):
            try:
                prog = sealc.Parser(sealc.Lexer(text).tokenize()).parse()
                sealc.check_program(prog)
                return True
            except Exception:
                return False

        files = sorted(ROOT.glob("examples/**/*.seal")) + \
            sorted(ROOT.glob("tests/*.seal"))
        for f in files:
            with self.subTest(file=str(f.relative_to(ROOT))):
                src = f.read_text()
                out1 = seal_format.format_seal_source(src)
                self.assertEqual(seal_format.format_seal_source(out1), out1)
                self.assertEqual(check_ok(src), check_ok(out1))

    def test_sealc_fmt_check(self):
        import sealc

        src = "fn main()->Unit{print(1);}\n"
        self.assertEqual(sealc.format_seal_source(src),
                         seal_format.format_seal_source(src))
        with tempfile.TemporaryDirectory() as td:
            good = pathlib.Path(td) / "good.seal"
            good.write_text("fn main() -> Unit { print(1); }\n")
            messy = pathlib.Path(td) / "messy.seal"
            messy.write_text("fn main()->Unit{print(1);}\n")
            r = subprocess.run([sys.executable, str(ROOT / "sealc.py"), "fmt",
                                "--check", str(good)],
                               capture_output=True, text=True, timeout=60)
            self.assertEqual(r.returncode, 0)
            r = subprocess.run([sys.executable, str(ROOT / "sealc.py"), "fmt",
                                "--check", str(messy)],
                               capture_output=True, text=True, timeout=60)
            self.assertEqual(r.returncode, 1)
            r = subprocess.run([sys.executable, str(ROOT / "sealc.py"), "fmt",
                                str(messy)],
                               capture_output=True, text=True, timeout=60)
            self.assertEqual(r.returncode, 0)
            self.assertEqual(messy.read_text(),
                             "fn main() -> Unit { print(1); }\n")


class VsCodeFiles(unittest.TestCase):
    def test_package_version_matches_compiler(self):
        pkg = json.loads((ROOT / "editors" / "vscode-seal" / "package.json").read_text())
        self.assertEqual(pkg["version"], SEAL_VERSION)
        self.assertIn(SEAL_VERSION, pkg["description"])

    def test_language_configuration_exists_and_valid(self):
        path = ROOT / "editors" / "vscode-seal" / "language-configuration.json"
        self.assertTrue(path.is_file())
        cfg = json.loads(path.read_text())
        self.assertEqual(cfg["comments"]["lineComment"], "//")
        self.assertIn(["{", "}"], cfg["brackets"])
        self.assertIn("indentationRules", cfg)

    def test_lisp_formatter_is_gone(self):
        self.assertFalse((ROOT / "seal_format.seal").exists())
        self.assertTrue((ROOT / "seal_format.py").is_file())

    def test_extension_checks_on_save(self):
        js = (ROOT / "editors" / "vscode-seal" / "extension.js").read_text()
        self.assertIn("onDidSaveTextDocument", js)


if __name__ == "__main__":
    unittest.main()
