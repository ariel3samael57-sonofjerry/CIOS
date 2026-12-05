"""Tests for the Borg tree-walking interpreter (job #422)."""
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from borg.ast_nodes import (  # noqa: E402
    Assign, BinaryOp, Call, DeviceDecl, For, FunctionDef, Identifier,
    If, Literal, Return, While,
)
from borg.interpreter import BorgRuntimeError, Interpreter  # noqa: E402


def run(program, runtime=None, **kw):
    interp = Interpreter(runtime=runtime, **kw)
    return interp, interp.interpret(program)


def test_variables_and_arithmetic():
    interp, _ = run([
        Assign(Identifier("x"), Literal(6)),
        Assign(Identifier("y"), BinaryOp("*", Identifier("x"), Literal(7))),
    ])
    assert interp.globals.get("y") == 42


def test_if_and_while():
    interp, _ = run([
        Assign(Identifier("n"), Literal(0)),
        While(BinaryOp("<", Identifier("n"), Literal(3)),
              [Assign(Identifier("n"),
                      BinaryOp("+", Identifier("n"), Literal(1)))]),
        If(BinaryOp("==", Identifier("n"), Literal(3)),
           [Assign(Identifier("done"), Literal(True))],
           [Assign(Identifier("done"), Literal(False))]),
    ])
    assert interp.globals.get("n") == 3
    assert interp.globals.get("done") is True


def test_for_loop_and_builtin():
    interp, _ = run([
        Assign(Identifier("total"), Literal(0)),
        For(Identifier("i"), Call(Identifier("range"), [Literal(4)]),
            [Assign(Identifier("total"),
                    BinaryOp("+", Identifier("total"), Identifier("i")))]),
        Call(Identifier("print"), [Identifier("total")]),
    ])
    assert interp.globals.get("total") == 6
    assert interp.output == ["6"]


def test_functions_and_scoping():
    interp, result = run([
        FunctionDef("double", ["v"],
                    [Return(BinaryOp("*", Identifier("v"), Literal(2)))]),
        Assign(Identifier("v"), Literal(21)),
        Assign(Identifier("answer"),
               Call(Identifier("double"), [Identifier("v")])),
    ])
    assert interp.globals.get("answer") == 42
    assert interp.globals.get("v") == 21  # param did not leak


def test_device_call_via_runtime():
    class FakeRuntime:
        def has_device(self, name):
            return name == "temp"
        def call_device(self, name, *args):
            return 23.5
    interp, _ = run([
        DeviceDecl("temp", "sensor"),
        Assign(Identifier("t"), Call(Identifier("temp"), [])),
    ], runtime=FakeRuntime())
    assert interp.globals.get("t") == 23.5


def test_undefined_name_raises():
    with pytest.raises(BorgRuntimeError):
        run([Assign(Identifier("x"), Identifier("nope"))])


def test_step_limit_bounds_infinite_loop():
    with pytest.raises(BorgRuntimeError, match="step limit"):
        run([While(Literal(True), [Assign(Identifier("x"), Literal(1))])],
            max_steps=50)
