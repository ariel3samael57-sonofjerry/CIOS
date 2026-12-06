"""Tests for the Skynet C backend (skynet.codegen), v2.

Cross-checks: a program is run through the interpreter and through the
generated C, and the outputs must match. Trap cross-checks compare the
error text too: the generated C traps with the interpreter's exact
`error: <msg> at <file>:<line>:<col>` message. The C harness below
defines the runtime print hooks with printf and the float/format hooks
with strtod; it is test scaffolding, not generated code, so it may use
libc. Floats are printed the way Python repr does (shortest string that
round-trips, fixed notation for -4 <= exp < 16, ".0" for whole values).

Documented divergences from the interpreter (asserted, not cross-checked):
- INT64_MIN / -1 and -INT64_MIN trap "integer overflow" (the interpreter
  returns 2**63, which does not fit in int64).
- Signed +,-,* overflow wraps mod 2**64 (the interpreter has big ints).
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
#define _XOPEN_SOURCE 700
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <stdbool.h>

void sky_main(void);

/* fs host hook (job #2552). Test scaffolding: libc stat(). A path ending in
 * "/__sky_vfs_refuse__" returns Err, to exercise the error path. */
#include <sys/stat.h>
int sky_vfs_exists(const char *p, int64_t len, const char **err, int64_t *err_len) {
    static const char refuse[] = "/__sky_vfs_refuse__";
    static const char refused_msg[] = "refused: protected path";
    int64_t rl = (int64_t)sizeof refuse - 1;
    if (len >= rl && memcmp(p + len - rl, refuse, (size_t)rl) == 0) {
        *err = refused_msg;
        *err_len = (int64_t)sizeof refused_msg - 1;
        return -1;
    }
    char buf[4096];
    if (len <= 0 || len >= (int64_t)sizeof buf || memchr(p, 0, (size_t)len)) {
        *err = "invalid path";
        *err_len = 12;
        return -1;
    }
    memcpy(buf, p, (size_t)len);
    buf[len] = 0;
    struct stat st;
    return stat(buf, &st) == 0;
}

/* fs.read_text / fs.write_text hooks (job #2552 slice 2). Test scaffolding
 * that mirrors the interpreter's policy for the cases the tests cover:
 * regular files only, 2 MiB limit, UTF-8 check, and writes only under
 * SKYNET_FS_WRITE_ROOT (default $HOME/cios/out). */
#include <errno.h>
#include <limits.h>
static char sky_h_errbuf[256];
static int sky_h_fail(const char *msg, const char **err, int64_t *err_len) {
    snprintf(sky_h_errbuf, sizeof sky_h_errbuf, "%s", msg);
    *err = sky_h_errbuf;
    *err_len = (int64_t)strlen(sky_h_errbuf);
    return -1;
}
static int sky_h_cpath(const char *p, int64_t len, char *buf, size_t cap) {
    if (len <= 0 || (size_t)len >= cap || memchr(p, 0, (size_t)len)) return -1;
    memcpy(buf, p, (size_t)len);
    buf[len] = 0;
    return 0;
}
static int sky_h_utf8_ok(const unsigned char *s, size_t n) {
    size_t i = 0;
    while (i < n) {
        unsigned char c = s[i];
        size_t k;
        if (c < 0x80) k = 0;
        else if ((c & 0xE0) == 0xC0 && c >= 0xC2) k = 1;
        else if ((c & 0xF0) == 0xE0) k = 2;
        else if ((c & 0xF8) == 0xF0 && c <= 0xF4) k = 3;
        else return 0;
        if (n - i <= k) return 0;
        for (size_t j = 1; j <= k; j++) {
            if ((s[i + j] & 0xC0) != 0x80) return 0;
        }
        i += k + 1;
    }
    return 1;
}
int sky_vfs_read_text(const char *p, int64_t len, const char **out, int64_t *out_len,
                      const char **err, int64_t *err_len) {
    char path[4096];
    if (sky_h_cpath(p, len, path, sizeof path)) return sky_h_fail("invalid path", err, err_len);
    struct stat st;
    if (stat(path, &st) != 0 || !S_ISREG(st.st_mode)) return sky_h_fail("not a file", err, err_len);
    if (st.st_size > 2 * 1024 * 1024) {
        char msg[96];
        snprintf(msg, sizeof msg, "file too large to read (%lld bytes)", (long long)st.st_size);
        return sky_h_fail(msg, err, err_len);
    }
    FILE *f = fopen(path, "rb");
    if (!f) return sky_h_fail(strerror(errno), err, err_len);
    char *data = malloc((size_t)st.st_size + 1);
    size_t got = data ? fread(data, 1, (size_t)st.st_size, f) : 0;
    fclose(f);
    if (!data) return sky_h_fail("out of memory", err, err_len);
    if (!sky_h_utf8_ok((const unsigned char *)data, got)) {
        free(data);
        return sky_h_fail("file is not valid UTF-8", err, err_len);
    }
    *out = data; /* the runtime copies it; leaked on purpose in the test harness */
    *out_len = (int64_t)got;
    return 0;
}
int sky_vfs_write_text(const char *p, int64_t len, const char *data, int64_t data_len,
                       const char **err, int64_t *err_len) {
    char path[4096], root_raw[4096], root[PATH_MAX], parent[PATH_MAX], full[PATH_MAX + 4096 + 2];
    if (sky_h_cpath(p, len, path, sizeof path)) return sky_h_fail("invalid path", err, err_len);
    const char *env_root = getenv("SKYNET_FS_WRITE_ROOT");
    if (env_root && *env_root) snprintf(root_raw, sizeof root_raw, "%s", env_root);
    else snprintf(root_raw, sizeof root_raw, "%s/cios/out", getenv("HOME") ? getenv("HOME") : ".");
    mkdir(root_raw, 0755);
    if (!realpath(root_raw, root)) return sky_h_fail(strerror(errno), err, err_len);
    char *slash = strrchr(path, '/');
    const char *base = slash ? slash + 1 : path;
    if (slash == path) snprintf(parent, sizeof parent, "/");
    else if (slash) { *slash = 0; if (!realpath(path, parent)) return sky_h_fail(strerror(errno), err, err_len); }
    else if (!realpath(".", parent)) return sky_h_fail(strerror(errno), err, err_len);
    size_t rl = strlen(root);
    if (!(strcmp(parent, root) == 0 || (strncmp(parent, root, rl) == 0 && parent[rl] == '/')))
        return sky_h_fail("writes are only allowed under the fs write root", err, err_len);
    snprintf(full, sizeof full, "%s/%s", strcmp(parent, "/") == 0 ? "" : parent, base);
    FILE *f = fopen(full, "wb");
    if (!f) return sky_h_fail(strerror(errno), err, err_len);
    size_t put = fwrite(data, 1, (size_t)data_len, f);
    if (fclose(f) != 0 || put != (size_t)data_len) return sky_h_fail(strerror(errno), err, err_len);
    return 0;
}

void sky_print_i64(int64_t v) { printf("%lld", (long long)v); }

static void sky_fmt_f64(double v, char *buf, size_t size) {
    buf[0] = '\0';
    for (int prec = 1; prec <= 17; prec++) {
        snprintf(buf, size, "%.*g", prec, v);
        if (strtod(buf, NULL) == v) {
            break;
        }
    }
    /* Python repr uses fixed notation for -4 <= exp < 16; %g switches
     * to scientific whenever exp >= prec. Rebuild in fixed form when
     * Python would. */
    char *e = strchr(buf, 'e');
    if (e != NULL) {
        int exp = atoi(e + 1);
        if (exp >= -4 && exp < 16) {
            char digits[32];
            int nd = 0;
            int neg = buf[0] == '-';
            for (char *p = buf + neg; p < e; p++) {
                if (*p != '.') digits[nd++] = *p;
            }
            digits[nd] = '\0';
            char fixed[64];
            int at = 0;
            if (neg) fixed[at++] = '-';
            if (exp + 1 >= nd) {
                for (int i = 0; i < nd; i++) fixed[at++] = digits[i];
                for (int i = nd; i < exp + 1; i++) fixed[at++] = '0';
                fixed[at++] = '.';
                fixed[at++] = '0';
            } else if (exp + 1 <= 0) {
                fixed[at++] = '0';
                fixed[at++] = '.';
                for (int i = 0; i < -(exp + 1); i++) fixed[at++] = '0';
                for (int i = 0; i < nd; i++) fixed[at++] = digits[i];
            } else {
                for (int i = 0; i < exp + 1; i++) fixed[at++] = digits[i];
                fixed[at++] = '.';
                for (int i = exp + 1; i < nd; i++) fixed[at++] = digits[i];
            }
            fixed[at] = '\0';
            snprintf(buf, size, "%s", fixed);
        }
    }
    if (strchr(buf, '.') == NULL && strchr(buf, 'e') == NULL
        && strchr(buf, 'n') == NULL && strchr(buf, 'i') == NULL) {
        strncat(buf, ".0", size - strlen(buf) - 1);
    }
}

void sky_print_f64(double v) {
    char buf[64];
    sky_fmt_f64(v, buf, sizeof buf);
    printf("%s", buf);
}

void sky_format_f64(double v, char *buf, int64_t size) {
    sky_fmt_f64(v, buf, (size_t)size);
}

bool sky_parse_f64(const char *s, int64_t len, double *out) {
    char buf[512];
    if (len < 0 || len >= (int64_t)sizeof buf) return false;
    memcpy(buf, s, (size_t)len);
    buf[len] = '\0';
    char *end = NULL;
    double v = strtod(buf, &end);
    if (end != buf + len) return false;
    if (!(v == v && v <= 1.7976931348623157e308 && v >= -1.7976931348623157e308)) return false;
    *out = v;
    return true;
}

void sky_print_str(const char *v, int64_t len) { fwrite(v, 1, (size_t)len, stdout); }
void sky_print_bool(bool v) { printf(v ? "true" : "false"); }
void sky_print_space(void) { printf(" "); }
void sky_print_newline(void) { printf("\n"); }

void sky_trap(const char *msg, const char *file, int line, int col) {
    if (file != NULL && line > 0) {
        fprintf(stderr, "error: %s at %s:%d:%d\n", msg, file, line, col);
    } else if (file != NULL) {
        fprintf(stderr, "error: %s at %s\n", msg, file);
    } else {
        fprintf(stderr, "error: %s\n", msg);
    }
    exit(1);
}

int main(void) { sky_main(); return 0; }
"""


