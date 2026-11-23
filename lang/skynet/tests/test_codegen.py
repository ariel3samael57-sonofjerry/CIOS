"""Tests for the Skynet C backend (skynet.codegen).

Cross-checks: a program is run through the interpreter and through the
generated C, and the outputs must match. The C harness below defines the
runtime print hooks with printf; it is test scaffolding, not generated
code, so it may use libc. Floats are printed the way Python repr does
(shortest string that round-trips, with ".0" for whole values).
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

from skynet.codegen import CodegenError, generate

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"

_HARNESS = r"""
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <stdbool.h>

void sky_main(void);

void sky_print_i64(int64_t v) { printf("%lld", (long long)v); }

void sky_print_f64(double v) {
    char buf[64];
    buf[0] = '\0';
    for (int prec = 1; prec <= 17; prec++) {
        snprintf(buf, sizeof buf, "%.*g", prec, v);
        if (strtod(buf, NULL) == v) {
            break;
        }
    }
    printf("%s", buf);
    if (strchr(buf, '.') == NULL && strchr(buf, 'e') == NULL
        && strchr(buf, 'n') == NULL && strchr(buf, 'i') == NULL) {
        printf(".0");
    }
}

void sky_print_str(const char *v) { printf("%s", v); }
void sky_print_bool(bool v) { printf(v ? "true" : "false"); }
void sky_print_space(void) { printf(" "); }
void sky_print_newline(void) { printf("\n"); }

int main(void) { sky_main(); return 0; }
"""


def _run_interpreter(source: str, tmp_path: Path) -> str:
    path = tmp_path / "prog.sky"
    path.write_text(source)
    result = subprocess.run(
        [sys.executable, "-m", "skynet", str(path)],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert result.stderr == ""
    return result.stdout


def _compile_and_run(source: str, tmp_path: Path) -> str:
    c_source = generate(source)
    c_path = tmp_path / "prog.c"
    h_path = tmp_path / "harness.c"
    c_path.write_text(c_source)
    h_path.write_text(_HARNESS)
    exe = tmp_path / "prog"
    compiled = subprocess.run(
        ["cc", "-std=c11", "-Wall", "-Wextra", "-o", str(exe), str(c_path), str(h_path)],
        capture_output=True,
        text=True,
    )
    assert compiled.returncode == 0, compiled.stderr
    assert compiled.stderr == ""
    run = subprocess.run([str(exe)], capture_output=True, text=True)
    assert run.returncode == 0, run.stderr
    assert run.stderr == ""
    return run.stdout


def _freestanding_compiles(source: str, tmp_path: Path) -> None:
    c_path = tmp_path / "prog.c"
    c_path.write_text(generate(source))
    result = subprocess.run(
        [
            "cc", "-std=c11", "-ffreestanding", "-c", "-Wall", "-Wextra",
            "-o", str(tmp_path / "prog.o"), str(c_path),
        ],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
    assert result.stderr == ""


def _cross_check(source: str, tmp_path: Path) -> None:
    assert _compile_and_run(source, tmp_path) == _run_interpreter(source, tmp_path)


_ARITHMETIC = """
fn add(a, b) { return a + b; }

fn fact(n) {
    let mut r = 1;
    let mut i = 1;
    while i <= n {
        r = r * i;
        i = i + 1;
    }
    return r;
}

let mut s = 0;
for i in range(1, 11) {
    s = s + i;
}
print(s);
print(add(40, 2));
print(fact(5));
"""

_FLOAT_BOOL_STRING = """
fn greet(name) { print("hi", name); }

