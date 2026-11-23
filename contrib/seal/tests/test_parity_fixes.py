"""E3 unit tests for the parity fixes (bool printing, \\r escapes,
argv, memcpy, mod functions, array printing, process_wait race).

Run: ``python3 -m pytest contrib/seal/tests/test_parity_fixes.py``
"""
import contextlib
import io
import pathlib
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import sealc  # noqa: E402


def run_interp(src, argv=None):
    prog = sealc.Parser(sealc.Lexer(src).tokenize()).parse()
    sealc.check_program(prog)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        sealc.Interpreter(prog, argv=argv or []).run()
    return buf.getvalue()


def run_interp_resolved(src, argv=None):
    """Run the interpreter on src with `use` imports resolved (the
    mirror of compile_and_run). run_interp parses the raw string, so a
    `use "std::ffi";` line would never load the imported file."""
    with tempfile.TemporaryDirectory(prefix="seal_e3_") as td:
        src_path = pathlib.Path(td) / "prog.seal"
        src_path.write_text(src, encoding="utf-8")
        prog = sealc.load_and_resolve(src_path)
        sealc.check_program(prog)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            sealc.Interpreter(prog, argv=argv or []).run()
        return buf.getvalue()


def compile_and_run(src, argv=None, timeout=120):
    with tempfile.TemporaryDirectory(prefix="seal_e3_") as td:
        td = pathlib.Path(td)
        src_path = td / "prog.seal"
        src_path.write_text(src, encoding="utf-8")
        prog = sealc.load_and_resolve(src_path)
        sealc.check_program(prog)
        out = td / "prog"
        sealc.compile_to_native(prog, out)
        r = subprocess.run([str(out), *(argv or [])], capture_output=True,
                           text=True, timeout=timeout)
        assert r.returncode == 0, r.stderr
        return r.stdout


def gen(src):
    prog = sealc.Parser(sealc.Lexer(src).tokenize()).parse()
    sealc.check_program(prog)
    return sealc.generate_c(prog)


class BoolPrinting(unittest.TestCase):
    PROG = (
        "fn is_big(x: Int) -> Bool { return x > 10; }\n"
        "fn main() -> Unit {\n"
        "    print(1 == 1);\n"
        "    print(1 == 2);\n"
        "    print(path_exists(\"/tmp\"));\n"
        "    print(path_exists(\"/tmp/seal_no_such_xyz\"));\n"
        "    print(file_exists(\"/tmp\"));\n"
        "    let m = map_new();\n"
        "    map_set(m, \"k\", 1);\n"
        "    print(map_has(m, \"k\"));\n"
        "    print(map_has(m, \"zz\"));\n"
        "    print(str_contains(\"hello\", \"ell\"));\n"
        "    print(str_contains(\"hello\", \"zz\"));\n"
        "    print(is_big(42));\n"
        "    print(is_big(1));\n"
        "    let b = 2 > 1;\n"
        "    print(b);\n"
        "}\n"
    )
    EXPECTED = ("true\nfalse\ntrue\nfalse\ntrue\ntrue\nfalse\n"
                "true\nfalse\ntrue\nfalse\ntrue\n")

    def test_interp_prints_true_false(self):
        self.assertEqual(run_interp(self.PROG), self.EXPECTED)

    def test_native_prints_true_false(self):
        self.assertEqual(compile_and_run(self.PROG), self.EXPECTED)

    def test_unit_prints_parens(self):
        src = ("fn noop() -> Unit { return; }\n"
               "fn main() -> Unit { print(noop()); }\n")
        self.assertEqual(run_interp(src), "()\n")
        self.assertEqual(compile_and_run(src), "()\n")


class CrEscape(unittest.TestCase):
    def test_lexer_accepts_cr(self):
        toks = sealc.Lexer('fn main() -> Unit { print("a\\rb"); }').tokenize()
        strs = [t.value for t in toks if t.kind == "STRING"]
        self.assertEqual(strs, ["a\rb"])

    def test_cgen_escapes_cr(self):
        c = gen('fn main() -> Unit { print("a\\rb"); }')
        self.assertIn('"a\\rb"', c)
        self.assertNotIn("\\x0d", c)

    def test_cr_roundtrip_parity(self):
        # Byte-exact: subprocess text mode translates \r -> \n on read,
        # which would hide a real mismatch, so read the binary raw.
        src = 'fn main() -> Unit { print("a\\rb"); }'
        with tempfile.TemporaryDirectory(prefix="seal_e3_") as td:
            td = pathlib.Path(td)
            src_path = td / "prog.seal"
            src_path.write_text(src, encoding="utf-8")
            prog = sealc.load_and_resolve(src_path)
            sealc.check_program(prog)
            out = td / "prog"
            sealc.compile_to_native(prog, out)
            r = subprocess.run([str(out)], capture_output=True, timeout=60)
            self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(run_interp(src).encode(), r.stdout)
        self.assertEqual(r.stdout, b"a\rb\n")