def _write(source: str, tmp_path: Path, name: str = "prog.sky") -> Path:
    path = tmp_path / name
    path.write_text(source)
    return path


def _interp_result(path: Path) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "-m", "skynet", str(path)],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )


def _compile(
    source: str,
    tmp_path: Path,
    filename: str | None = None,
    base_dir: str | Path | None = None,
) -> Path:
    """Generate C for `source` and compile it with the harness.

    Returns the executable path. The compile must succeed with no
    warnings (the generated code is held to -Wall -Wextra clean).
    """
    c_source = generate(source, filename=filename, base_dir=base_dir)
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
    return exe


def _run_c(exe: Path) -> subprocess.CompletedProcess:
    return subprocess.run([str(exe)], capture_output=True, text=True)


def _compile_and_run(source: str, tmp_path: Path) -> str:
    path = _write(source, tmp_path)
    exe = _compile(source, tmp_path, filename=str(path))
    run = _run_c(exe)
    assert run.returncode == 0, run.stderr
    assert run.stderr == ""
    return run.stdout


def _run_interpreter(source: str, tmp_path: Path) -> str:
    path = _write(source, tmp_path)
    result = _interp_result(path)
    assert result.returncode == 0, result.stderr
    assert result.stderr == ""
    return result.stdout


def _freestanding_compiles(
    source: str,
    tmp_path: Path,
    filename: str | None = None,
    base_dir: str | Path | None = None,
) -> None:
    c_path = tmp_path / "prog.c"
    c_path.write_text(generate(source, filename=filename, base_dir=base_dir))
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
    path = _write(source, tmp_path)
    interp = _interp_result(path)
    assert interp.returncode == 0, interp.stderr
    assert interp.stderr == ""
    exe = _compile(source, tmp_path, filename=str(path))
    run = _run_c(exe)
    assert run.returncode == 0, run.stderr
    assert run.stderr == ""
    assert run.stdout == interp.stdout


