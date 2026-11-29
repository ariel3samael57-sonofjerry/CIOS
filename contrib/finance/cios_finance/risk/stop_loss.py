"""Stop-loss rules for paper trading simulations (queue #556).

Completes the risk-management pair with ``sizing.py`` / ``governor.py``:
those size positions and gate entries; this module decides when a paper
position must exit. Pure functions, no network, no venue calls, paper only.

Rules (long by default; ``side="short"`` mirrors them):
* fixed stop: exit when the mark falls ``fixed_pct`` below entry.
* ATR stop: exit when the mark falls ``atr_multiple`` ATRs below entry.
* trailing stop: exit when the mark falls ``trail_pct`` below the best
  (peak) mark seen since entry; the stop only ever ratchets in favour
  of the position, never away from it.
* max hold: exit when the position age exceeds ``max_hold_s``.

``StopLoss`` tracks one position (entry, peak, entry time) and evaluates
all armed rules on each new mark via :meth:`StopLoss.update`.
"""

from __future__ import annotations

from dataclasses import dataclass, field


def fixed_stop(entry: float, pct: float, side: str = "long") -> float:
    """Stop price ``pct`` (e.g. 0.02 = 2%) away from ``entry``."""
    if entry <= 0:
        raise ValueError("entry must be positive")
    if pct <= 0:
        raise ValueError("pct must be positive")
    if side == "long":
        return entry * (1.0 - pct)
    if side == "short":
        return entry * (1.0 + pct)
    raise ValueError(f"unknown side {side!r}")


def atr_stop(entry: float, atr: float, multiple: float = 2.0, side: str = "long") -> float:
    """Stop price ``multiple`` ATRs away from ``entry``."""
    if entry <= 0:
        raise ValueError("entry must be positive")
    if atr <= 0:
        raise ValueError("atr must be positive")
    if multiple <= 0:
        raise ValueError("multiple must be positive")
    if side == "long":
        return entry - multiple * atr
    if side == "short":
        return entry + multiple * atr
    raise ValueError(f"unknown side {side!r}")


def trailing_stop(entry: float, peak: float, trail_pct: float, side: str = "long") -> float:
    """Trailing stop from the best mark (``peak`` for long, trough for short).

    The stop never moves against the position: for a long it is the max of
    the fixed trail from entry and the trail from the peak.
    """
    if entry <= 0 or peak <= 0:
        raise ValueError("entry and peak must be positive")
    if trail_pct <= 0:
        raise ValueError("trail_pct must be positive")
    if side == "long":
        return max(entry * (1.0 - trail_pct), peak * (1.0 - trail_pct))
    if side == "short":
        return min(entry * (1.0 + trail_pct), peak * (1.0 + trail_pct))
    raise ValueError(f"unknown side {side!r}")


def should_exit(entry: float, mark: float, peak: float | None = None, *,
                fixed_pct: float | None = None, atr: float | None = None,
                atr_multiple: float = 2.0, trail_pct: float | None = None,
                side: str = "long") -> tuple[bool, str]:
    """Return ``(exit, reason)`` for a mark against the armed stop rules.

    ``reason`` is ``""`` when no rule fires, else one of ``fixed_stop``,
    ``atr_stop`` or ``trailing_stop``. The tightest armed stop governs.
    """
    if side not in ("long", "short"):
        raise ValueError(f"unknown side {side!r}")
    stops = []
    if fixed_pct is not None:
        stops.append((fixed_stop(entry, fixed_pct, side), "fixed_stop"))
    if atr is not None:
        stops.append((atr_stop(entry, atr, atr_multiple, side), "atr_stop"))
    if trail_pct is not None:
        stops.append((trailing_stop(entry, peak if peak is not None else entry,
                                    trail_pct, side), "trailing_stop"))
    if not stops:
        return False, ""
    if side == "long":
        stop, reason = max(stops, key=lambda s: s[0])
        return (mark <= stop), (reason if mark <= stop else "")
    stop, reason = min(stops, key=lambda s: s[0])
    return (mark >= stop), (reason if mark >= stop else "")


@dataclass
class StopLoss:
    """Stateful stop tracker for one paper position.

    ``update(mark, ts)`` ratchets the peak and returns ``(exit, reason)``;
    ``reason`` may also be ``max_hold`` when the position ages out.
    """

    entry: float
    side: str = "long"
    fixed_pct: float | None = None
    atr: float | None = None
    atr_multiple: float = 2.0
    trail_pct: float | None = None
    max_hold_s: float | None = None
    entry_ts: float | None = None
    peak: float = field(init=False)

    def __post_init__(self) -> None:
        if self.entry <= 0:
            raise ValueError("entry must be positive")
        if self.side not in ("long", "short"):
            raise ValueError(f"unknown side {self.side!r}")
        self.peak = self.entry

    def update(self, mark: float, ts: float | None = None) -> tuple[bool, str]:
        if mark <= 0:
            raise ValueError("mark must be positive")
        if self.side == "long":
            self.peak = max(self.peak, mark)
        else:
            self.peak = min(self.peak, mark)
        if self.max_hold_s is not None and self.entry_ts is not None and ts is not None:
            if ts - self.entry_ts > self.max_hold_s:
                return True, "max_hold"
        return should_exit(self.entry, mark, self.peak, fixed_pct=self.fixed_pct,
                           atr=self.atr, atr_multiple=self.atr_multiple,
                           trail_pct=self.trail_pct, side=self.side)

    def current_stop(self) -> float | None:
        """Tightest armed stop price at the current peak (None if none armed)."""
        stops = []
        if self.fixed_pct is not None:
            stops.append(fixed_stop(self.entry, self.fixed_pct, self.side))
        if self.atr is not None:
            stops.append(atr_stop(self.entry, self.atr, self.atr_multiple, self.side))
        if self.trail_pct is not None:
            stops.append(trailing_stop(self.entry, self.peak, self.trail_pct, self.side))
        if not stops:
            return None
        return max(stops) if self.side == "long" else min(stops)
