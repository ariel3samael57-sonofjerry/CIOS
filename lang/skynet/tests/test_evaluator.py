"""Evaluator tests for safety rules, control flow, closures, results, and imports."""

from __future__ import annotations

import io

import pytest

from skynet.errors import SkynetError
from skynet.evaluator import run_source
from skynet.repl import repl
from skynet.values import Unit, type_name


def run(source: str, **kwargs):
    filename = kwargs.pop("filename", "<test>")
    return run_source(source, filename=filename, **kwargs)


def printed(source: str, **kwargs) -> str:
    _value, output = run(source, **kwargs)
    return output


def failure(source: str, **kwargs) -> SkynetError:
    with pytest.raises(SkynetError) as caught:
        run(source, **kwargs)
    return caught.value


def test_arithmetic_and_display():
    assert printed("print(1 + 2 * 3); print((1 + 2) * 3);") == "7\n9\n"
    assert printed("print(7 / 2); print(7.0 / 2.0); print(1.0);") == "3\n3.5\n1.0\n"
    assert printed("print(7.5 % 2.0); print(-7.5 % 2.0);") == "1.5\n-1.5\n"
    assert printed("print(010); print(08); print(1e2);") == "10\n8\n100.0\n"
    value, output = run("1 + 2;")
    assert value == 3
    assert output == ""


def test_truncating_division_identity():
    source = """
    fn check(a, b) {
        print(a == (a / b) * b + (a % b));
        print(a / b);
        print(a % b);
    }
    check(7, 3);
    check(-7, 3);
    check(7, -3);
    check(-7, -3);
    """
    assert printed(source) == "\n".join(
        [
            "true",
            "2",
            "1",
            "true",
            "-2",
            "-1",
            "true",
            "-2",
            "1",
            "true",
            "2",
            "-1",
            "",
        ]
    )


def test_no_mixed_arithmetic_or_truthiness():
    err = failure("print(1 + 1.0);")
    assert err.message == "cannot apply '+' to int and float"
    err = failure("if 1 { print(1); }")
    assert err.message == "condition expects bool, got int"
    err = failure("print(true == 1);")
    assert err.message == "cannot compare bool and int"
    err = failure("print(true + 1);")
    assert "cannot apply '+'" in err.message
    assert printed("print(not false); print(true and false);") == "true\nfalse\n"


def test_logical_operators_short_circuit_and_require_bools():
    source = """
    fn boom() {
        print("boom");
        return true;
    }
    print(false and boom());
    print(true or boom());
    print(true and boom());
    """
    assert printed(source) == "false\ntrue\nboom\ntrue\n"
    err = failure("print(1 and 2);")
    assert err.message == "and expects bool, got int"
    assert printed("print(false and (1 == true));") == "false\n"


def test_division_by_zero_points_at_the_operator():
    source = "let x = 1 / 0;\n"
    err = failure(source)
    assert err.message == "division by zero"
    assert err.line == 1
    assert source.splitlines()[0][err.column - 1] == "/"
    assert err.format() == f"error: division by zero at <test>:1:{err.column}"


def test_bindings_are_immutable_unless_mut():
    source = "let x = 1;\nx = 2;\n"
    err = failure(source)
    assert err.message == "cannot assign to immutable binding 'x'"
    assert (err.line, err.column) == (2, 1)
    assert err.format() == "error: cannot assign to immutable binding 'x' at <test>:2:1"
    assert printed("let mut x = 1;\nx = x + 1;\nprint(x);") == "2\n"
    err = failure("print(missing);")
    assert err.message == "undefined name 'missing'"
    err = failure("let x = 1;\nlet x = 2;\n")
    assert err.message == "name 'x' is already defined in this scope"
    assert printed("let x = 1;\n{ let x = 2;\n print(x); }\nprint(x);") == "2\n1\n"
    assert printed("let mut x = 1;\n{ x = 4; }\nprint(x);") == "4\n"


def test_lists_are_mutable_containers_and_rebinding_is_not():
    assert printed("let xs = [1, 2];\nxs[0] = 9;\nprint(xs);") == "[9, 2]\n"
    err = failure("let xs = [1];\nxs = [2];\n")
    assert "immutable" in err.message
    assert printed("let mut xs = [1];\nxs = [2];\nprint(xs);") == "[2]\n"
    err = failure('let s = "ab";\ns[0] = "z";\n')
    assert err.message == "strings are immutable"
    assert printed('print("ab"[0]);') == "a\n"
    err = failure("let xs = [10, 20];\nprint(xs[true]);")
    assert err.message == "list index must be int"
    assert printed("let a = [1];\nlet b = [a, a];\nprint(b);") == "[[1], [1]]\n"
    assert printed("let xs = [];\npush(xs, xs);\nprint(xs == xs);\nprint(xs);") == "true\n[[...]]\n"