def _cross_check_trap(source: str, tmp_path: Path) -> None:
    """Both sides must trap, with the same stdout and stderr."""
    path = _write(source, tmp_path)
    interp = _interp_result(path)
    assert interp.returncode != 0, "interpreter unexpectedly succeeded"
    exe = _compile(source, tmp_path, filename=str(path))
    run = _run_c(exe)
    assert run.returncode != 0, "compiled program unexpectedly succeeded"
    assert run.stdout == interp.stdout
    assert run.stderr == interp.stderr


def _cross_check_files(files: dict[str, str], tmp_path: Path) -> None:
    for rel, src in files.items():
        path = tmp_path / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(src)
    main = tmp_path / "main.sky"
    interp = _interp_result(main)
    assert interp.returncode == 0, interp.stderr
    exe = _compile(main.read_text(), tmp_path, filename=str(main))
    run = _run_c(exe)
    assert run.returncode == 0, run.stderr
    assert run.stdout == interp.stdout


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

_LISTS = """
let xs = [1, 2, 3];
print(xs);
print(len(xs));
push(xs, 4);
print(xs);
print(pop(xs));
print(xs);
print(xs[0] + xs[2]);
xs[1] = 99;
print(xs);
print([1, 2] + [3]);
print(xs == [1, 99, 3]);
print(xs != [1]);
"""

_MAPS = """
let m = {"a": 1, "b": 2};
print(m);
print(len(m));
print(m["a"]);
m["c"] = 3;
print(m);
print(keys(m));
print(has(m, "a"));
print(has(m, "z"));
print(get(m, "b"));
print(get(m, "z"));
let n = {1: "one", true: "yes"};
print(n[1]);
print(n[true]);
print(n);
"""

