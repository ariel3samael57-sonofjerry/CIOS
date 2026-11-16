"""The v0.1 prelude. These names live in the outer scope of every program."""

from __future__ import annotations

import math
import re

from skynet.env import Env
from skynet.errors import SkynetError
from skynet.values import (
    MAX_RANGE,
    UNIT,
    Builtin,
    Result,
    SkyList,
    SkyMap,
    debug,
    display,
    type_name,
)

_INT_RE = re.compile(r"[+-]?[0-9]+\Z")
_FLOAT_RE = re.compile(r"[+-]?(?:[0-9]+\.[0-9]+|[0-9]+)(?:[eE][+-]?[0-9]+)?\Z")


def make_builtin_env(stdout) -> Env:
    env = Env(None)

    def define(name: str, fn) -> None:
        env.define(name, Builtin(name, fn), False, 1, 1, "<builtin>")

    def sky_print(args: list) -> object:
        stdout.write(" ".join(display(arg) for arg in args) + "\n")
        flush = getattr(stdout, "flush", None)
        if flush is not None:
            flush()
        return UNIT

    def sky_str(args: list) -> object:
        _arity("str", args, 1)
        return display(args[0])

    def sky_int(args: list) -> object:
        _arity("int", args, 1)
        value = args[0]
        if type(value) is int:
            return value
        if type(value) is float:
            if not math.isfinite(value):
                raise SkynetError("int() argument must be finite")
            return int(value)
        if type(value) is str:
            if _INT_RE.fullmatch(value) is None:
                raise SkynetError(f"invalid integer {debug(value)}")
            return int(value)
        raise SkynetError(f"cannot convert {type_name(value)} to int")

    def sky_float(args: list) -> object:
        _arity("float", args, 1)
        value = args[0]
        if type(value) is float:
            if not math.isfinite(value):
                raise SkynetError("float() argument must be finite")
            return value
        if type(value) is int:
            try:
                number = float(value)
            except OverflowError:
                raise SkynetError("int is too large to convert to float") from None
            if not math.isfinite(number):
                raise SkynetError("int is too large to convert to float")
            return number
        if type(value) is str:
            if _FLOAT_RE.fullmatch(value) is None:
                raise SkynetError(f"invalid float {debug(value)}")
            number = float(value)
            if not math.isfinite(number):
                raise SkynetError(f"invalid float {debug(value)}")
            return number
        raise SkynetError(f"cannot convert {type_name(value)} to float")

    def sky_len(args: list) -> object:
        _arity("len", args, 1)
        value = args[0]
        if type(value) is str:
            return len(value)
        if type(value) is SkyList:
            return len(value.items)
        if type(value) is SkyMap:
            return len(value.keys())
        raise SkynetError(f"len() expects str, list, or map, got {type_name(value)}")

    def sky_push(args: list) -> object:
        _arity("push", args, 2)
        if type(args[0]) is not SkyList:
            raise SkynetError(f"push() expects a list, got {type_name(args[0])}")
        args[0].items.append(args[1])
        return UNIT

    def sky_pop(args: list) -> object:
        _arity("pop", args, 1)
        if type(args[0]) is not SkyList:
            raise SkynetError(f"pop() expects a list, got {type_name(args[0])}")
        if not args[0].items:
            raise SkynetError("pop from empty list")
        return args[0].items.pop()

    def sky_keys(args: list) -> object:
        _arity("keys", args, 1)
        if type(args[0]) is not SkyMap:
            raise SkynetError(f"keys() expects a map, got {type_name(args[0])}")
        return SkyList(args[0].keys())

    def sky_has(args: list) -> object:
        _arity("has", args, 2)
        if type(args[0]) is not SkyMap:
            raise SkynetError(f"has() expects a map, got {type_name(args[0])}")
        _map_key(args[1])
        return args[0].has(args[1])

    def sky_get(args: list) -> object:
        _arity("get", args, 2)
        if type(args[0]) is not SkyMap:
            raise SkynetError(f"get() expects a map, got {type_name(args[0])}")
        _map_key(args[1])
        if not args[0].has(args[1]):
            return Result(False, "missing key " + debug(args[1]))
        return Result(True, args[0].get(args[1]))

    def sky_range(args: list) -> object:
        if len(args) == 1:
            start, stop = 0, args[0]
        elif len(args) == 2:
            start, stop = args
        else:
            raise SkynetError(f"range() expected 1 or 2 arguments, got {len(args)}")
        if type(start) is not int or type(stop) is not int:
            raise SkynetError("range() arguments must be int")
        if stop <= start:
            return SkyList([])
        count = stop - start
        if count > MAX_RANGE:
            raise SkynetError(f"range exceeds {MAX_RANGE} elements")
        return SkyList(list(range(start, stop)))

    def sky_typeof(args: list) -> object:
        _arity("typeof", args, 1)
        return type_name(args[0])

    def sky_is_ok(args: list) -> object:
        value = _one_result("is_ok", args)
        return value.ok

    def sky_is_err(args: list) -> object:
        value = _one_result("is_err", args)
        return not value.ok

    def sky_unwrap(args: list) -> object:
        value = _one_result("unwrap", args)
        if not value.ok:
            raise SkynetError(f"unwrap of {debug(value)}")
        return value.value

    def sky_unwrap_err(args: list) -> object:
        value = _one_result("unwrap_err", args)
        if value.ok:
            raise SkynetError(f"unwrap_err of {debug(value)}")
        return value.value

    def sky_assert(args: list) -> object:
        if len(args) not in (1, 2):
            raise SkynetError(f"assert() expected 1 or 2 arguments, got {len(args)}")
        if type(args[0]) is not bool:
            raise SkynetError(f"assert condition must be bool, got {type_name(args[0])}")
        if args[0]:
            return UNIT
        if len(args) == 2:
            if type(args[1]) is not str:
                raise SkynetError(f"assert message must be str, got {type_name(args[1])}")
            raise SkynetError(args[1])
        raise SkynetError("assertion failed")

    define("print", sky_print)
    define("str", sky_str)
    define("int", sky_int)
    define("float", sky_float)
    define("len", sky_len)
    define("push", sky_push)
    define("pop", sky_pop)
    define("keys", sky_keys)
    define("has", sky_has)
    define("get", sky_get)
    define("range", sky_range)
    define("typeof", sky_typeof)
    define("is_ok", sky_is_ok)
    define("is_err", sky_is_err)
    define("unwrap", sky_unwrap)
    define("unwrap_err", sky_unwrap_err)
    define("assert", sky_assert)
    return env


def _arity(name: str, args: list, expected: int) -> None:
    if len(args) != expected:
        word = "argument" if expected == 1 else "arguments"
        raise SkynetError(f"{name}() expected {expected} {word}, got {len(args)}")


def _one_result(name: str, args: list) -> Result:
    _arity(name, args, 1)
    value = args[0]
    if type(value) is not Result:
        raise SkynetError(f"{name}() expects a result, got {type_name(value)}")
    return value


def _map_key(key: object) -> None:
    if type(key) not in (int, bool, str):
        raise SkynetError("map key must be int, bool, or str")
