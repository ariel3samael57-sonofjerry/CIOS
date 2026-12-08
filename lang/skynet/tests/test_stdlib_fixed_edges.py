"""Edge-case test vectors for the Skynet fixed stdlib (queue job #3432).

Complements tests/test_stdlib_fixed.py (sqrt precision harness and the
rounding-direction basics) with boundary vectors: i64 limits, sign
combinations, exact-integer identities and the digit rules of format().
Every expected value is derived from the documented definitions in
STDLIB_FIXED.md (Q16.16, floor rounding), not copied from program output.
"""

from __future__ import annotations  # noqa: I001, RUF100

import pytest

from skynet.errors import SkynetError
from skynet.evaluator import run_source
from skynet.stdlib_fixed import ONE, fx_div, fx_format, fx_mul, fx_sqrt

I64_MAX = 9223372036854775807
FROM_INT_MAX = I64_MAX >> 16  # largest n with n << 16 in i64


def run(expr: str) -> str:
    _value, output = run_source(f'import "fixed";\nprint({expr});', filename="<edge>")
    return output.strip()


def fault(expr: str) -> str:
    with pytest.raises(SkynetError) as caught:
        run_source(f'import "fixed";\nprint({expr});', filename="<edge>")
    return str(caught.value)


def test_constants():
    assert run("fixed.ONE") == "65536"
    assert run("fixed.FRAC_BITS") == "16"


@pytest.mark.parametrize(("n", "expected"), [
    (0, 0), (1, 65536), (-3, -196608), (FROM_INT_MAX, FROM_INT_MAX * 65536),
])
def test_from_int(n, expected):
    assert run(f"fixed.from_int({n})") == str(expected)


def test_from_int_most_negative_value_is_exact():
    assert run(f"fixed.from_int({-FROM_INT_MAX - 1})") == str(-(I64_MAX + 1))


def test_from_int_overflow_boundary():
    assert "overflows i64" in fault(f"fixed.from_int({FROM_INT_MAX + 1})")
    assert "overflows i64" in fault(f"fixed.from_int({-FROM_INT_MAX - 2})")


@pytest.mark.parametrize(("x", "expected"), [
    (0, 0), (65535, 0), (65536, 1), (-1, -1), (-65536, -1), (-65537, -2),
])
def test_to_int_floors(x, expected):
    assert run(f"fixed.to_int({x})") == str(expected)


@pytest.mark.parametrize(("num", "den", "expected"), [
    (1, 2, 32768), (1, 3, 21845), (-1, 3, -21846), (1, -3, -21846), (-1, -3, 21845),
    (0, 7, 0), (5, 1, 5 * 65536),
])
def test_ratio_floors_for_every_sign_pair(num, den, expected):
    assert run(f"fixed.ratio({num}, {den})") == str(expected)
    assert expected == (num * ONE) // den  # the documented definition


@pytest.mark.parametrize(("a", "b"), [(0, 0), (2, 3), (-2, 3), (-4, -5), (181, 181), (-7, 1)])
def test_integer_valued_mul_div_are_exact(a, b):
    fa, fb = a * ONE, b * ONE
    assert fx_mul(fa, fb) == a * b * ONE
    assert run(f"fixed.mul({fa}, {fb})") == str(a * b * ONE)
    if b:
        assert fx_div(a * b * ONE, fb) == a * ONE


def test_mul_by_one_and_zero_are_identities():
    for x in (0, 1, -1, 65535, -65537, 123456789, -123456789):
        assert fx_mul(x, ONE) == x
        assert fx_mul(x, 0) == 0
        assert fx_div(x, ONE) == x


def test_mul_is_commutative_and_matches_floor_definition():
    for a, b in [(3, 5), (-3, 5), (-3, -5), (65535, 65537), (-65535, 65537)]:
        assert fx_mul(a, b) == fx_mul(b, a) == (a * b) >> 16


def test_i64_overflow_is_a_fault_not_a_wrap():
    assert "overflows i64" in fault(f"fixed.mul({I64_MAX}, {I64_MAX})")
    assert "overflows i64" in fault(f"fixed.div({I64_MAX}, 1)")
    assert "overflows i64" in fault(f"fixed.div({I64_MAX}, -1)")


def test_division_by_zero_and_tiny_divisors():
    assert "division by zero" in fault("fixed.div(65536, 0)")
    assert run("fixed.div(1, -65536)") == "-1"  # floor(-1/1) in Q16.16 units
    assert run("fixed.div(0, -65536)") == "0"


@pytest.mark.parametrize(("x", "expected"), [
    (0, 0), (1, 256), (ONE, ONE), (4 * ONE, 2 * ONE), (9 * ONE, 3 * ONE), (ONE // 4, ONE // 2),
])
def test_sqrt_exact_squares(x, expected):
    assert fx_sqrt(x) == expected
    assert run(f"fixed.sqrt({x})") == str(expected)


def test_sqrt_floor_just_below_and_above_a_square():
    for root in (2, 3, 10, 1000):
        sq = root * root * ONE
        assert fx_sqrt(sq) == root * ONE
        assert fx_sqrt(sq - 1) == root * ONE - 1  # strictly below the next ulp up
        assert fx_sqrt(sq + 1) == root * ONE


@pytest.mark.parametrize(("x", "digits", "expected"), [
    (0, 0, "0"), (65535, 0, "0"), (ONE, 0, "1"), (3 * ONE // 2, 0, "1"),
    (3 * ONE // 2, 1, "1.5"), (ONE // 4, 2, "0.25"), (ONE // 3, 4, "0.3333"),
    (-2 * ONE, 9, "-2.000000000"), (1, 9, "0.000015258"), (ONE, 3, "1.000"),
])
def test_format_digits_truncate(x, digits, expected):
    assert fx_format(x, digits) == expected
    assert run(f"fixed.format({x}, {digits})") == expected


def test_format_digit_range():
    assert "digits" in fault("fixed.format(1, 10)")
    assert "digits" in fault("fixed.format(1, -1)")
