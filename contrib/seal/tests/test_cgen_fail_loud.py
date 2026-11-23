"""E1 regression tests: the C backend must fail loudly on unsupported
constructs instead of silently emitting wrong code.

Covers: for over a named array / call result, len() of a named array
(both in expressions and in print), ranges used as values, match arms on
non-Result variants, enum construction/values, plus the positive cases
that must keep working (range/array-literal for, literal len, string
concat of variables, nested fns in unsafe/match arms, size_of of a
struct variable, printing a String parameter).

Run: ``python3 -m pytest contrib/seal/tests/test_cgen_fail_loud.py``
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


def gen(src):
    """Parse + check + generate C for a source string."""
    prog = sealc.Parser(sealc.Lexer(src).tokenize()).parse()
    sealc.check_program(prog)
    return sealc.generate_c(prog)


def run_interp(src):
    prog = sealc.Parser(sealc.Lexer(src).tokenize()).parse()
    sealc.check_program(prog)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        sealc.Interpreter(prog).run()
    return buf.getvalue().strip()


def compile_and_run(src, timeout=120):
    """Native-compile a source string with gcc and run the binary."""
    with tempfile.TemporaryDirectory(prefix="seal_e1_") as td:
        td = pathlib.Path(td)
        src_path = td / "prog.seal"
        src_path.write_text(src, encoding="utf-8")
        prog = sealc.load_and_resolve(src_path)
        sealc.check_program(prog)
        out = td / "prog"
        sealc.compile_to_native(prog, out)
        r = subprocess.run([str(out)], capture_output=True, text=True, timeout=timeout)
        assert r.returncode == 0, r.stderr
        return r.stdout.strip()


class FailLoud(unittest.TestCase):
    def test_for_over_named_array_raises(self):
        src = "fn main() -> Unit { let xs = [1, 2, 3]; for x in xs { print(x); } }"
        with self.assertRaisesRegex(sealc.SealError, "for loop.*not supported"):
            gen(src)
        # ...while the interpreter still runs it fine.
        self.assertEqual(run_interp(src), "1\n2\n3")

    def test_for_over_call_result_raises(self):
        src = ("fn get() -> Array { return [1, 2]; } "
               "fn main() -> Unit { for x in get() { print(x); } }")
        with self.assertRaisesRegex(sealc.SealError, "for loop.*not supported"):
            gen(src)

    def test_for_over_range_and_array_literal_ok(self):
        c = gen("fn main() -> Unit { for i in 0..3 { print(i); } "
                "for x in [10, 20] { print(x); } }")
        self.assertIn("for (long long", c)
        self.assertNotIn("unsupported", c)
        out = compile_and_run(
            "fn main() -> Unit { for i in 0..3 { print(i); } "
            "for x in [10, 20] { print(x); } }")
        self.assertEqual(out, "0\n1\n2\n10\n20")

    def test_len_of_named_array_raises_in_expr(self):
        src = "fn main() -> Unit { let xs = [1, 2, 3]; let n = len(xs); print(n); }"
        with self.assertRaisesRegex(sealc.SealError, r"len\(\)"):
            gen(src)
        self.assertEqual(run_interp(src), "3")

    def test_len_of_named_array_raises_in_print(self):
        src = "fn main() -> Unit { let xs = [1, 2, 3]; print(len(xs)); }"
        with self.assertRaisesRegex(sealc.SealError, r"len\(\)"):
            gen(src)

    def test_len_of_literal_ok(self):
        c = gen("fn main() -> Unit { print(len([1, 2, 3])); }")
        self.assertIn("3LL", c)
        self.assertEqual(compile_and_run(
            "fn main() -> Unit { print(len([1, 2, 3])); }"), "3")

    def test_range_as_value_raises(self):
        with self.assertRaisesRegex(sealc.SealError, "range"):
            gen("fn main() -> Unit { let r = 0..5; print(1); }")

    def test_match_non_result_arm_raises(self):
        src = ("fn main() -> Unit { let r = try_read_to_string(\"nope.txt\"); "
               "match r { Ok(data) => { print(data); } "
               "Weird(e) => { print(1); } } }")
        with self.assertRaisesRegex(sealc.SealError, "match arm 'Weird'"):
            gen(src)

    def test_match_result_arms_ok(self):
        c = gen("fn main() -> Unit { let r = try_read_to_string(\"nope.txt\"); "
                "match r { Ok(data) => { print(data); } "
                "Err(e) => { print(7); } } }")
        self.assertIn("seal_result", c)

    def test_enum_construction_raises(self):
        src = ("enum Option { Some(Int), None } "
               "fn main() -> Unit { let o = Option.Some(5); print(1); }")
        with self.assertRaisesRegex(sealc.SealError, "enum construction"):
            gen(src)

    def test_enum_value_raises(self):
        src = ("enum Option { Some(Int), None } "
               "fn main() -> Unit { let o = Option.None; print(1); }")
        with self.assertRaisesRegex(sealc.SealError, "enum value"):
            gen(src)


class LoudFixesWork(unittest.TestCase):
    def test_string_concat_of_variables(self):
        src = ("fn main() -> Unit { let a = \"hello\"; let b = \" world\"; "
               "let c = a + b; print(c); }")
        c = gen(src)
        self.assertIn("seal_str_concat", c)
        self.assertEqual(compile_and_run(src), "hello world")
        self.assertEqual(run_interp(src), "hello world")

    def test_string_concat_chained_literals(self):
        # examples/forloop.seal:30 shape; used to emit C pointer arithmetic.
        src = ("fn main() -> Unit { let s = \"hello\" + \" \" + \"world\"; "
               "print(s); }")
        self.assertEqual(compile_and_run(src), "hello world")

    def test_print_string_param(self):
        src = ("fn greet(name: String) -> Unit { print(name); } "
               "fn main() -> Unit { greet(\"hi\"); }")
        c = gen(src)
        self.assertIn("seal_print_str", c)
        self.assertEqual(compile_and_run(src), "hi")

    def test_string_alias_keeps_type(self):
        src = ("fn main() -> Unit { let a = \"x\"; let b = a; print(b); }")
        self.assertEqual(compile_and_run(src), "x")

    def test_nested_fn_in_unsafe_emitted(self):
        src = ("fn main() -> Unit { unsafe { fn h() -> Int { return 7; } "
               "print(h()); } }")
        c = gen(src)
        self.assertIn("main_h", c)
        self.assertEqual(compile_and_run(src), "7")

    def test_nested_fn_in_match_arm_emitted(self):
        src = ("fn main() -> Unit { "
               "let r = try_read_to_string(\"/tmp/seal_no_such_file_xyz.txt\"); "
               "match r { Ok(data) => { print(data); } "
               "Err(e) => { fn helper() -> Int { return 7; } print(helper()); } } }")
        c = gen(src)
        self.assertIn("main_helper", c)
        self.assertEqual(compile_and_run(src), "7")

    def test_sizeof_struct_variable(self):
        src = ("struct Point { x: Int, y: Int } "
               "fn main() -> Unit { let p = Point { x: 1, y: 2 }; "
               "print(size_of(p)); }")
        c = gen(src)
        self.assertIn("sizeof(struct Point)", c)
        self.assertEqual(compile_and_run(src), "16")


class CliFailLoud(unittest.TestCase):
    def test_cli_compile_fails_cleanly(self):
        with tempfile.TemporaryDirectory(prefix="seal_e1cli_") as td:
            bad = pathlib.Path(td) / "bad.seal"
            bad.write_text(
                "fn main() -> Unit { let xs = [1, 2]; for x in xs { print(x); } }\n")
            r = subprocess.run(
                [sys.executable, str(ROOT / "sealc.py"), "compile", str(bad)],
                capture_output=True, text=True, timeout=60)
            self.assertEqual(r.returncode, 1, r.stderr)
            self.assertIn("sealc: error:", r.stderr)
            self.assertIn("for loop", r.stderr)
            self.assertNotIn("Traceback", r.stderr)


class InterpOnlyBuiltins(unittest.TestCase):
    def test_each_interp_only_builtin_raises(self):
        cases = {
            "assert": "fn main() -> Unit { assert(1 == 1); }",  # NB: bare true/false literals are not parseable expressions in Seal
            "assert_eq": "fn main() -> Unit { assert_eq(1, 1); }",
            "dir_list": 'fn main() -> Unit { print(dir_list(".")); }',
            "map_keys": "fn main() -> Unit { let m = map_new(); print(map_keys(m)); }",
            "mem_track": "fn main() -> Unit { mem_track(1); }",
            "mem_stats": "fn main() -> Unit { print(mem_stats()); }",
            "mem_leaks": "fn main() -> Unit { print(mem_leaks()); }",
            "set_items": "fn main() -> Unit { let s = set_new(); print(set_items(s)); }",
            "slice": "fn main() -> Unit { let a = [1, 2]; print(slice(a, 0)); }",
            "str_join": 'fn main() -> Unit { print(str_join([1], ",")); }',
            "str_split": 'fn main() -> Unit { print(str_split("a-b", "-")); }',
            "try_file_open": 'fn main() -> Unit { let r = try_file_open("x", "r"); print(1); }',
        }
        for name, prog in cases.items():
            with self.subTest(builtin=name):
                with self.assertRaisesRegex(sealc.SealError, "interpreter-only"):
                    gen(prog)

    def test_http_get_is_native(self):
        # Guards the FEATURE_MATRIX.md claim: http_get works natively.
        c = gen('fn main() -> Unit { let r = http_get("http://example.com/"); print(1); }')
        self.assertIn("seal_http_get", c)


if __name__ == "__main__":
    unittest.main()
