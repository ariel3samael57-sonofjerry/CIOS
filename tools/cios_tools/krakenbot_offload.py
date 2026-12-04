"""Paper-only wrapper for krakenbot-offload run-offload-sweep modes.

Modes: smoke, compare, sweep. Never promotes; never touches live orders,
wallets, keys, or the network. Operates on an in-memory fixture snapshot.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any, Dict, List, Mapping, Sequence

MODES = ("smoke", "compare", "sweep")
PAPER_ONLY = True
PROMOTES = False


class OffloadError(ValueError):
    """Raised for invalid mode or malformed snapshot input."""


@dataclass(frozen=True)
class SweepResult:
    mode: str
    paper_only: bool
    promoted: bool
    cases: int
    passed: int
    failed: int
    details: List[Dict[str, Any]] = field(default_factory=list)

    def as_dict(self) -> Dict[str, Any]:
        return {
            "mode": self.mode,
            "paper_only": self.paper_only,
            "promoted": self.promoted,
            "cases": self.cases,
            "passed": self.passed,
            "failed": self.failed,
            "details": list(self.details),
        }


def _load_snapshot(snapshot: Any) -> List[Dict[str, Any]]:
    if isinstance(snapshot, (str, bytes)):
        data = json.loads(snapshot)
    else:
        data = snapshot
    if isinstance(data, Mapping):
        data = data.get("cases", [])
    if not isinstance(data, Sequence) or isinstance(data, (str, bytes)):
        raise OffloadError("snapshot must be a sequence of cases")
    cases = []
    for item in data:
        if not isinstance(item, Mapping):
            raise OffloadError("each case must be a mapping")
        cases.append(dict(item))
    return cases


def _score_case(case: Mapping[str, Any]) -> bool:
    expected = case.get("expected")
    actual = case.get("actual")
    if expected is None:
        return bool(case.get("ok", False))
    return expected == actual


def run_offload_sweep(mode: str, snapshot: Any) -> SweepResult:
    if mode not in MODES:
        raise OffloadError("unknown mode: %r" % (mode,))
    cases = _load_snapshot(snapshot)
    if mode == "smoke":
        cases = cases[:1]
    elif mode == "compare":
        cases = cases[: min(len(cases), 8)]
    details = []
    passed = 0
    for case in cases:
        ok = _score_case(case)
        passed += 1 if ok else 0
        details.append({"name": case.get("name", ""), "ok": ok})
    total = len(cases)
    return SweepResult(
        mode=mode,
        paper_only=PAPER_ONLY,
        promoted=PROMOTES,
        cases=total,
        passed=passed,
        failed=total - passed,
        details=details,
    )


def fixture_snapshot() -> List[Dict[str, Any]]:
    return [
        {"name": "smoke-basic", "expected": 1, "actual": 1},
        {"name": "compare-a", "expected": "buy", "actual": "buy"},
        {"name": "compare-b", "expected": "sell", "actual": "hold"},
        {"name": "sweep-a", "expected": 3, "actual": 3},
        {"name": "sweep-b", "expected": 5, "actual": 5},
    ]
