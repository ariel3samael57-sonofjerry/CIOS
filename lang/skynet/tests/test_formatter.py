"""Tests for the Skynet formatter (skynet.formatter)."""

from __future__ import annotations

import pytest

from skynet.cli import main as cli_main
from skynet.errors import SkynetError
from skynet.evaluator import run_source
from skynet.formatter import format_sky, is_formatted

ROOT = __import__("pathlib").Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"
JOBS = ROOT / "jobs"


def _printed(source: str) -> str:
    return run_source(source, filename="<test>")[1]


def test_spacing_and_operators():
    assert format_sky("let x=1+2;") == "let x = 1 + 2;\n"
    assert format_sky("let y=a*b-c/d%e;") == "let y = a * b - c / d % e;\n"
    assert format_sky("if a==b and c!=d or e<=f { print(1); }") == (
        "if a == b and c != d or e <= f {\n    print(1);\n}\n"
    )
    assert format_sky("print( f( 1,2 ) );") == "print(f(1, 2));\n"


def test_blocks_and_else_if():
    assert format_sky(
        "if x { print(1); } else if y { print(2); } else { print(3); }"
    ) == (
        "if x {\n"
        "    print(1);\n"
        "} else if y {\n"
        "    print(2);\n"
        "} else {\n"
        "    print(3);\n"
        "}\n"
    )
    # `else` on the next line joins the `}`.
    assert format_sky("if x {\n print(1);\n}\nelse {\n print(2);\n}") == (
        "if x {\n    print(1);\n} else {\n    print(2);\n}\n"
    )


def test_nested_blocks_indent():
    assert format_sky("while i<3 { if i==1 { print(i); } i=i+1; }") == (
        "while i < 3 {\n"
        "    if i == 1 {\n"
        "        print(i);\n"
        "    }\n"
        "    i = i + 1;\n"
        "}\n"
    )


def test_bare_block_is_a_block():
    assert format_sky("{ let x = 1; print(x); }") == (
        "{\n    let x = 1;\n    print(x);\n}\n"
    )


def test_fn_expressions_and_semi_after_brace():
    assert format_sky("let f = fn(x){return x+1;};") == (
        "let f = fn(x) {\n    return x + 1;\n};\n"
    )
    assert format_sky("let x = fn(a) { return a; }(3);") == (
        "let x = fn(a) {\n    return a;\n}(3);\n"
    )
    assert format_sky("let fs=[fn(){return 1;},fn(){return 2;}];") == (
        "let fs = [fn() {\n"
        "        return 1;\n"
        "    }, fn() {\n"
        "        return 2;\n"
        "    }];\n"
    )


def test_map_literals():
    assert format_sky('let m={"a":1,"b":2,};') == 'let m = { "a": 1, "b": 2, };\n'
    assert format_sky('let m = {"a": {"b": 1}};') == 'let m = { "a": { "b": 1 } };\n'
    assert format_sky("let m = {};") == "let m = {};\n"
    assert format_sky(
        'let rec = {\n    "name": name,\n    "v": 1,\n};\n'
    ) == 'let rec = {\n    "name": name,\n    "v": 1,\n};\n'


def test_unary_minus_and_try():
    assert format_sky("let x=-1; let y=2 - -1; let z=-(1+2);") == (
        "let x = -1;\nlet y = 2 - -1;\nlet z = -(1 + 2);\n"
    )
    assert format_sky("let q = divide(a, b)?;") == "let q = divide(a, b)?;\n"
    assert format_sky("if not x { print(1); }") == "if not x {\n    print(1);\n}\n"


def test_index_and_member():
    assert format_sky('let v = xs[0][1]; let w = m["k"].field;') == (
        'let v = xs[0][1];\nlet w = m["k"].field;\n'
    )


def test_import():
    assert format_sky('import "fs" as fs;') == 'import "fs" as fs;\n'


def test_comments_preserved():
    source = (
        "// header\n"
        "\n"
        "let x = 1; // trailing\n"
        "// standalone\n"
        "let y = 2;\n"
        "// tail\n"
    )
    assert format_sky(source) == source
    # A comment between `}` and `else` keeps them on separate lines.
    assert format_sky(
        "if x {\n    print(1);\n}\n// note\nelse {\n    print(2);\n}\n"
    ) == "if x {\n    print(1);\n}\n// note\nelse {\n    print(2);\n}\n"
    # A comment inside an expression is never dropped.
    assert format_sky("let x = 1 +\n    // c\n    2;") == "let x = 1 +\n// c\n2;\n"
    # A comment in an otherwise empty block survives.
    assert format_sky("fn f() {\n    // nothing here\n}\n") == (
        "fn f() {\n    // nothing here\n}\n"
    )


