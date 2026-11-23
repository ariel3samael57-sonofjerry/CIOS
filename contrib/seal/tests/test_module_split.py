"""E2 regression tests: the sealc.py split into modules.

Guards the split: each stage module imports standalone, the thin
sealc.py CLI re-exports the public API (so `import sealc;
sealc.Lexer` keeps working), and the full pipeline works without
going through sealc at all.

Run: ``python3 -m pytest contrib/seal/tests/test_module_split.py``
"""
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import ast_nodes  # noqa: E402
import cgen  # noqa: E402
import interp  # noqa: E402
import lexer  # noqa: E402
import parser  # noqa: E402
import sealc  # noqa: E402

HELLO = "fn main() -> Unit { print(1 + 2); }"


class SplitImports(unittest.TestCase):
    def test_modules_import_standalone(self):
        self.assertTrue(hasattr(ast_nodes, "SealError"))
        self.assertTrue(hasattr(ast_nodes, "Program"))
        self.assertTrue(hasattr(ast_nodes, "SEAL_VERSION"))
        self.assertTrue(hasattr(lexer, "Lexer"))
        self.assertTrue(hasattr(lexer, "Token"))
        self.assertTrue(hasattr(parser, "Parser"))
        self.assertTrue(hasattr(interp, "Interpreter"))
        self.assertTrue(hasattr(interp, "check_program"))
        self.assertTrue(hasattr(cgen, "CGenerator"))
        self.assertTrue(hasattr(cgen, "generate_c"))
        self.assertTrue(hasattr(cgen, "compile_to_native"))

    def test_pipeline_without_sealc(self):
        # Lex -> parse -> check -> interpret + generate C, using only the
        # split modules (proves the stages are decoupled from the CLI).
        toks = lexer.Lexer(HELLO).tokenize()
        prog = parser.Parser(toks).parse()
        interp.check_program(prog)
        c = cgen.generate_c(prog)
        self.assertIn("seal_print_int", c)
        self.assertIn("(1LL + 2LL)", c)  # no constant folding

    def test_sealc_reexports_public_api(self):
        for name in ("Lexer", "Token", "Parser", "Interpreter",
                     "CGenerator", "SealError", "VERSION", "SEAL_VERSION",
                     "check_program", "generate_c", "generate_header",
                     "compile_to_native", "find_c_compiler",
                     "load_and_resolve", "load_source", "merge_programs",
                     "run_tests", "main"):
            with self.subTest(name=name):
                self.assertTrue(hasattr(sealc, name), f"sealc.{name} missing")
        for node in ("Program", "Function", "Let", "Binary", "Call",
                     "Match", "StructDef", "EnumDef"):
            with self.subTest(node=node):
                self.assertTrue(hasattr(sealc, node), f"sealc.{node} missing")

    def test_sealc_stays_thin(self):
        lines = (ROOT / "sealc.py").read_text().splitlines()
        self.assertLess(len(lines), 1000,
                        f"sealc.py grew back to {len(lines)} lines")

    def test_no_module_reimports_sealc(self):
        # The stages must not depend on the CLI (that would be a cycle).
        for mod in ("ast_nodes.py", "lexer.py", "parser.py",
                    "interp.py", "cgen.py"):
            text = (ROOT / mod).read_text()
            with self.subTest(module=mod):
                self.assertNotIn("import sealc", text)
                self.assertNotIn("from sealc", text)


if __name__ == "__main__":
    unittest.main()
