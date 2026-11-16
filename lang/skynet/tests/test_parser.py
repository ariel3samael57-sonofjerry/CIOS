"""Parser tests: grammar shape and syntax errors with locations."""

from __future__ import annotations

import pytest

from skynet.ast import (
    Assign,
    Binary,
    Block,
    BoolLit,
    Call,
    ExprStmt,
    FnExpr,
    FnStmt,
    For,
    If,
    Import,
    Index,
    Let,
    ListLit,
    MapLit,
    UnitLit,
    While,
)
from skynet.errors import Incomplete, SkynetError
from skynet.parser import parse_source


def _parse(source: str):
    return parse_source(source, "<test>")


def test_precedence_binds_product_tighter_than_sum():
    program = _parse("1 + 2 * 3;")
    expr = program.statements[0].expr
    assert isinstance(expr, Binary)
    assert expr.op == "+"
    assert isinstance(expr.left.value, int) or expr.left.value == 1
    assert isinstance(expr.right, Binary)
    assert expr.right.op == "*"


def test_and_binds_tighter_than_or_and_not_binds_tighter_than_comparison():
    program = _parse("true or false and false;")
    expr = program.statements[0].expr
    assert expr.op == "or"
    assert expr.right.op == "and"
    program = _parse("not true == false;")
    expr = program.statements[0].expr
    assert isinstance(expr, Binary) is False
    from skynet.ast import Unary

    assert isinstance(expr, Unary)
    assert expr.op == "not"
    assert isinstance(expr.expr, Binary)
    assert expr.expr.op == "=="


def test_let_mut_fn_if_while_for_and_import():
    program = _parse(
        "\n".join(
            [
                'import "lib.sky" as lib;',
                "let x = 1;",
                "let mut y = 2;",
                "fn add(a, b) { return a + b; }",
                "if x < y { y = x; } else if x == y { print(x); } else { print(y); }",
                "while x < 3 { x = x + 1; }",
                "for item in [1, 2,] { print(item); }",
                "",
            ]
        )
    )
    assert isinstance(program.statements[0], Import)
    assert program.statements[0].alias == "lib"
    assert program.statements[0].path == "lib.sky"
    assert isinstance(program.statements[1], Let)
    assert program.statements[1].mutable is False
    assert isinstance(program.statements[2], Let)
    assert program.statements[2].mutable is True
    assert isinstance(program.statements[3], FnStmt)
    assert program.statements[3].params == ["a", "b"]
    assert isinstance(program.statements[4], If)
    assert isinstance(program.statements[4].else_branch, If)
    assert isinstance(program.statements[5], While)
    assert isinstance(program.statements[6], For)


def test_function_expression_list_map_unit_and_index_assignment():
    program = _parse('let f = fn(x,) { return x; };')
    assert isinstance(program.statements[0].expr, FnExpr)
    program = _parse('let m = {"a": 1, "b": 2,}; let xs = [1, 2,]; xs[0] = 3; ();')
    assert isinstance(program.statements[0].expr, MapLit)
    assert len(program.statements[0].expr.entries) == 2
    assert isinstance(program.statements[1].expr, ListLit)
    assert isinstance(program.statements[2], Assign)
    assert isinstance(program.statements[2].target, Index)
    assert isinstance(program.statements[3].expr, UnitLit)


def test_block_statement_is_not_a_map():
    program = _parse("{ let x = 1; }")
    assert isinstance(program.statements[0], Block)
    program = _parse("let m = {};")
    assert isinstance(program.statements[0].expr, MapLit)
    assert program.statements[0].expr.entries == []


def test_missing_semicolon_is_incomplete_at_eof():
    with pytest.raises(Incomplete) as caught:
        _parse("let x = 1")
    err = caught.value
    assert "expected ';'" in err.message
    assert err.line == 1
    assert err.format() == "error: expected ';', found end of input at <test>:1:10"


def test_rejected_syntax():
    cases = [
        ("break;", "break outside of a loop"),
        ("continue;", "continue outside of a loop"),
        ("return 1;", "return outside of a function"),
        ("fn f() { break; }", "break outside of a loop"),
        ("while true { fn f() { break; } }", "break outside of a loop"),
        ("let x = 1 == 2 == 3;", "chained comparison is not allowed"),
        ('fn f() { import "a.sky"; }', "import is only allowed at the top level"),
        ("g()?;", "'?' outside of a function"),
        ("fn f(a, a) { return a; }", "duplicate parameter 'a'"),
        ("f()[0] = 1;", "invalid assignment target"),
        ("obj.field = 1;", "invalid assignment target"),
        ("let x = ;", "expected expression, found ';'"),
    ]
    for source, message in cases:
        with pytest.raises(SkynetError) as caught:
            _parse(source)
        assert caught.value.message == message, source
        assert caught.value.line is not None
        assert caught.value.column is not None


def test_question_mark_is_legal_inside_a_function():
    program = _parse("fn f() { return g()?; }")
    body = program.statements[0].body.statements[0].expr
    from skynet.ast import TryOp

    assert isinstance(body, TryOp)


def test_call_and_bool_literals():
    program = _parse("print(true, false);")
    call = program.statements[0].expr
    assert isinstance(call, Call)
    assert isinstance(call.args[0], BoolLit)
    assert call.args[0].value is True
    assert call.args[1].value is False


def test_expr_statement_requires_a_semicolon_after_a_block_call():
    program = _parse("fn(x) { return x; };")
    assert isinstance(program.statements[0], ExprStmt)
    assert isinstance(program.statements[0].expr, FnExpr)