class Argv(unittest.TestCase):
    def test_interp_argv_explicit(self):
        src = ("fn main() -> Unit { print(args_count()); print(args_get(0)); "
               "print(args_get(9)); }")
        self.assertEqual(run_interp(src, argv=["hello"]), "1\nhello\n\n")
        self.assertEqual(run_interp(src, argv=[]), "0\n\n\n")

    def test_cli_run_passes_args(self):
        r = subprocess.run(
            [sys.executable, str(ROOT / "sealc.py"), "run",
             str(ROOT / "examples/apps/cli_tool.seal"), "hello"],
            capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout, "hello from SEAL CLI\n")

    def test_cli_run_no_args_is_empty(self):
        r = subprocess.run(
            [sys.executable, str(ROOT / "sealc.py"), "run",
             str(ROOT / "examples/apps/cli_tool.seal")],
            capture_output=True, text=True, timeout=60)
        self.assertEqual(r.stdout, "usage: cli_tool <command>\n")


class MemcpyParity(unittest.TestCase):
    def test_memcpy_copies_elements_and_returns_n(self):
        src = ("fn main() -> Unit { let mut dst = [0, 0, 0]; "
               "let src = [7, 8, 9]; print(memcpy(dst, src, 3)); "
               "print(dst[0]); print(dst[2]); }")
        self.assertEqual(run_interp(src), "3\n7\n9\n")
        self.assertEqual(compile_and_run(src), "3\n7\n9\n")


class ModFunctionsNative(unittest.TestCase):
    def test_mod_pub_short_and_mangled_calls(self):
        src = ("mod math {\n"
               "    fn secret_double(x: Int) -> Int { return x * 2; }\n"
               "    pub fn square(x: Int) -> Int { return x * x; }\n"
               "}\n"
               "fn main() -> Unit {\n"
               "    print(math_square(6));\n"
               "    print(square(5));\n"
               "    print(math::square(4));\n"
               "    print(math_secret_double(3));\n"
               "}\n")
        self.assertEqual(run_interp(src), "36\n25\n16\n6\n")
        self.assertEqual(compile_and_run(src), "36\n25\n16\n6\n")

    def test_nested_fn_inside_module_fn(self):
        src = ("mod m {\n"
               "    pub fn outer() -> Int {\n"
               "        fn inner() -> Int { return 5; }\n"
               "        return inner();\n"
               "    }\n"
               "}\n"
               "fn main() -> Unit { print(m_outer()); }\n")
        self.assertEqual(compile_and_run(src), "5\n")

    def test_header_declares_module_exports(self):
        src = ("mod math { pub fn square(x: Int) -> Int { return x * x; } }\n"
               "fn main() -> Unit { print(1); }\n")
        prog = sealc.Parser(sealc.Lexer(src).tokenize()).parse()
        self.assertIn("math_square", sealc.generate_header(prog))


class ArrayPrintRaises(unittest.TestCase):
    def test_print_array_literal_raises(self):
        with self.assertRaisesRegex(sealc.SealError, "cannot print an array"):
            gen("fn main() -> Unit { print([1, 2]); }")

    def test_print_array_variable_raises(self):
        with self.assertRaisesRegex(sealc.SealError, "cannot print (an )?array"):
            gen("fn main() -> Unit { let xs = [1, 2]; print(xs); }")

    def test_print_array_call_raises(self):
        with self.assertRaisesRegex(sealc.SealError, "cannot print an array"):
            gen("fn get() -> Array { return [1, 2]; } "
                "fn main() -> Unit { print(get()); }")


class ProcessWaitRace(unittest.TestCase):
    def test_spawn_wait_loop(self):
        # The old code dropped the Popen object, so GC could reap the
        # child before process_wait ran (flaky ChildProcessError).
        src = ("fn main() -> Unit {\n"
               "    let mut i = 0;\n"
               "    while i < 10 {\n"
               "        let pid = process_spawn(\"true\");\n"
               "        let code = process_wait(pid);\n"
               "        print(code);\n"
               "        i = i + 1;\n"
               "    }\n"
               "}\n")
        self.assertEqual(run_interp(src), "0\n" * 10)


