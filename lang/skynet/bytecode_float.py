"""Floating-point stack interpreter for Skynet bytecode, queue job #3483.

run_float(code) executes a list of op tuples: ("PUSH", x) pushes float(x);
("ADD",), ("SUB",), ("MUL",), ("DIV",) pop b then a and push a op b;
("NEG",) and ("SQRT",) are unary. It returns the final top of the stack as
a float. Errors: DIV by zero -> ZeroDivisionError; SQRT of a negative,
an unknown op, stack underflow, or empty code -> ValueError. Pure stdlib.
"""
import math

_BINARY = {
    "ADD": lambda a, b: a + b,
    "SUB": lambda a, b: a - b,
    "MUL": lambda a, b: a * b,
}


def _pop(stack, name):
    if not stack:
        raise ValueError(f"stack underflow at {name}")
    return stack.pop()


def run_float(code):
    if not code:
        raise ValueError("empty code")
    stack = []
    for op in code:
        if not isinstance(op, tuple) or not op:
            raise ValueError(f"bad instruction {op!r}")
        name = op[0]
        if name == "PUSH":
            if len(op) != 2:
                raise ValueError("PUSH needs one operand")
            stack.append(float(op[1]))
        elif name in _BINARY or name == "DIV":
            b = _pop(stack, name)
            a = _pop(stack, name)
            if name == "DIV":
                if b == 0.0:
                    raise ZeroDivisionError("division by zero")
                stack.append(a / b)
            else:
                stack.append(_BINARY[name](a, b))
        elif name == "NEG":
            stack.append(-_pop(stack, name))
        elif name == "SQRT":
            a = _pop(stack, name)
            if a < 0.0:
                raise ValueError("sqrt of negative")
            stack.append(math.sqrt(a))
        else:
            raise ValueError(f"unknown op {name!r}")
    if not stack:
        raise ValueError("stack underflow: nothing to return")
    return stack[-1]


def _raises(exc, code):
    try:
        run_float(code)
    except exc:
        return True
    return False


def _check(cond, what="self-test"):
    if not cond:
        raise AssertionError(what)


if __name__ == "__main__":
    _check(run_float([("PUSH", 3), ("PUSH", 4), ("ADD",)]) == 7.0)
    _check(run_float([("PUSH", 1), ("PUSH", 2), ("SUB",)]) == -1.0)
    _check(run_float([("PUSH", 9), ("SQRT",)]) == 3.0)
    _check(_raises(ZeroDivisionError, [("PUSH", 1), ("PUSH", 0), ("DIV",)]))
    _check(_raises(ValueError, [("PUSH", -1), ("SQRT",)]))
    _check(_raises(ValueError, [("PUSH", 1), ("POW",)]))
    _check(_raises(ValueError, [("PUSH", 1), ("ADD",)]))
    _check(_raises(ValueError, []))
    print("PASS")
