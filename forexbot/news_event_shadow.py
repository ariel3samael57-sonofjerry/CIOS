"""LLM news/central-bank event scorer propose-only shadow veto (paper-only)."""

from dataclasses import dataclass
from typing import Any, Dict, Optional


@dataclass(frozen=True)
class ShadowAdvisory:
    veto: bool
    size_multiplier: float
    event_risk_score: float
    reason: str
    raw_proposal: Dict[str, Any]
    cost_usd: float
    executed: bool = False


def validate_llm_payload(payload: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """Schema-validate model proposal; reject out-of-bounds or non-conforming types."""
    if not isinstance(payload, dict):
        return None
    try:
        veto = bool(payload.get("veto", False))
        size_mult = float(payload.get("size_multiplier", 1.0))
        score = float(payload.get("event_risk_score", 0.0))
        reason = str(payload.get("reason", ""))
    except (TypeError, ValueError):
        return None

    if not (0.0 <= size_mult <= 1.0):
        return None
    if not (0.0 <= score <= 1.0):
        return None
    return {
        "veto": veto,
        "size_multiplier": size_mult,
        "event_risk_score": score,
        "reason": reason,
    }


def evaluate_shadow_news_veto(
    symbol: str,
    proposed_signal: Dict[str, Any],
    raw_llm_response: Optional[Dict[str, Any]],
    call_cost_usd: float = 0.0001,
) -> ShadowAdvisory:
    """Propose-only shadow veto. Fail-open on timeout, parse error, or invalid schema.

    Guaranteed executed=False: LLM never sizes, orders, or edits risk locks.
    """
    _ = symbol
    _ = proposed_signal

    if raw_llm_response is None:
        return ShadowAdvisory(
            veto=False,
            size_multiplier=1.0,
            event_risk_score=0.0,
            reason="fail-open: empty llm response",
            raw_proposal={},
            cost_usd=0.0,
            executed=False,
        )

    validated = validate_llm_payload(raw_llm_response)
    if validated is None:
        return ShadowAdvisory(
            veto=False,
            size_multiplier=1.0,
            event_risk_score=0.0,
            reason="fail-open: invalid schema or out-of-bounds values",
            raw_proposal=raw_llm_response,
            cost_usd=max(0.0, float(call_cost_usd)),
            executed=False,
        )

    return ShadowAdvisory(
        veto=validated["veto"],
        size_multiplier=validated["size_multiplier"],
        event_risk_score=validated["event_risk_score"],
        reason=validated["reason"],
        raw_proposal=raw_llm_response,
        cost_usd=max(0.0, float(call_cost_usd)),
        executed=False,
    )


def grade_shadow_vs_baseline(
    baseline_pnl_usd: float,
    shadow_advisory: ShadowAdvisory,
) -> float:
    """Grade shadow outcome net of LLM inference cost without mutating state."""
    if shadow_advisory.veto:
        effective_pnl = 0.0
    else:
        effective_pnl = baseline_pnl_usd * shadow_advisory.size_multiplier
    return effective_pnl - shadow_advisory.cost_usd