_RESULTS = """
fn get(r) { return r?; }
fn fail() { return Err("boom"); }
fn chain() {
    let x = get(Ok(10));
    let y = get(Err("no"))?;
    return x + y;
}
print(Ok(1));
print(Err("e"));
print(is_ok(Ok(1)));
print(is_err(Err("e")));
print(unwrap(Ok(7)));
print(unwrap_err(Err("bad")));
print(get(Ok(3)));
print(chain());
print(fail());
"""

_STRINGS = """
print("a" + "b");
print("abc"[1]);
print(len("héllo"));
print("héllo"[1]);
for c in "ab" { print(c); }
print("a" < "b");
print("b" >= "a");
print(str(42));
print(str([1, "x"]));
print(str({"k": true}));
print(int("42"));
print(int("-7"));
print(float("2.5"));
print(float(3));
print(int(2.9));
print(typeof(1));
print(typeof("s"));
print(typeof([1]));
print(typeof(print));
"""

_FLOATS = """
print(2.5);
print(2.5 * 2.0);
print(7 / 2);
print(7 % 3);
print(-7 / 2);
print(-7 % 3);
print(5.5 % 2.0);
print(-5.5 % 2.0);
print(1.0);
print(0.1 + 0.2);
print(1e3);
print(2.5 > 2.0);
"""

_EQUALITY = """
print([1, [2, 3]] == [1, [2, 3]]);
print({"a": [1]} == {"a": [1]});
print({"a": 1, "b": 2} == {"b": 2, "a": 1});
print(Ok([1]) == Ok([1]));
print(Ok(1) == Err("x"));
print(() == ());
print(1 == 1);
print("a" == "a");
fn f() { return 1; }
print(f == f);
let g = f;
print(g == f);
"""

_CYCLES = """
let xs = [1];
push(xs, xs);
print(xs);
let m = {"self": 0};
m["self"] = m;
print(m);
let r = Ok([]);
push(unwrap(r), r);
print(r);
print(xs == xs);
"""

_FORLOOPS = """
let mut s = 0;
for i in range(1, 11) { s = s + i; }
print(s);
for x in [10, 20, 30] { print(x); }
let m = {"a": 1, "b": 2};
for k in m { print(k); }
let xs = [1, 2, 3];
for x in xs { push(xs, 99); print(x); }
print(len(xs));
for i in range(5) { print(i); }
"""

_CLOSURES = """
fn make_adder(n) {
    return fn(x) { return x + n; };
}
let add5 = make_adder(5);
print(add5(10));
let mut count = 0;
let inc = fn() { count = count + 1; return count; };
print(inc());
print(inc());
print(count);
fn outer() {
    let x = 1;
    fn inner() { return x + 1; }
    return inner();
}
print(outer());
let f = fn() { return f; };
print(f == f);
"""