def test_block_comments_preserved():
    assert format_sky("/* lead */\nlet x = 1;\n") == "/* lead */\nlet x = 1;\n"
    # A block comment on the same line as code moves to the end of the line.
    assert format_sky("/* lead */ let x = 1;") == "let x = 1; /* lead */\n"
    assert format_sky("let x = /* c */ 1;") == "let x = 1; /* c */\n"
    assert format_sky("let x = 1; /* multi\nline */\nlet y = 2;") == (
        "let x = 1;\n/* multi\nline */\nlet y = 2;\n"
    )
    assert format_sky("/* only */\n") == "/* only */\n"


def test_comment_lookalikes_inside_strings():
    assert format_sky('print("// not a comment");') == 'print("// not a comment");\n'
    assert format_sky('print("/* nope */");') == 'print("/* nope */");\n'


def test_string_escapes_round_trip():
    assert format_sky('print("a\\n\\t\\"b\\\\");') == 'print("a\\n\\t\\"b\\\\");\n'


def test_blank_lines_collapse():
    assert format_sky("let x = 1;\n\n\n\nlet y = 2;") == "let x = 1;\n\nlet y = 2;\n"
    assert format_sky("fn f() {\n\n    print(1);\n\n}\n") == "fn f() {\n    print(1);\n}\n"


def test_multiline_calls_and_lists_keep_breaks():
    assert format_sky("print(\n    1,\n    2,\n);") == "print(\n    1,\n    2,\n);\n"
    assert format_sky("let xs = [\n1,\n2,\n];") == "let xs = [\n    1,\n    2,\n];\n"


def test_semicolon_on_next_line():
    assert format_sky("let x = 1\n;") == "let x = 1;\n"
    assert format_sky("let x = 1 // c\n;") == "let x = 1 // c\n;\n"


def test_empty_and_comment_only():
    assert format_sky("") == "\n"
    assert format_sky("// just a comment\n") == "// just a comment\n"
    assert format_sky("   \n  \n") == "\n"


def test_crlf_normalized():
    assert format_sky("let x = 1;\r\nlet y = 2;\r\n") == "let x = 1;\nlet y = 2;\n"


def test_invalid_input_raises():
    with pytest.raises(SkynetError):
        format_sky('print("unterminated);')
    with pytest.raises(SkynetError):
        format_sky("let x = @;")


def test_is_formatted():
    assert is_formatted("let x = 1;\n")
    assert not is_formatted("let x=1;")


def test_formatting_preserves_semantics():
    messy = "fn f(a,b){if b==0{return 0;} return a/b;} print(f(7,2));print(f(7,0));"
    assert _printed(messy) == _printed(format_sky(messy)) == "3\n0\n"


def test_shipped_sources_are_canonical_and_idempotent():
    files = sorted(EXAMPLES.glob("*.sky")) + sorted(JOBS.glob("*.sky"))
    assert files, "expected .sky sources under examples/ and jobs/"
    for path in files:
        source = path.read_text()
        formatted = format_sky(source, str(path))
        assert formatted == source, f"{path} is not canonical"
        assert format_sky(formatted, str(path)) == formatted


def test_cli_stdout_and_check(tmp_path, capsys):
    messy = tmp_path / "messy.sky"
    messy.write_text("let x=1;")
    assert cli_main(["fmt", str(messy)]) == 0
    assert capsys.readouterr().out == "let x = 1;\n"
    assert cli_main(["fmt", "--check", str(messy)]) == 1
    assert "needs formatting" in capsys.readouterr().err
    clean = tmp_path / "clean.sky"
    clean.write_text("let x = 1;\n")
    assert cli_main(["fmt", "--check", str(clean)]) == 0


def test_cli_write(tmp_path):
    target = tmp_path / "w.sky"
    target.write_text("let x=1;")
    assert cli_main(["fmt", "-w", str(target)]) == 0
    assert target.read_text() == "let x = 1;\n"
    # Second run is a no-op.
    assert cli_main(["fmt", "--write", str(target)]) == 0
    assert target.read_text() == "let x = 1;\n"


def test_cli_errors(tmp_path, capsys):
    assert cli_main(["fmt"]) == 2
    assert cli_main(["fmt", str(tmp_path / "missing.sky")]) == 2
    bad = tmp_path / "bad.sky"
    bad.write_text('print("unterminated);')
    assert cli_main(["fmt", str(bad)]) == 1
    assert "unterminated string" in capsys.readouterr().err
    clean = tmp_path / "clean.sky"
    clean.write_text("let x = 1;\n")
    assert cli_main(["fmt", "--check", "--write", str(clean)]) == 2