def test_maps_keep_bool_and_int_keys_apart():
    source = """
    let m = {"b": 1, "a": 2};
    m[1] = "one";
    m[true] = "yes";
    print(m);
    print(m[1]);
    print(m[true]);
    print(len(m));
    print(has(m, "b"));
    let missing = get(m, "nope");
    print(is_err(missing));
    print(unwrap_err(missing));
    print(unwrap(get(m, "a")));
    """
    assert printed(source) == "\n".join(
        [
            '{"b": 1, "a": 2, 1: "one", true: "yes"}',
            "one",
            "yes",
            "4",
            "true",
            "true",
            'missing key "nope"',
            "2",
            "",
        ]
    )
    err = failure('let m = {};\nprint(m["missing"]);')
    assert err.message == 'missing key "missing"'


def test_control_flow():
    assert printed(
        "let mut i = 0;\nwhile i < 3 {\n if i == 1 { i = i + 1; continue; }\n print(i);\n i = i + 1;\n}\n"
    ) == "0\n2\n"
    assert printed("for n in [1, 2, 3] {\n if n == 2 { break; }\n print(n);\n}\n") == "1\n"
    assert printed('for ch in "ab" { print(ch); }\n') == "a\nb\n"
    assert printed('let m = {"z": 1, "y": 2};\nfor k in m { print(k); }\n') == "z\ny\n"
    err = failure("for i in [1] { }\nprint(i);\n")
    assert err.message == "undefined name 'i'"
    assert printed("let i = 10;\nfor i in [1, 2] { print(i); }\nprint(i);") == "1\n2\n10\n"
    assert printed("print(range(3));\nprint(range(1, 4));\nprint(range(5, 1));") == "[0, 1, 2]\n[1, 2, 3]\n[]\n"


def test_for_in_iterates_a_snapshot():
    source = """
    let xs = [1, 2];
    for n in xs {
        push(xs, n);
        print(n);
    }
    print(len(xs));
    """
    assert printed(source) == "1\n2\n4\n"


def test_functions_recursion_and_closures():
    assert printed("fn fact(n) {\n if n == 0 { return 1; }\n return n * fact(n - 1);\n}\nprint(fact(5));") == "120\n"
    source = """
    let fact = fn(n) {
        if n == 0 { return 1; }
        return n * fact(n - 1);
    };
    print(fact(4));
    """
    assert printed(source) == "24\n"
    source = """
    fn even(n) {
        if n == 0 { return true; }
        return odd(n - 1);
    }
    fn odd(n) {
        if n == 0 { return false; }
        return even(n - 1);
    }
    print(even(4));
    print(odd(3));
    """
    assert printed(source) == "true\ntrue\n"
    source = """
    fn make_adder(n) {
        return fn(x) { return x + n; };
    }
    print(make_adder(5)(3));
    fn make_counter() {
        let mut n = 0;
        return fn() {
            n = n + 1;
            return n;
        };
    }
    let count = make_counter();
    print(count());
    print(count());
    """
    assert printed(source) == "8\n1\n2\n"
    source = """
    let mut fns = [];
    for i in [1, 2, 3] {
        push(fns, fn() { return i; });
    }
    print(fns[0]());
    print(fns[1]());
    print(fns[2]());
    """
    assert printed(source) == "1\n2\n3\n"
    err = failure("fn add(a, b) { return a + b; }\nadd(1);")
    assert err.message == "add expected 2 arguments, got 1"
    err = failure("let f = fn(x) { return x; };\nf();")
    assert err.message == "function expected 1 argument, got 0"


def test_parameters_are_immutable_and_calls_are_checked():
    err = failure("fn f(x) { x = 1; }\nf(0);")
    assert "immutable binding 'x'" in err.message
    err = failure("print(1());")
    assert err.message == "cannot call int"
    err = failure("len();")
    assert err.message == "len() expected 1 argument, got 0"
    assert err.line == 1


def test_results_and_try_operator():
    source = """
    fn divide(a, b) {
        if b == 0 { return Err("division by zero"); }
        return Ok(a / b);
    }
    fn show(a, b) {
        let q = divide(a, b)?;
        print(q);
        return Ok(q);
    }
    let good = show(10, 2);
    print(is_ok(good));
    let bad = divide(1, 0);
    if is_err(bad) { print(unwrap_err(bad)); }
    """
    assert printed(source) == "5\ntrue\ndivision by zero\n"
    err = failure('fn f() { return unwrap(Err("nope")); }\nf();')
    assert err.message == 'unwrap of Err("nope")'
    err = failure('print(Err(1));')
    assert err.message == "Err() expects a str, got int"
    err = failure("fn f() { return (1)?; }\nf();")
    assert err.message == "'?' expects a result, got int"
    assert printed('print(Ok(1) == Ok(1));\nprint(Ok(1) == Err("x"));') == "true\nfalse\n"
    err = failure('print(Ok(1) == Ok(true));')
    assert "cannot compare int and bool" in err.message


