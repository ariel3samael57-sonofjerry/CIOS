"""Tests and precision harness for the Skynet fixed stdlib (job #2625)."""

from __future__ import annotations

import math
import random

import pytest

from skynet.checker import check_source
from skynet.codegen import CodegenError, generate
from skynet.errors import SkynetError
from skynet.evaluator import run_source
from skynet.stdlib_fixed import ONE, fx_div, fx_format, fx_mul, fx_sqrt


def printed(source: str) -> str:
    _value, output = run_source(source, filename="<test>")
    return output


def test_sqrt_known_values():
    src = (
        'import "fixed";\n'
        "print(fixed.sqrt(fixed.from_int(2)));\n"
        "print(fixed.sqrt(fixed.from_int(4)));\n"
        "print(fixed.format(fixed.sqrt(fixed.from_int(2)), 4));\n"
        "print(fixed.format(fixed.sqrt(fixed.ratio(1, 4)), 2));\n"
    )
    assert printed(src) == "92681\n131072\n1.4141\n0.50\n"


@pytest.mark.parametrize(
    "x", [0, 1, 2, 3, ONE - 1, ONE, ONE + 1, 2**31, 2**46 - 1, 2**47 - 1]
)
def test_sqrt_floor_property_edges(x):
    r = fx_sqrt(x)
    assert r * r <= x * ONE < (r + 1) * (r + 1)


def test_sqrt_precision_harness_random():
    rng = random.Random(2625)
    worst = 0.0
    for _ in range(2000):
        x = rng.randrange(0, 1 << rng.randrange(1, 47))
        r = fx_sqrt(x)
        assert r * r <= x * ONE < (r + 1) * (r + 1)
        err = abs(r / ONE - math.sqrt(x / ONE))
        worst = max(worst, err)
    assert worst < 1 / ONE


def test_mul_div_round_toward_negative_infinity():
    half = ONE // 2
    assert fx_mul(3 * ONE, half) == 3 * ONE // 2
    assert fx_mul(-1, 1) == -1  # floor(-1/65536) == -1
    assert fx_div(ONE, 3 * ONE) == 21845
    assert fx_div(-ONE, 3 * ONE) == -21846
    assert fx_format(-ONE - half, 1) == "-1.5"
    assert fx_format(ONE // 3, 4) == "0.3333"


@pytest.mark.parametrize(
    ("src", "msg"),
    [
        ("print(fixed.sqrt(-1));", "negative"),
        ("print(fixed.div(1, 0));", "division by zero"),
        ("print(fixed.ratio(1, 0));", "division by zero"),
        ("print(fixed.from_int(1125899906842624));", "overflows i64"),
        ('print(fixed.mul("a", 1));', "expected i64"),
        ("print(fixed.sqrt(1, 2));", "expected 1 argument"),
        ("print(fixed.format(1, 10));", "digits"),
    ],
)
def test_faults(src, msg):
    with pytest.raises(SkynetError, match=msg):
        run_source('import "fixed";\n' + src, filename="<test>")


def test_static_backends_reject_import():
    assert any("fixed" in i.message for i in check_source('import "fixed";\n').issues)
    with pytest.raises(CodegenError):
        generate('import "fixed";')
