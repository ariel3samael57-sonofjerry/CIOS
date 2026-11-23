"""Tests for the Skynet static checker (skynet.checker)."""

from __future__ import annotations

from pathlib import Path

import pytest

from skynet.checker import CheckError, CheckResult, check_file, check_source
from skynet.cli import main as cli_main
from skynet.codegen import CodegenError, generate

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"


def _messages(result: CheckResult) -> list[str]:
    return [issue.message for issue in result.issues]


def test_clean_scalar_program():
    result = check_source(
        "fn add(a, b) {\n"
        "    return a + b;\n"
        "}\n"
        "let mut total = 0;\n"
        "for i in range(1, 4) {\n"
        "    total = total + add(i, 1);\n"
        "}\n"
        "print(total);\n"
    )
    assert result.ok
    assert result.issues == []


def test_clean_examples():
    for name in ("hello.sky", "fizzbuzz.sky"):
        assert check_file(EXAMPLES / name).ok, name


def test_assignment_type_mismatch():
    result = check_source('let mut x = 1;\nx = "s";\n', "t.sky")
    assert _messages(result) == ["cannot assign str to 'x' of type i64"]
    issue = result.issues[0]
    assert (issue.line, issue.column, issue.filename) == (2, 1, "t.sky")
    assert issue.format() == (
        "error: cannot assign str to 'x' of type i64 at t.sky:2:1"
    )


def test_int_float_mixing():
    result = check_source("let x = 1 + 1.5;\n")
    assert _messages(result) == ["cannot apply '+' to i64 and f64"]


def test_non_bool_condition():
    result = check_source("if 1 {\n    print(1);\n}\n")
    assert _messages(result) == ["condition must be bool, got i64"]


def test_undefined_name():
    result = check_source("print(nope);\n")
    assert _messages(result) == ["undefined name 'nope'"]


def test_wrong_arity_and_unknown_function():
    result = check_source("fn f(a) {\n    return a;\n}\nprint(f(1, 2));\n")
    assert _messages(result) == ["'f' takes 1 argument(s), got 2"]
    result = check_source("print(missing(1));\n")
    assert _messages(result) == ["undefined function 'missing'"]


def test_return_type_mismatch():
    result = check_source(
        'fn f(x) {\n    if x == 1 {\n        return 1;\n    }\n    return "s";\n}\n'
    )
    assert _messages(result) == ["function 'f' returns both i64 and str"]


def test_parameter_used_at_two_types():
    result = check_source(
        'fn id(x) {\n    return x;\n}\nlet a = id(1);\nlet b = id("s");\n'
    )
    assert _messages(result) == ["parameter 'x' of 'id' is used as both i64 and str"]


def test_assign_to_immutable():
    result = check_source("let x = 1;\nx = 2;\n")
    assert _messages(result) == ["cannot assign to immutable binding 'x'"]


def test_syntax_error_is_an_issue():
    result = check_source("let x = ;\n", "bad.sky")
    assert len(result.issues) == 1
    assert result.issues[0].filename == "bad.sky"
    assert result.issues[0].line == 1


def test_duplicate_definition_is_an_issue():
    result = check_source("fn f() {\n}\nfn f() {\n}\n")
    assert _messages(result) == ["function 'f' is already defined"]


def test_multiple_issues_collected_and_deduplicated():
    result = check_source(
        "fn bad1(x) {\n"
        "    return x + true;\n"
        "}\n"
        "fn bad2(y) {\n"
        "    return y + true;\n"
        "}\n"
        "let mut n = 1;\n"
        'n = "s";\n'
    )
    assert _messages(result) == [
        "cannot apply '+' to bool",
        "cannot apply '+' to bool",
        "cannot assign str to 'n' of type i64",
    ]
    lines = [issue.line for issue in result.issues]
    assert lines == [2, 5, 8]


def test_no_cascade_from_poisoned_function():
    # bad() is inconsistent; its caller must not gain a spurious issue.
    result = check_source(
        'fn bad(x) {\n'
        "    if x == 1 {\n"
        "        return 1;\n"
        '    }\n'
        '    return "s";\n'
        "}\n"
        "let y = bad(1);\n"
        "print(y);\n"
    )
    assert _messages(result) == ["function 'bad' returns both i64 and str"]


def test_checker_agrees_with_codegen():
    programs = [
        "let x = 1;\nprint(x);\n",
        "fn f(a) {\n    return a * 2;\n}\nprint(f(21));\n",
        "let mut x = 1;\nx = true;\n",
        "print(nope);\n",
        "fn f(a) {\n    return a;\n}\nprint(f(1, 2));\n",
    ]
    for source in programs:
        checked = check_source(source)
        try:
            generate(source)
            generated_ok = True
        except CodegenError:
            generated_ok = False
        assert checked.ok == generated_ok, source
        if not checked.ok:
            assert len(checked.issues) >= 1


def test_codegen_still_raises_codegen_error():
    with pytest.raises(CodegenError):
        generate("let mut x = 1;\nx = true;\n")
    assert issubclass(CodegenError, CheckError)


def test_cli_check_clean_file(tmp_path, capsys):
    target = tmp_path / "ok.sky"
    target.write_text("let x = 1;\nprint(x);\n")
    assert cli_main(["check", str(target)]) == 0
    assert capsys.readouterr().err == ""


def test_cli_check_bad_file(tmp_path, capsys):
    target = tmp_path / "bad.sky"
    target.write_text("let mut x = 1;\nx = true;\n")
    assert cli_main(["check", str(target)]) == 1
    err = capsys.readouterr().err
    assert "cannot assign bool to 'x' of type i64" in err
    assert str(target) in err


def test_cli_check_errors(tmp_path):
    assert cli_main(["check"]) == 2
    assert cli_main(["check", str(tmp_path / "missing.sky")]) == 2