def test_builtins_and_conversions():
    assert printed('print(1, "x", true); print(); print(str("hi"));') == "1 x true\n\nhi\n"
    assert printed("print(int(-1.9)); print(int(1.9)); print(int(\"+3\")); print(float(\"1.5e1\"));") == "-1\n1\n3\n15.0\n"
    assert printed("print(typeof(1)); print(typeof(1.0)); print(typeof(true)); print(typeof(())); print(typeof(print));") == "int\nfloat\nbool\nunit\nfn\n"
    err = failure('int("12x");')
    assert err.message == 'invalid integer "12x"'
    err = failure("assert(false, \"nope\");")
    assert err.message == "nope"
    err = failure("assert(1);")
    assert err.message == "assert condition must be bool, got int"
    assert printed('let show = print;\nshow("hi");') == "hi\n"
    err = failure("print = 1;")
    assert err.message == "cannot assign to immutable binding 'print'"
    err = failure("fn f() { return f(); }\nf();")
    assert err.message == "recursion limit exceeded"


def test_comment_slash_slash_does_not_divide():
    source = "let x = 1 // not division\n;\nprint(x);\nprint(8 / 2);\n"
    assert printed(source) == "1\n4\n"


def test_import_exports_cache_and_lexical_scope(tmp_path):
    (tmp_path / "lib.sky").write_text(
        "print(\"loaded\");\nfn add(a, b) { return a + b; }\nlet answer = 40;\n",
        encoding="utf-8",
    )
    source = 'import "lib.sky" as lib;\nimport "lib.sky" as again;\nprint(again.add(lib.answer, 2));\n'
    assert printed(source, source_path=tmp_path / "main.sky") == "loaded\n42\n"

    (tmp_path / "hidden.sky").write_text("fn value() { return mystery; }\n", encoding="utf-8")
    err = failure(
        'let mystery = 1;\nimport "hidden.sky" as hidden;\nhidden.value();\n',
        source_path=tmp_path / "main.sky",
    )
    assert err.message == "undefined name 'mystery'"
    assert "hidden.sky" in (err.filename or "")

    (tmp_path / "items.sky").write_text("let items = [0];\n", encoding="utf-8")
    assert (
        printed(
            'import "items.sky" as items;\nitems.items[0] = 4;\nprint(items.items[0]);\n',
            source_path=tmp_path / "main.sky",
        )
        == "4\n"
    )


def test_nested_and_circular_imports(tmp_path):
    package = tmp_path / "pkg"
    package.mkdir()
    (package / "helper.sky").write_text("fn id(x) { return x; }\n", encoding="utf-8")
    (package / "util.sky").write_text(
        'import "helper.sky" as helper;\nfn go(x) { return helper.id(x); }\n',
        encoding="utf-8",
    )
    assert (
        printed(
            'import "pkg/util.sky" as util;\nprint(util.go(7));\n',
            source_path=tmp_path / "main.sky",
        )
        == "7\n"
    )
    (tmp_path / "a.sky").write_text('import "b.sky" as b;\n', encoding="utf-8")
    (tmp_path / "b.sky").write_text('import "a.sky" as a;\n', encoding="utf-8")
    err = failure('import "a.sky" as a;\n', source_path=tmp_path / "main.sky")
    assert err.message == "circular import of 'a.sky'"
    assert "b.sky" in (err.filename or "")


def test_bad_import_name_does_not_run_the_file(tmp_path):
    (tmp_path / "my-lib.sky").write_text('print("no");\n', encoding="utf-8")
    err = failure('import "my-lib.sky";\n', source_path=tmp_path / "main.sky")
    assert "not an identifier" in err.message
    (tmp_path / "let.sky").write_text('print("no");\nlet n = 1;\n', encoding="utf-8")
    err = failure('import "let.sky";\n', source_path=tmp_path / "main.sky")
    assert "not an identifier" in err.message


def test_error_inside_an_import_keeps_the_library_location(tmp_path):
    (tmp_path / "lib.sky").write_text("fn boom() {\n    let x = 1;\n    x = 2;\n}\n", encoding="utf-8")
    err = failure('import "lib.sky" as lib;\nlib.boom();\n', source_path=tmp_path / "main.sky")
    assert err.line == 3
    assert "immutable" in err.message
    assert err.filename is not None and err.filename.endswith("lib.sky")


def test_missing_import(tmp_path):
    err = failure('import "missing.sky" as missing;\n', source_path=tmp_path / "main.sky")
    assert err.message == "cannot import 'missing.sky': file not found"
    assert err.line == 1


def test_repl_remembers_bindings_and_reports_errors():
    stdout = io.StringIO()
    stderr = io.StringIO()
    code = repl(stdin=io.StringIO("let x =\n1;\nprint(x);\n"), stdout=stdout, stderr=stderr)
    assert code == 0
    assert stdout.getvalue() == "1\n"
    assert stderr.getvalue() == ""

    stdout = io.StringIO()
    stderr = io.StringIO()
    code = repl(stdin=io.StringIO("1 / 0;\nprint(1);\n"), stdout=stdout, stderr=stderr)
    assert code == 0
    assert stdout.getvalue() == "1\n"
    assert "division by zero" in stderr.getvalue()
    assert "<stdin>:" in stderr.getvalue()

    stdout = io.StringIO()
    code = repl(stdin=io.StringIO('"hi";\n'), stdout=stdout, stderr=io.StringIO())
    assert code == 0
    assert stdout.getvalue() == '"hi"\n'
    assert type_name(Unit()) == "unit"
