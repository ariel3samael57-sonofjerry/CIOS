"""Runtime values, display, and equality.

Bool is not a subclass of int here: Skynet bool and int are distinct types,
so every type test uses `type(value) is ...` rather than isinstance.
"""

from __future__ import annotations

from skynet.errors import SkynetError


class Unit:
    __slots__ = ()

    def __repr__(self) -> str:
        return "()"


UNIT = Unit()


class SkyList:
    __slots__ = ("items",)

    def __init__(self, items: list | None = None) -> None:
        self.items = [] if items is None else list(items)

    def __repr__(self) -> str:
        return debug(self)


class SkyMap:
    """Insertion-ordered map. Keys are tagged by Skynet type.

    Python would collapse `1` and `true` into one dict entry. Skynet does not.
    """

    __slots__ = ("_pairs",)

    def __init__(self) -> None:
        self._pairs: list[list[object]] = []

    def find(self, key: object) -> int:
        for index, pair in enumerate(self._pairs):
            if type(pair[0]) is type(key) and pair[0] == key:
                return index
        return -1

    def has(self, key: object) -> bool:
        return self.find(key) >= 0

    def get(self, key: object) -> object:
        index = self.find(key)
        if index < 0:
            raise KeyError(key)
        return self._pairs[index][1]

    def set(self, key: object, value: object) -> None:
        index = self.find(key)
        if index < 0:
            self._pairs.append([key, value])
        else:
            self._pairs[index][1] = value

    def keys(self) -> list:
        return [pair[0] for pair in self._pairs]

    def __repr__(self) -> str:
        return debug(self)


class Result:
    __slots__ = ("ok", "value")

    def __init__(self, ok: bool, value: object) -> None:
        self.ok = ok
        self.value = value

    def __repr__(self) -> str:
        return debug(self)


class Function:
    __slots__ = ("params", "body", "env", "name", "filename")

    def __init__(self, params, body, env, name, filename) -> None:
        self.params = params
        self.body = body
        self.env = env
        self.name = name
        self.filename = filename

    def __repr__(self) -> str:
        return debug(self)


class Builtin:
    __slots__ = ("name", "fn")

    def __init__(self, name: str, fn) -> None:
        self.name = name
        self.fn = fn

    def __repr__(self) -> str:
        return debug(self)


class Module:
    __slots__ = ("name", "env")

    def __init__(self, name: str, env) -> None:
        self.name = name
        self.env = env

    def get(self, attr: str, line: int, column: int, filename: str | None) -> object:
        binding = self.env.bindings.get(attr)
        if binding is None:
            raise SkynetError(
                f"module '{self.name}' has no binding '{attr}'",
                line,
                column,
                filename,
            )
        return binding.value

    def __repr__(self) -> str:
        return debug(self)


def type_name(value: object) -> str:
    kind = type(value)
    if kind is int:
        return "int"
    if kind is bool:
        return "bool"
    if kind is float:
        return "float"
    if kind is str:
        return "str"
    if kind is SkyList:
        return "list"
    if kind is SkyMap:
        return "map"
    if kind is Function or kind is Builtin:
        return "fn"
    if kind is Result:
        return "result"
    if kind is Unit:
        return "unit"
    if kind is Module:
        return "module"
    return "unknown"


def _escape(text: str) -> str:
    return (
        text.replace("\\", "\\\\")
        .replace('"', '\\"')
        .replace("\n", "\\n")
        .replace("\r", "\\r")
        .replace("\t", "\\t")
    )


def debug(value: object, seen: set[int] | None = None) -> str:
    """Debug form used inside containers and by the REPL."""
    if seen is None:
        seen = set()
    kind = type(value)
    if kind is str:
        return '"' + _escape(value) + '"'
    if kind is Unit:
        return "()"
    if kind is bool:
        return "true" if value else "false"
    if kind is int:
        return str(value)
    if kind is float:
        return repr(value)
    if kind is Function:
        return f"<fn {value.name}>" if value.name else "<fn>"
    if kind is Builtin:
        return f"<fn {value.name}>"
    if kind is Module:
        return f"<module {value.name}>"
    if kind is SkyList:
        marker = id(value)
        if marker in seen:
            return "[...]"
        seen.add(marker)
        try:
            inner = ", ".join(debug(item, seen) for item in value.items)
            return "[" + inner + "]"
        finally:
            seen.discard(marker)
    if kind is SkyMap:
        marker = id(value)
        if marker in seen:
            return "{...}"
        seen.add(marker)
        try:
            parts = [
                debug(pair[0], seen) + ": " + debug(pair[1], seen) for pair in value._pairs
            ]
            return "{" + ", ".join(parts) + "}"
        finally:
            seen.discard(marker)
    if kind is Result:
        marker = id(value)
        if marker in seen:
            return "Ok(...)" if value.ok else "Err(...)"
        seen.add(marker)
        try:
            tag = "Ok" if value.ok else "Err"
            return f"{tag}({debug(value.value, seen)})"
        finally:
            seen.discard(marker)
    return "<unknown>"


def display(value: object) -> str:
    """Form written by `print` and returned by `str`."""
    if type(value) is str:
        return value
    return debug(value)


def values_equal(
    left: object,
    right: object,
    line: int,
    column: int,
    filename: str | None,
    seen: set[tuple[int, int]] | None = None,
) -> bool:
    """Structural equality. Different types are a fault, not `false`."""
    if seen is None:
        seen = set()
    if left is right:
        return True
    left_type = type_name(left)
    right_type = type_name(right)
    if left_type != right_type:
        raise SkynetError(
            f"cannot compare {left_type} and {right_type}",
            line,
            column,
            filename,
        )
    if left_type in ("int", "float", "bool", "str"):
        return left == right
    if left_type == "unit":
        return True
    if left_type in ("fn", "module"):
        return False
    pair = (id(left), id(right))
    if pair in seen:
        return True
    if left_type == "list":
        if len(left.items) != len(right.items):
            return False
        seen.add(pair)
        try:
            for item_left, item_right in zip(left.items, right.items):
                if not values_equal(item_left, item_right, line, column, filename, seen):
                    return False
            return True
        finally:
            seen.discard(pair)
    if left_type == "map":
        if len(left._pairs) != len(right._pairs):
            return False
        seen.add(pair)
        try:
            for key, value in left._pairs:
                index = right.find(key)
                if index < 0:
                    return False
                if not values_equal(value, right._pairs[index][1], line, column, filename, seen):
                    return False
            return True
        finally:
            seen.discard(pair)
    if left_type == "result":
        if left.ok != right.ok:
            return False
        seen.add(pair)
        try:
            return values_equal(left.value, right.value, line, column, filename, seen)
        finally:
            seen.discard(pair)
    raise SkynetError(
        f"cannot compare {left_type} and {right_type}",
        line,
        column,
        filename,
    )


# Reference-interpreter cap. Not a language limit for a future backend.
MAX_RANGE = 1_000_000