print(2.5);
print(2.5 * 2.0);
print(true);
print(1 == 1);
print("a" == "a");
print("a" != "b");
greet("hello");
print(7 / 2);
print(7 % 3);
print(-7 / 2);
print(-7 % 3);
"""


def test_hello_emits_freestanding_c():
    c_source = generate((EXAMPLES / "hello.sky").read_text())
    assert '#include <stdint.h>' in c_source
    assert '#include <stddef.h>' in c_source
    assert '#include <stdbool.h>' in c_source
    assert "void sky_main(void)" in c_source
    assert "stdio" not in c_source
    assert "stdlib" not in c_source
    assert "string.h" not in c_source
    assert "malloc" not in c_source


def test_fizzbuzz_emits_freestanding_c():
    c_source = generate((EXAMPLES / "fizzbuzz.sky").read_text())
    assert "sky_main" in c_source
    assert "stdio" not in c_source
    assert "for (int64_t i = 1LL; i < 101LL; i++)" in c_source


def test_generate_is_deterministic():
    source = (EXAMPLES / "fizzbuzz.sky").read_text()
    assert generate(source) == generate(source)


def test_freestanding_compile(tmp_path):
    _freestanding_compiles((EXAMPLES / "hello.sky").read_text(), tmp_path)
    _freestanding_compiles((EXAMPLES / "fizzbuzz.sky").read_text(), tmp_path)
    _freestanding_compiles(_ARITHMETIC, tmp_path)
    _freestanding_compiles(_FLOAT_BOOL_STRING, tmp_path)


def test_hello_cross_check(tmp_path):
    _cross_check((EXAMPLES / "hello.sky").read_text(), tmp_path)


def test_fizzbuzz_cross_check(tmp_path):
    _cross_check((EXAMPLES / "fizzbuzz.sky").read_text(), tmp_path)


def test_arithmetic_cross_check(tmp_path):
    _cross_check(_ARITHMETIC, tmp_path)


def test_float_bool_string_cross_check(tmp_path):
    _cross_check(_FLOAT_BOOL_STRING, tmp_path)


def test_int64_min_cross_check(tmp_path):
    _cross_check("print(-9223372036854775808);\n", tmp_path)


def test_recursion_cross_check(tmp_path):
    _cross_check(
        """
        fn fib(n) {
            if n < 2 { return n; }
            return fib(n - 1) + fib(n - 2);
        }
        print(fib(10));
        """,
        tmp_path,
    )


def test_mutual_recursion_cross_check(tmp_path):
    _cross_check(
        """
        fn is_even(n) {
            if n == 0 { return true; }
            return is_odd(n - 1);
        }
        fn is_odd(n) {
            if n == 0 { return false; }
            return is_even(n - 1);
        }
        print(is_even(10));
        print(is_odd(7));
        """,
        tmp_path,
    )


def test_break_continue_cross_check(tmp_path):
    _cross_check(
        """
        let mut s = 0;
        for i in range(0, 10) {
            if i % 2 == 0 { continue; }
            if i > 7 { break; }
            s = s + i;
        }
        print(s);
        """,
        tmp_path,
    )


def test_top_level_let_visible_in_fn(tmp_path):
    _cross_check(
        """
        let base = 40;
        fn add_base(x) { return x + base; }
        print(add_base(2));
        """,
        tmp_path,
    )


def test_forward_fn_reference_compiles(tmp_path):
    # The interpreter would fault here (the call runs before the fn is
    # defined); the C backend allows forward references, by design.
    assert _compile_and_run("print(f());\nfn f() { return 7; }\n", tmp_path) == "7\n"


@pytest.mark.parametrize(
    "source",
    [
        pytest.param("let xs = [1, 2];", id="list"),
        pytest.param('let m = {"a": 1};', id="map"),
        pytest.param("let f = fn(x) { return x; };", id="closure"),
        pytest.param("let r = Ok(1);", id="ok"),
        pytest.param('let r = Err("boom");', id="err"),
        pytest.param('fn f() { let r = Ok(1); return r?; }', id="try"),
        pytest.param("let xs = [1]; print(xs[0]);", id="index"),
        pytest.param('import "other.sky" as other;', id="import"),
        pytest.param('print("a" + "b");', id="string-concat"),
        pytest.param("print(5.5 % 2.0);", id="float-mod"),
        pytest.param('print("a" < "b");', id="string-ordering"),
        pytest.param('let mut x = 1; x = "s";', id="type-changing-assign"),
        pytest.param("let x = 1; x = 2;", id="immutable-assign"),
        pytest.param("print(nope);", id="undefined-name"),
        pytest.param("fn f(a) { return a; } print(f(1, 2));", id="arity"),
        pytest.param('print(len("abc"));', id="len-builtin"),
        pytest.param("let x = print(1);", id="print-as-expression"),
        pytest.param('for c in "abc" { print(c); }', id="for-over-string"),
        pytest.param("let x = 1; let x = 2;", id="redefinition"),
        pytest.param(
            'fn f(c) { if c { return 1; } return "s"; }', id="inconsistent-returns"
        ),
        pytest.param("print(1 + 2.5);", id="mixed-arithmetic"),
        pytest.param(
            'fn f(x) { return x + 1; } print(f("s"));', id="param-type-conflict"
        ),
        pytest.param(
            "fn outer() { fn inner() { return 1; } return inner(); }",
            id="nested-fn",
        ),
        pytest.param("print(x); let x = 1;", id="use-before-def"),
        pytest.param("let x = x;", id="self-reference"),
        pytest.param("print(9223372036854775808);", id="int-out-of-range"),
        pytest.param("print(-9223372036854775809);", id="int-min-out-of-range"),
        pytest.param('fn f(a) { a = 2; return a; }', id="assign-to-param"),
        pytest.param("if 1 { print(1); }", id="non-bool-condition"),
        pytest.param('print(1 and true);', id="and-on-int"),
        pytest.param("print(range(3));", id="range-as-value"),
    ],
)
def test_unsupported_constructs_raise(source):
    with pytest.raises(CodegenError):
        generate(source)


@pytest.mark.parametrize(
    "source",
    [
        pytest.param("return 1;", id="top-level-return"),
        pytest.param("break;", id="break-outside-loop"),
        pytest.param("continue;", id="continue-outside-loop"),
    ],
)
def test_parser_rejects_invalid_programs(source):
    # The parser rejects these before the codegen ever sees them, so the
    # error is a plain SkynetError rather than a CodegenError.
    from skynet.errors import SkynetError

    with pytest.raises(SkynetError):
        generate(source)