_BUILTINS = """
print(len("abc"));
print(len([1, 2]));
print(len({"a": 1}));
print(range(3));
print(range(1, 4));
print(str(1.5));
print(int("0"));
print(float("0.5"));
print(typeof(Ok(1)));
print(typeof({}));
print(is_ok(get({"a": 1}, "a")));
print(is_err(get({}, "a")));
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
    assert "stdlib" not in c_source
    assert "string.h" not in c_source
    assert "malloc" not in c_source


def test_generate_is_deterministic():
    source = (EXAMPLES / "fizzbuzz.sky").read_text()
    assert generate(source) == generate(source)
    assert generate(_LISTS) == generate(_LISTS)


def test_freestanding_compile(tmp_path):
    _freestanding_compiles((EXAMPLES / "hello.sky").read_text(), tmp_path)
    _freestanding_compiles((EXAMPLES / "fizzbuzz.sky").read_text(), tmp_path)
    _freestanding_compiles(_ARITHMETIC, tmp_path)
    _freestanding_compiles(_FLOAT_BOOL_STRING, tmp_path)
    _freestanding_compiles(_LISTS, tmp_path)
    _freestanding_compiles(_MAPS, tmp_path)
    _freestanding_compiles(_RESULTS, tmp_path)
    _freestanding_compiles(_CLOSURES, tmp_path)


def test_hello_cross_check(tmp_path):
    _cross_check((EXAMPLES / "hello.sky").read_text(), tmp_path)


def test_fizzbuzz_cross_check(tmp_path):
    _cross_check((EXAMPLES / "fizzbuzz.sky").read_text(), tmp_path)


def test_closures_example_cross_check(tmp_path):
    _cross_check((EXAMPLES / "closures.sky").read_text(), tmp_path)


def test_errors_example_cross_check(tmp_path):
    _cross_check((EXAMPLES / "errors.sky").read_text(), tmp_path)


def test_arithmetic_cross_check(tmp_path):
    _cross_check(_ARITHMETIC, tmp_path)


def test_float_bool_string_cross_check(tmp_path):
    _cross_check(_FLOAT_BOOL_STRING, tmp_path)


def test_lists_cross_check(tmp_path):
    _cross_check(_LISTS, tmp_path)


def test_maps_cross_check(tmp_path):
    _cross_check(_MAPS, tmp_path)


def test_results_cross_check(tmp_path):
    _cross_check(_RESULTS, tmp_path)


def test_strings_cross_check(tmp_path):
    _cross_check(_STRINGS, tmp_path)


def test_floats_cross_check(tmp_path):
    _cross_check(_FLOATS, tmp_path)


def test_equality_cross_check(tmp_path):
    _cross_check(_EQUALITY, tmp_path)


def test_cycles_cross_check(tmp_path):
    _cross_check(_CYCLES, tmp_path)


def test_forloops_cross_check(tmp_path):
    _cross_check(_FORLOOPS, tmp_path)


def test_closures_cross_check(tmp_path):
    _cross_check(_CLOSURES, tmp_path)


def test_builtins_cross_check(tmp_path):
    _cross_check(_BUILTINS, tmp_path)


def test_int64_min_cross_check(tmp_path):
    _cross_check("print(-9223372036854775808);\n", tmp_path)


def test_int64_min_mod_cross_check(tmp_path):
    # INT64_MIN % -1 is 0 in both the interpreter and the C (unlike /).
    _cross_check("print(-9223372036854775808 % -1);\n", tmp_path)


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


def test_fn_as_value_cross_check(tmp_path):
    _cross_check(
        """
        fn add(a, b) { return a + b; }
        let op = add;
        print(op(3, 4));
        print(add);
        print(print);
        """,
        tmp_path,
    )


def test_nested_fn_recursion_cross_check(tmp_path):
    _cross_check(
        """
        fn outer(n) {
            fn count(k) {
                if k <= 0 { return 0; }
                return 1 + count(k - 1);
            }
            return count(n);
        }
        print(outer(5));
        """,
        tmp_path,
    )


def test_closure_loop_var_cross_check(tmp_path):
    # Each iteration gets a fresh cell, like the interpreter's per-iteration env.
    _cross_check(
        """
        let fs = [];
        for i in range(0, 3) {
            push(fs, fn() { return i; });
        }
        print(fs[0]());
        print(fs[1]());
        print(fs[2]());
        """,
        tmp_path,
    )


def test_shadow_builtin_cross_check(tmp_path):
    # A user fn may shadow a builtin; the unused parameter must not warn.
    _cross_check(
        """
        fn len(x) { return 99; }
        print(len("abc"));
        """,
        tmp_path,
    )


def test_deep_nest_cross_check(tmp_path):
    _cross_check(
        """
        let x = [[[[[[[[[[1]]]]]]]]]];
        print(x);
        print(x == x);
        """,
        tmp_path,
    )


def test_print_unit_cross_check(tmp_path):
    _cross_check("let x = print(1); print(x);\nprint();\n", tmp_path)


def test_import_basic_cross_check(tmp_path):
    _cross_check_files(
        {
            "lib/math.sky": """
                let base = 10;
                fn add(a, b) { return a + b; }
                fn scaled(x) { return x * base; }
            """,
            "main.sky": """
                import "lib/math.sky";
                print(math.add(1, 2));
                print(math.scaled(3));
                print(math.base);
            """,
        },
        tmp_path,
    )


def test_import_alias_cross_check(tmp_path):
    _cross_check_files(
        {
            "lib/util.sky": 'fn greet(n) { return "hi " + n; }\n',
            "main.sky": """
                import "lib/util.sky" as u;
                print(u.greet("sky"));
            """,
        },
        tmp_path,
    )


def test_import_nested_cross_check(tmp_path):
    _cross_check_files(
        {
            "lib/inner.sky": "fn one() { return 1; }\n",
            "lib/outer.sky": """
                import "inner.sky";
                fn two() { return inner.one() + 1; }
            """,
            "main.sky": """
                import "lib/outer.sky";
                print(outer.two());
                print(outer.inner.one());
            """,
        },
        tmp_path,
    )


def test_import_init_order_cross_check(tmp_path):
    # Module initializers run dependencies-first; a module's mutable
    # binding is shared state, visible through any alias.
    _cross_check_files(
        {
            "lib/a.sky": """
                let mut v = 1;
                fn get() { return v; }
                fn bump() { v = v + 1; }
            """,
            "lib/b.sky": """
                import "a.sky";
                let start = a.get();
                fn report() { return start; }
            """,
            "main.sky": """
                import "lib/b.sky";
                print(b.report());
                b.a.bump();
                print(b.a.get());
            """,
        },
        tmp_path,
    )


def test_import_result_cross_check(tmp_path):
    _cross_check_files(
        {
            "lib/maybe.sky": """
                fn try_div(a, b) {
                    if b == 0 { return Err("no"); }
                    return Ok(a / b);
                }
                fn call(a, b) { return try_div(a, b)?; }
            """,
            "main.sky": """
                import "lib/maybe.sky";
                print(maybe.call(10, 2));
                let r = maybe.try_div(1, 0);
                if is_err(r) { print(unwrap_err(r)); }
            """,
        },
        tmp_path,
    )


def test_import_freestanding_compile(tmp_path):
    lib = tmp_path / "lib.sky"
    lib.write_text("fn one() { return 1; }\n")
    _freestanding_compiles(
        'import "lib.sky";\nprint(lib.one());\n',
        tmp_path,
        filename=str(tmp_path / "main.sky"),
        base_dir=tmp_path,
    )


@pytest.mark.parametrize(
    "source",
    [
        pytest.param("print(1 / 0);", id="div-zero"),
        pytest.param("print(1 % 0);", id="mod-zero"),
        pytest.param("print(1.0 / 0.0);", id="float-div-zero"),
        pytest.param(
            """
            fn read_x() { return x; }
            print(read_x());
            let x = 5;
            """,
            id="top-level-init",
        ),
        pytest.param("let xs = [1]; print(xs[5]);", id="index-oob"),
        pytest.param("let xs = [1]; print(xs[-1]);", id="index-negative"),
        pytest.param('print("ab"[2]);', id="string-index-oob"),
        pytest.param('let m = {"a": 1}; print(m["b"]);', id="missing-key"),
        pytest.param('print(unwrap(Err("boom")));', id="unwrap-err"),
        pytest.param("print(unwrap_err(Ok(1)));", id="unwrap-err-ok"),
        pytest.param("assert(false);", id="assert-fail"),
        pytest.param('assert(1 == 2, "numbers differ");', id="assert-message"),
        pytest.param("let xs = []; print(pop(xs));", id="pop-empty"),
        pytest.param('print([1] == ["a"]);', id="nested-eq-mismatch"),
        pytest.param('print(int("12x"));', id="int-invalid"),
        pytest.param('print(float("1.5.2"));', id="float-invalid"),
        pytest.param("print(range(0, 2000000));", id="range-too-big"),
        pytest.param(
            """
            fn boom(n) { return boom(n + 1); }
            print(boom(0));
            """,
            id="recursion-limit",
        ),
    ],
)
def test_trap_cross_check(source, tmp_path):
    _cross_check_trap(source, tmp_path)


def test_int64_min_div_traps(tmp_path):
    # Documented divergence: the interpreter returns 2**63; int64 cannot
    # hold it, so the C traps "integer overflow".
    path = _write("print(-9223372036854775808 / -1);\n", tmp_path)
    exe = _compile("print(-9223372036854775808 / -1);\n", tmp_path, filename=str(path))
    run = _run_c(exe)
    assert run.returncode == 1
    assert run.stderr == f"error: integer overflow at {path}:1:28\n"


def test_int64_min_neg_traps(tmp_path):
    path = _write("let x = -9223372036854775808; print(-x);\n", tmp_path)
    exe = _compile(
        "let x = -9223372036854775808; print(-x);\n", tmp_path, filename=str(path)
    )
    run = _run_c(exe)
    assert run.returncode == 1
    assert run.stderr == f"error: integer overflow at {path}:1:37\n"


def test_int_overflow_wraps(tmp_path):
    # Documented divergence: the interpreter returns 2**63; the C wraps.
    assert (
        _compile_and_run("print(9223372036854775807 + 1);\n", tmp_path)
        == "-9223372036854775808\n"
    )


@pytest.mark.parametrize(
    "source",
    [
        pytest.param('let mut x = 1; x = "s";', id="type-changing-assign"),
        pytest.param("let x = 1; x = 2;", id="immutable-assign"),
        pytest.param("print(nope);", id="undefined-name"),
        pytest.param("fn f(a) { return a; } print(f(1, 2));", id="arity"),
        pytest.param("let x = 1; let x = 2;", id="redefinition"),
        pytest.param(
            'fn f(c) { if c { return 1; } return "s"; }', id="inconsistent-returns"
        ),
        pytest.param("print(1 + 2.5);", id="mixed-arithmetic"),
        pytest.param(
            'fn f(x) { return x + 1; } print(f("s"));', id="param-type-conflict"
        ),
        pytest.param("print(x); let x = 1;", id="use-before-def"),
        pytest.param("let x = x;", id="self-reference"),
        pytest.param("print(9223372036854775808);", id="int-out-of-range"),
        pytest.param("print(-9223372036854775809);", id="int-min-out-of-range"),
        pytest.param("fn f(a) { a = 2; return a; }", id="assign-to-param"),
        pytest.param("if 1 { print(1); }", id="non-bool-condition"),
        pytest.param("print(1 and true);", id="and-on-int"),
        pytest.param("print(1 + true);", id="type-mismatch"),
        pytest.param('print(1 == "a");', id="eq-mismatch"),
        pytest.param("let x = 1; print(x(2));", id="call-non-fn"),
        pytest.param("print(len(1));", id="len-bad-arg"),
        pytest.param('let s = "ab"; s[0] = "x";', id="string-immutable"),
        pytest.param("print((5)[0]);", id="cannot-index"),
        pytest.param("let x = 5; print(x.y);", id="member-non-module"),
        pytest.param("print(not 1);", id="not-on-int"),
        pytest.param("for x in 5 { print(x); }", id="for-over-int"),
        pytest.param("fn f() { return (5)?; } print(f());", id="try-non-result"),
        pytest.param("print(Err(1));", id="err-non-str"),
        pytest.param('print(range("a"));', id="range-bad-arg"),
        pytest.param('import "fs";\nprint(fs.list_dir("x"));', id="stdlib-fs-unsupported-member"),
        pytest.param('import "fs";\nprint(fs.write_text(1, "x"));', id="stdlib-fs-write-bad-path"),
        pytest.param('import "fs";\nprint(fs.write_text("a", 2));', id="stdlib-fs-write-bad-content"),
        pytest.param('import "fs";\nprint(fs.read_text());', id="stdlib-fs-read-arity"),
        pytest.param('import "fs";\nprint(fs.exists(1));', id="stdlib-fs-exists-bad-arg"),
        pytest.param('import "fs";\nprint(fs.exists("a", "b"));', id="stdlib-fs-exists-arity"),
        pytest.param('import "fs";\nimport "fs";', id="stdlib-fs-twice"),
        pytest.param('import "ai";', id="stdlib-ai"),
        pytest.param('import "hash";', id="stdlib-hash"),
        pytest.param('import "proc";', id="stdlib-proc"),
    ],
)
def test_unsupported_constructs_raise(source):
    with pytest.raises(CodegenError):
        generate(source)


def test_missing_import_raises(tmp_path):
    with pytest.raises(CodegenError, match="file not found"):
        generate(
            'import "missing.sky";\nprint(1);\n',
            filename=str(tmp_path / "main.sky"),
        )


def test_non_identifier_import_stem_raises(tmp_path):
    # The default alias is the file stem; a stem that is not an
    # identifier needs an explicit `as` alias.
    with pytest.raises(CodegenError, match="not an identifier"):
        generate(
            'import "no-such-file.sky";\nprint(1);\n',
            filename=str(tmp_path / "main.sky"),
        )


def test_circular_import_raises(tmp_path):
    (tmp_path / "a.sky").write_text('import "b.sky";\nfn fa() { return 1; }\n')
    (tmp_path / "b.sky").write_text('import "a.sky";\nfn fb() { return 2; }\n')
    with pytest.raises(CodegenError, match="circular"):
        generate(
            'import "a.sky";\nprint(a.fa());\n',
            filename=str(tmp_path / "main.sky"),
        )


def test_missing_module_member_raises(tmp_path):
    (tmp_path / "lib.sky").write_text("fn one() { return 1; }\n")
    with pytest.raises(CodegenError, match="has no binding"):
        generate(
            'import "lib.sky";\nprint(lib.two());\n',
            filename=str(tmp_path / "main.sky"),
        )


def test_module_fn_arity_raises(tmp_path):
    (tmp_path / "lib.sky").write_text("fn one() { return 1; }\n")
    with pytest.raises(CodegenError):
        generate(
            'import "lib.sky";\nprint(lib.one(1));\n',
            filename=str(tmp_path / "main.sky"),
        )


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


# ---------- native fs module (job #2552, first slice: fs.exists) ----------


def test_fs_exists_cross_check(tmp_path):
    present = tmp_path / "present.txt"
    present.write_text("x")
    missing = tmp_path / "missing.txt"
    source = (
        'import "fs";\n'
        f'print(fs.exists("{present}"));\n'
        f'print(fs.exists("{missing}"));\n'
        f'let r = fs.exists("{tmp_path}");\n'
        "print(is_ok(r));\n"
        "print(unwrap(r));\n"
        "fn both(a, b) {\n"
        "    let x = fs.exists(a)?;\n"
        "    let y = fs.exists(b)?;\n"
        "    return Ok(x and y);\n"
        "}\n"
        f'print(unwrap(both("{present}", "{missing}")));\n'
        f'print(unwrap(both("{present}", "{present}")));\n'
        "let f = fs.exists;\n"
        f'print(unwrap(f("{present}")));\n'
        "print(typeof(fs));\n"
    )
    _cross_check(source, tmp_path)


def test_fs_alias_cross_check(tmp_path):
    present = tmp_path / "p.txt"
    present.write_text("x")
    source = f'import "fs" as files;\nprint(unwrap(files.exists("{present}")));\n'
    _cross_check(source, tmp_path)


def test_fs_exists_runtime_type_trap_cross_check(tmp_path):
    # Through a variable the checker cannot see the argument type, so the
    # runtime traps with the interpreter's message.
    source = 'import "fs";\nlet f = fs.exists;\nlet xs = [1];\nprint(f(xs[0]));\n'
    _cross_check_trap(source, tmp_path)


def test_fs_exists_host_error_is_err(tmp_path):
    source = (
        'import "fs";\n'
        'let r = fs.exists("/tmp/__sky_vfs_refuse__");\n'
        "print(is_err(r));\n"
        "print(unwrap_err(r));\n"
    )
    assert _compile_and_run(source, tmp_path) == "true\nrefused: protected path\n"


def test_fs_hook_declared_only_when_imported(tmp_path):
    assert "sky_vfs_exists" not in generate("print(1);\n")
    c_source = generate('import "fs";\nprint(fs.exists("/"));\n')
    assert "extern int sky_vfs_exists(" in c_source
    _freestanding_compiles('import "fs";\nprint(fs.exists("/"));\n', tmp_path)


def test_fs_name_conflicts_raise():
    with pytest.raises(CodegenError, match="both a variable and a module"):
        generate('import "fs";\nlet fs = 1;\n')


# ---------- fs slice 2: read_text / write_text (job #2552) ----------


@pytest.fixture
def write_root(tmp_path, monkeypatch):
    root = tmp_path / "wroot"
    root.mkdir()
    monkeypatch.setenv("SKYNET_FS_WRITE_ROOT", str(root))
    return root


def test_fs_write_read_roundtrip_cross_check(tmp_path, write_root):
    target = write_root / "note.txt"
    source = (
        'import "fs";\n'
        f'print(fs.write_text("{target}", "hello\\nworld"));\n'
        f'print(unwrap(fs.exists("{target}")));\n'
        f'print(len(unwrap(fs.read_text("{target}"))));\n'
        f'print(unwrap(fs.read_text("{target}")));\n'
        f'print(fs.write_text("{target}", ""));\n'
        f'print(len(unwrap(fs.read_text("{target}"))));\n'
    )
    _cross_check(source, tmp_path)
    assert target.read_text() == ""


def test_fs_write_outside_root_cross_check(tmp_path, write_root):
    outside = tmp_path / "outside.txt"
    source = f'import "fs";\nprint(unwrap_err(fs.write_text("{outside}", "x")));\n'
    _cross_check(source, tmp_path)
    assert not outside.exists()


def test_fs_read_errors_cross_check(tmp_path, write_root):
    bad = tmp_path / "bad.txt"
    bad.write_bytes(b"ok \xff\xfe")
    source = (
        'import "fs";\n'
        f'print(unwrap_err(fs.read_text("{tmp_path / "missing.txt"}")));\n'
        f'print(unwrap_err(fs.read_text("{tmp_path}")));\n'
        f'print(unwrap_err(fs.read_text("{bad}")));\n'
    )
    _cross_check(source, tmp_path)


def test_fs_secret_paths_refused_cross_check(tmp_path, write_root):
    pem = tmp_path / "server.PEM"
    pem.write_text("not really a key")
    source = (
        'import "fs";\n'
        f'print(unwrap_err(fs.read_text("{pem}")));\n'
        f'print(unwrap_err(fs.exists("{pem}")));\n'
        f'print(unwrap_err(fs.write_text("{write_root / ".env"}", "A=1")));\n'
        f'print(unwrap_err(fs.write_text("{write_root / "my_apikey.txt"}", "x")));\n'
        f'print(unwrap_err(fs.read_text("{tmp_path / ".env.prod"}")));\n'
    )
    _cross_check(source, tmp_path)
    assert not (write_root / ".env").exists()


def test_fs_write_content_type_trap_cross_check(tmp_path, write_root):
    target = write_root / "t.txt"
    source = (
        'import "fs";\nlet w = fs.write_text;\nlet xs = [1];\n'
        f'print(w("{target}", xs[0]));\n'
    )
    _cross_check_trap(source, tmp_path)


def test_fs_slice2_freestanding_compiles(tmp_path):
    src = 'import "fs";\nprint(fs.read_text("/a"));\nprint(fs.write_text("/b", "c"));\n'
    c_source = generate(src)
    assert "extern int sky_vfs_read_text(" in c_source
    assert "extern int sky_vfs_write_text(" in c_source
    _freestanding_compiles(src, tmp_path)

