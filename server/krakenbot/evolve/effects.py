"""Declared effects, borrowed from AI lang's `effect(io)` rule.

AI lang refuses to compile code that performs an undeclared effect. Here each
side-effecting function calls require(); it raises unless the effect was
declared for the current run. Exchange-private effects can never be declared.
"""

from __future__ import annotations

import contextlib

NEVER = frozenset({"exchange.private", "exchange.order", "exchange.withdraw", "secrets.read"})
KNOWN = frozenset({"net.public", "fs.data", "fs.evolve", "subprocess.skynet", "subprocess.llm", "bot.restart.paper"})

_declared: set = set()


class EffectError(RuntimeError):
    pass


@contextlib.contextmanager
def declare(*effects):
    for e in effects:
        if e in NEVER:
            raise EffectError("effect can never be declared: " + e)
        if e not in KNOWN:
            raise EffectError("unknown effect: " + e)
    added = [e for e in effects if e not in _declared]
    _declared.update(added)
    try:
        yield sorted(_declared)
    finally:
        for e in added:
            _declared.discard(e)


def require(effect: str) -> None:
    if effect in NEVER or effect not in _declared:
        raise EffectError("undeclared effect: " + effect)


def declared() -> list:
    return sorted(_declared)
