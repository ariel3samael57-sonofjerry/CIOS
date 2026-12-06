"""Skynet stdlib module: fixed (Q16.16 fixed-point numerics).

Import with:

    import "fixed";
    let two = fixed.from_int(2);
    let root2 = fixed.sqrt(two);          // 92681 == floor(sqrt(2) * 65536)
    print(fixed.format(root2, 4));        // 1.4141 (truncated)

A fixed-point value is a plain ``i64`` holding ``round_down(x * 2**16)``.
All operations use integer arithmetic only (no floats), so results are
bit-exact and reproducible across hosts:

* ``mul`` and ``div`` round toward negative infinity (floor), like ``>>``.
* ``sqrt`` returns ``isqrt(x << 16)``: the floor of the true square root,
  so ``r*r <= x*2**16 < (r+1)*(r+1)`` always holds (error < 1 ulp = 2**-16).
* Results outside the signed 64-bit range, division by zero and the square
  root of a negative number are faults (SkynetError), never silent wraps.
"""

from __future__ import annotations

import math

from skynet.env import Binding, Env
from skynet.errors import SkynetError
from skynet.values import Builtin, Module, type_name

FRAC_BITS = 16
ONE = 1 << FRAC_BITS
I64_MIN = -(1 << 63)
I64_MAX = (1 << 63) - 1


def _int_arg(name: str, value: object) -> int:
    if type(value) is not int:
        raise SkynetError(f"{name}() expected i64, got {type_name(value)}")
    return value


def _ints(name: str, args: list, expected: int) -> list[int]:
    if len(args) != expected:
        word = "argument" if expected == 1 else "arguments"
        raise SkynetError(f"{name}() expected {expected} {word}, got {len(args)}")
    return [_int_arg(name, a) for a in args]


def _checked(name: str, value: int) -> int:
    if not I64_MIN <= value <= I64_MAX:
        raise SkynetError(f"{name}() result overflows i64")
    return value


def fx_mul(a: int, b: int) -> int:
    return (a * b) >> FRAC_BITS


def fx_div(a: int, b: int) -> int:
    if b == 0:
        raise SkynetError("div() division by zero")
    return (a << FRAC_BITS) // b


def fx_sqrt(x: int) -> int:
    if x < 0:
        raise SkynetError("sqrt() of a negative number")
    return math.isqrt(x << FRAC_BITS)


def fx_format(x: int, digits: int) -> str:
    if not 0 <= digits <= 9:
        raise SkynetError("format() digits must be 0..9")
    sign = "-" if x < 0 else ""
    mag = -x if x < 0 else x
    whole, frac = divmod(mag, ONE)
    if digits == 0:
        return f"{sign}{whole}"
    scaled = (frac * 10**digits) >> FRAC_BITS  # truncate, never round up
    return f"{sign}{whole}.{scaled:0{digits}d}"


def make_fixed_module() -> Module:
    env = Env()
    module = Module("fixed", env)

    def define(name: str, fn) -> None:
        env.bindings[name] = Binding(Builtin(name, fn), False)

    def sky_from_int(args: list) -> object:
        (n,) = _ints("from_int", args, 1)
        return _checked("from_int", n << FRAC_BITS)

    def sky_to_int(args: list) -> object:
        (x,) = _ints("to_int", args, 1)
        return x >> FRAC_BITS

    def sky_ratio(args: list) -> object:
        num, den = _ints("ratio", args, 2)
        if den == 0:
            raise SkynetError("ratio() division by zero")
        return _checked("ratio", (num << FRAC_BITS) // den)

    def sky_mul(args: list) -> object:
        a, b = _ints("mul", args, 2)
        return _checked("mul", fx_mul(a, b))

    def sky_div(args: list) -> object:
        a, b = _ints("div", args, 2)
        return _checked("div", fx_div(a, b))

    def sky_sqrt(args: list) -> object:
        (x,) = _ints("sqrt", args, 1)
        return fx_sqrt(x)

    def sky_format(args: list) -> object:
        x, digits = _ints("format", args, 2)
        return fx_format(x, digits)

    env.bindings["ONE"] = Binding(ONE, False)
    env.bindings["FRAC_BITS"] = Binding(FRAC_BITS, False)
    define("from_int", sky_from_int)
    define("to_int", sky_to_int)
    define("ratio", sky_ratio)
    define("mul", sky_mul)
    define("div", sky_div)
    define("sqrt", sky_sqrt)
    define("format", sky_format)
    return module
