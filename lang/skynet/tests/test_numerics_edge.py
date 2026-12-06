"""Numerics edge cases for the Skynet reference interpreter (job #2548).

Each case pins behaviour stated in SPEC.md ("Types and values", "Faults",
"Limits", the int()/float() builtins) so a regression or a future backend
divergence shows up as a failing test.
"""

from __future__ import annotations

import pytest

from skynet.errors import SkynetError
from skynet.evaluator import run_source

I64_MAX = 9223372036854775807
I64_MIN = -I64_MAX - 1


def out(source: str) -> str:
    _value, output = run_source(source, filename="<numerics>")
    return output


def fault(source: str) -> str:
    with pytest.raises(SkynetError) as caught:
        run_source(source, filename="<numerics>")
    return str(caught.value)


# --- integers: unbounded in the reference interpreter (SPEC "Limits") -------

@pytest.mark.parametrize("expr,expected", [
    (f"{I64_MAX} + 1", I64_MAX + 1),
    (f"-{I64_MAX} - 1 - 1", I64_MIN - 1),
    ("3000000000 * 3000000000", 9 * 10**18),
    (f"-({I64_MIN})", -I64_MIN),
    (f"({I64_MIN}) / -1", -I64_MIN),
])
def test_int_does_not_wrap(expr, expected):
    assert out(f"print({expr});") == f"{expected}\n"


@pytest.mark.parametrize("a,b", [
    (7, 3), (-7, 3), (7, -3), (-7, -3), (1, 7), (-1, 7), (I64_MIN, 7), (I64_MAX, -2),
])
def test_int_division_truncates_and_keeps_identity(a, b):
    q = abs(a) // abs(b) * (-1 if (a < 0) != (b < 0) else 1)
    r = a - b * q
    assert out(f"print(({a}) / ({b})); print(({a}) % ({b}));") == f"{q}\n{r}\n"
    assert out(f"print(({a}) == (({a}) / ({b})) * ({b}) + (({a}) % ({b})));") == "true\n"


@pytest.mark.parametrize("src,msg", [
    ("print(5 / 0);", "division by zero"),
    ("print(5 % 0);", "modulo by zero"),
    ("print(0 / 0);", "division by zero"),
])
def test_int_zero_divisor_faults(src, msg):
    assert msg in fault(src)


# --- floats: IEEE-754 binary64, non-finite results fault -----------------

@pytest.mark.parametrize("src", [
    "print(1e308 * 10.0);",
    "print(-1e308 * 10.0);",
    "print(1e308 + 1e308);",
    "print(-1e308 - 1e308);",
])
def test_float_overflow_faults(src):
    assert "not finite" in fault(src)


@pytest.mark.parametrize("src,msg", [
    ("print(5.0 / 0.0);", "division by zero"),
    ("print(0.0 / 0.0);", "division by zero"),
    ("print(5.0 % 0.0);", "modulo by zero"),
    ("print(1.0 / -0.0);", "division by zero"),
])
def test_float_zero_divisor_faults(src, msg):
    assert msg in fault(src)


def test_float_literal_out_of_range_is_rejected():
    assert "invalid number" in fault("print(1e400);")


@pytest.mark.parametrize("src,expected", [
    ("print(0.1 + 0.2);", "0.30000000000000004\n"),
    ("print(-0.0);", "-0.0\n"),
    ("print(0.0 * -1.0);", "-0.0\n"),
    ("print(1e-320);", "1e-320\n"),          # subnormal is finite
    ("print(5e-324 / 2.0);", "0.0\n"),       # underflow to zero is not a fault
    ("print(1.0e16);", "1e+16\n"),
    ("print(9007199254740993.0);", "9007199254740992.0\n"),  # 2**53 + 1 rounds
    ("print(-5.5 % 2.0);", "-1.5\n"),        # remainder takes dividend sign
    ("print(5.5 % -2.0);", "1.5\n"),
])
def test_float_edge_values(src, expected):
    assert out(src) == expected


def test_negative_zero_equals_zero():
    assert out("print(-0.0 == 0.0); print(-0.0 < 0.0);") == "true\nfalse\n"


# --- no implicit int/float mixing -----------------------------------------

@pytest.mark.parametrize("src,msg", [
    ("print(1 + 1.0);", "cannot apply '+' to int and float"),
    ("print(2.0 * 3);", "cannot apply '*' to float and int"),
    ("print(1 / 2.0);", "cannot apply '/' to int and float"),
    ("print(1 < 1.0);", "cannot compare int and float"),
    ("print(1 == 1.0);", "cannot compare int and float"),
    ("print(-true);", "unary '-' expects int or float"),
])
def test_mixed_types_fault(src, msg):
    assert msg in fault(src)


# --- conversions ----------------------------------------------------------

@pytest.mark.parametrize("src,expected", [
    ("print(int(3.9)); print(int(-3.9));", "3\n-3\n"),
    ("print(int(-0.5));", "0\n"),
    ("print(float(10)); print(float(-2));", "10.0\n-2.0\n"),
    ('print(int("-12")); print(int("+0"));', "-12\n0\n"),
    ('print(float("2.5e-3"));', "0.0025\n"),
    (f"print(float({2**53}));", "9007199254740992.0\n"),
])
def test_conversions(src, expected):
    assert out(src) == expected


def test_int_of_large_float_is_exact():
    assert out("print(int(1e300));") == f"{int(1e300)}\n"


@pytest.mark.parametrize("src,msg", [
    ('print(int(" 7"));', "invalid integer"),
    ('print(int("1e3"));', "invalid integer"),
    ('print(int("1.0"));', "invalid integer"),
    ('print(float("nan"));', "invalid float"),
    ('print(float("inf"));', "invalid float"),
    ('print(float("1e309"));', "invalid float"),
    ("print(int(true));", "cannot convert bool to int"),
    (f"print(float({10**400}));", "too large to convert to float"),
])
def test_conversion_faults(src, msg):
    assert msg in fault(src)
