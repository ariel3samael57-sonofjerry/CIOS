"""Unit-test harness for the dimensional units checker (queue job #3485).

Drives lang/skynet/units_checker.py: parse_unit, multiply_units,
divide_units and dims_equal. The checker is a stub, so the harness has two
parts. The plain tests pin the behaviour that is correct today. The
`known_gap` tests state what a unit checker must do and fail today; they are
strict xfails, so when someone fixes the checker the test turns into an
error and the marker has to be removed, which keeps this file honest.
"""

from __future__ import annotations  # noqa: I001, RUF100

import pytest

import units_checker as uc

known_gap = pytest.mark.xfail(strict=True, raises=AssertionError,
                              reason="units_checker silently accepts malformed units")


@pytest.mark.parametrize(("expr", "expected"), [
    ("", {}),
    ("m", {"m": 1}),
    ("m*m", {"m": 2}),
    ("m^2", {"m": 2}),
    ("m^-2", {"m": -2}),
    ("kg*m/s^2", {"kg": 1, "m": 1, "s": -2}),
    ("kg*m^2/s^2", {"kg": 1, "m": 2, "s": -2}),
    ("m/s/s", {"m": 1, "s": -2}),          # '/' applies to the next factor only
    ("m/s*s", {"m": 1}),                    # '*' resets the sign: (m/s)*s == m
    ("m*s/m", {"s": 1}),                    # exponents cancel and are dropped
    ("m^0", {}),
    ("/s", {"s": -1}),
    ("1/s", {"s": -1}),                     # the literal 1 is ignored
    (" m / s ^ 2 ", {"m": 1, "s": -2}),     # spaces are ignored
])
def test_parse_unit(expr, expected):
    assert uc.parse_unit(expr) == expected


@pytest.mark.parametrize(("a", "b", "expected"), [
    ("m", "m", "m^2"),
    ("m", "s", "m*s"),
    ("m/s", "s", "m"),
    ("m/s", "m/s", "m^2/s^2"),
    ("kg*m", "s^-2*m", "kg*m^2/s^2"),
    ("m", "1/m", ""),                       # dimensionless result is ""
    ("", "", ""),
])
def test_multiply_units(a, b, expected):
    assert uc.multiply_units(a, b) == expected


@pytest.mark.parametrize(("a", "b", "expected"), [
    ("m^2", "m", "m"),
    ("m", "m", ""),
    ("", "s", "/s"),
    ("kg*m^2", "s^2*kg", "m^2/s^2"),
    ("m", "s", "m/s"),
])
def test_divide_units(a, b, expected):
    assert uc.divide_units(a, b) == expected


def test_multiply_then_divide_round_trips():
    for a, b in [("m", "s"), ("kg*m/s^2", "m"), ("m^2", "m^2"), ("", "kg")]:
        assert uc.dims_equal(uc.divide_units(uc.multiply_units(a, b), b), a)


@pytest.mark.parametrize(("a", "b", "equal"), [
    ("m/s", "m*s^-1", True),
    ("m/s", "m/s^1", True),
    ("m*s", "s*m", True),
    ("", "", True),
    ("m", "s", False),
    ("m", "m^2", False),
    ("m/s", "s/m", False),
    ("kg*m/s^2", "kg*m^2/s^2", False),
])
def test_dims_equal(a, b, equal):
    assert uc.dims_equal(a, b) is equal


def test_multiplication_is_commutative_and_associative_in_dimensions():
    a, b, c = "kg*m", "s^-2", "m/s"
    assert uc.multiply_units(a, b) == uc.multiply_units(b, a)
    assert uc.multiply_units(uc.multiply_units(a, b), c) == uc.multiply_units(a, uc.multiply_units(b, c))


def test_canonical_output_is_sorted_and_stable():
    assert uc.multiply_units("s^-1", "kg*a") == "a*kg/s"
    assert uc.multiply_units("a*kg/s", "") == "a*kg/s"


# --- gaps: what the checker must reject, strict xfail until implemented -----

@known_gap
def test_known_gap_uppercase_symbol_is_not_dimensionless():
    # "N" (newton) is dropped, so it compares equal to a dimensionless value.
    assert not uc.dims_equal("N", "")


@known_gap
def test_known_gap_double_star_is_not_a_single_power():
    # "m**2" parses as "m", silently losing the exponent.
    assert uc.parse_unit("m**2") != {"m": 1}


@known_gap
def test_known_gap_chained_exponent_is_not_dimensionless():
    # "m^2^3" is malformed; it must not collapse to dimensionless.
    assert uc.parse_unit("m^2^3") != {}


@known_gap
def test_known_gap_malformed_unit_raises():
    try:
        uc.parse_unit("m*$")
    except ValueError:
        return
    raise AssertionError("parse_unit accepted a malformed unit")
