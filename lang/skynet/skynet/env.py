"""Lexical environments. Bindings are immutable unless declared `mut`."""

from __future__ import annotations

from skynet.errors import SkynetError


class Binding:
    __slots__ = ("value", "mutable")

    def __init__(self, value: object, mutable: bool) -> None:
        self.value = value
        self.mutable = mutable


class Env:
    """A scope chained to its parent. Lookup walks the chain at use time."""

    def __init__(self, parent: Env | None = None) -> None:
        self.parent = parent
        self.bindings: dict[str, Binding] = {}

    def define(
        self,
        name: str,
        value: object,
        mutable: bool,
        line: int,
        column: int,
        filename: str | None,
    ) -> None:
        if name in self.bindings:
            raise SkynetError(
                f"name '{name}' is already defined in this scope",
                line,
                column,
                filename,
            )
        self.bindings[name] = Binding(value, mutable)

    def _find(self, name: str) -> Binding | None:
        env: Env | None = self
        while env is not None:
            binding = env.bindings.get(name)
            if binding is not None:
                return binding
            env = env.parent
        return None

    def get(self, name: str, line: int, column: int, filename: str | None) -> object:
        binding = self._find(name)
        if binding is None:
            raise SkynetError(f"undefined name '{name}'", line, column, filename)
        return binding.value

    def set(
        self,
        name: str,
        value: object,
        line: int,
        column: int,
        filename: str | None,
    ) -> None:
        binding = self._find(name)
        if binding is None:
            raise SkynetError(f"undefined name '{name}'", line, column, filename)
        if not binding.mutable:
            raise SkynetError(
                f"cannot assign to immutable binding '{name}'",
                line,
                column,
                filename,
            )
        binding.value = value