class MemcpyRuling(unittest.TestCase):
    """memcpy is a builtin (n ELEMENTS, returns n) in both backends;
    the raw libc byte-copy is libc_memcpy (std/ffi). Previously the C
    backend silently switched to raw libc memcpy when std/ffi was
    imported, while the interpreter always used element semantics —
    the same program printed 3,7,8,9 interpreted and a pointer plus
    7,0,0 natively."""

    FFI_PROG = (
        'use "std::ffi";\n'
        "fn main() -> Unit {\n"
        "    let mut dst = [0, 0, 0];\n"
        "    let src = [7, 8, 9];\n"
        "    print(memcpy(dst, src, 3));\n"
        "    print(dst[0]);\n"
        "    print(dst[1]);\n"
        "    print(dst[2]);\n"
        "}\n"
    )
    EXPECTED = "3\n7\n8\n9\n"

    def test_memcpy_with_ffi_import_interp(self):
        self.assertEqual(run_interp_resolved(self.FFI_PROG), self.EXPECTED)

    def test_memcpy_with_ffi_import_native(self):
        self.assertEqual(compile_and_run(self.FFI_PROG), self.EXPECTED)

    def test_extern_memcpy_declaration_rejected(self):
        src = ("extern fn memcpy(dst: *u8, src: *u8, n: usize) -> *u8;\n"
               "fn main() -> Unit { print(1); }\n")
        prog = sealc.Parser(sealc.Lexer(src).tokenize()).parse()
        with self.assertRaisesRegex(sealc.SealError, "builtin.*libc_memcpy"):
            sealc.check_program(prog)

    def test_user_fn_memcpy_declaration_rejected(self):
        src = ("fn memcpy(a: Int, b: Int, c: Int) -> Int { return 0; }\n"
               "fn main() -> Unit { print(1); }\n")
        prog = sealc.Parser(sealc.Lexer(src).tokenize()).parse()
        with self.assertRaisesRegex(sealc.SealError, "builtin.*libc_memcpy"):
            sealc.check_program(prog)

    def test_libc_memcpy_native_byte_semantics(self):
        src = (
            'use "std::ffi";\n'
            "fn main() -> Unit {\n"
            "    let dst = malloc(16);\n"
            "    let src = str_ptr(\"hello\");\n"
            "    let r = libc_memcpy(dst, src, 5);\n"
            "    print(r == dst);\n"
            "    print(*dst);\n"
            "    free(dst);\n"
            "    print(1);\n"
            "}\n"
        )
        # returns the dst pointer; copies BYTES (first byte 'h' == 104)
        self.assertEqual(compile_and_run(src), "true\n104\n1\n")

    def test_libc_memcpy_generates_raw_memcpy_call(self):
        src = ("extern fn libc_memcpy(dst: *u8, src: *u8, n: usize) -> *u8;\n"
               "extern fn malloc(n: usize) -> *u8;\n"
               "fn main() -> Unit {\n"
               "    let dst = malloc(16);\n"
               "    let src = str_ptr(\"hello\");\n"
               "    libc_memcpy(dst, src, 5);\n"
               "}\n")
        prog = sealc.Parser(sealc.Lexer(src).tokenize()).parse()
        sealc.check_program(prog)
        c = sealc.generate_c(prog)
        self.assertIn("memcpy(dst, src, 5LL)", c)
        self.assertNotIn("libc_memcpy", c)
        # extern names are C symbols: no _C_RESERVED mangling
        self.assertIn("malloc(16LL)", c)
        self.assertNotIn("seal_malloc", c)

    def test_malloc_free_externs_link_natively(self):
        src = (
            'use "std::ffi";\n'
            "fn main() -> Unit {\n"
            "    let p = malloc(16);\n"
            "    free(p);\n"
            "    print(1);\n"
            "}\n"
        )
        # malloc/free used to be mangled to seal_malloc/seal_free and
        # fail to link; extern names stay verbatim now.
        self.assertEqual(compile_and_run(src), "1\n")


class BoolLiterals(unittest.TestCase):
    """Bare true/false literals parse as expressions in every position.
    The lexer uppercases keyword kinds (TRUE/FALSE) but the parser
    checked lowercase ("true"/"false"), so they failed everywhere."""

    PROG = (
        "fn always_true() -> Bool { return true; }\n"
        "fn main() -> Unit {\n"
        "    print(true);\n"
        "    print(false);\n"
        "    let b = true;\n"
        "    print(b);\n"
        "    let c = false;\n"
        "    print(c);\n"
        "    if true { print(1); }\n"
        "    if false { print(2); } else { print(3); }\n"
        "    let mut n = 0;\n"
        "    while false { n = 1; }\n"
        "    print(n);\n"
        "    print(!true);\n"
        "    print(!false);\n"
        "    print(true && false);\n"
        "    print(true || false);\n"
        "    print(true == false);\n"
        "    print(always_true());\n"
        "    true;\n"
        "    false;\n"
        "    print(9);\n"
        "}\n"
    )
    EXPECTED = ("true\nfalse\ntrue\nfalse\n1\n3\n0\nfalse\ntrue\n"
                "false\ntrue\nfalse\ntrue\n9\n")

    def test_interp(self):
        self.assertEqual(run_interp(self.PROG), self.EXPECTED)

    def test_native(self):
        self.assertEqual(compile_and_run(self.PROG), self.EXPECTED)

    def test_parser_produces_bool_literals(self):
        prog = sealc.Parser(sealc.Lexer(
            "fn main() -> Unit { let a = true; let b = false; }"
        ).tokenize()).parse()
        stmts = prog.functions[0].body
        self.assertIs(stmts[0].expr.value, True)
        self.assertIs(stmts[1].expr.value, False)



if __name__ == "__main__":
    unittest.main()
