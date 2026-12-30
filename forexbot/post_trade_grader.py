"""
Post-trade grader for paper forex trades.
Labels closed trades by loss cause and feeds reflection hypotheses to evolve loop.
Paper-only: no live orders, shadow-graded, deterministic.
"""
from __future__ import annotations
import json
import time
from dataclasses import dataclass, asdict
from enum import Enum
from pathlib import Path
from typing import List, Optional


class LossCause(Enum):
    SPREAD = "spread"
    REGIME = "regime"
    NEWS = "news"
    CAP = "cap"
    TIMING = "timing"
    NONE = "none"  # profitable or breakeven


@dataclass
class GradedTrade:
    trade_id: str
    symbol: str
    side: str  # "long" or "short"
    entry_price: float
    exit_price: float
    size: float
    pnl: float
    spread_cost: float
    swap_cost: float
    slippage: float
    hold_bars: int
    loss_cause: LossCause
    timestamp: int
    reflection: str


def grade_trade(
    trade_id: str,
    symbol: str,
    side: str,
    entry_price: float,
    exit_price: float,
    size: float,
    spread_cost: float,
    swap_cost: float,
    slippage: float,
    hold_bars: int,
    regime_at_entry: str,
    regime_at_exit: str,
    news_events: List[str],
    max_cap_pct: float,
    used_cap_pct: float,
) -> GradedTrade:
    """Grade a closed paper trade and assign loss cause."""
    pnl = (exit_price - entry_price) * size if side == "long" else (entry_price - exit_price) * size
    total_cost = spread_cost + swap_cost + slippage

    # Determine loss cause
    if pnl > 0:
        loss_cause = LossCause.NONE
        reflection = "Profitable trade"
    elif total_cost > abs(pnl) * 0.5:
        loss_cause = LossCause.SPREAD
        reflection = f"Spread+swap+slippage ({total_cost:.5f}) exceeded 50% of loss ({abs(pnl):.5f})"
    elif regime_at_entry != regime_at_exit:
        loss_cause = LossCause.REGIME
        reflection = f"Regime shift: {regime_at_entry} -> {regime_at_exit}"
    elif news_events:
        loss_cause = LossCause.NEWS
        reflection = f"News event during hold: {', '.join(news_events)}"
    elif used_cap_pct > max_cap_pct * 0.9:
        loss_cause = LossCause.CAP
        reflection = f"Capital pressure: {used_cap_pct:.1%} of {max_cap_pct:.1%} limit"
    else:
        loss_cause = LossCause.TIMING
        reflection = f"Adverse timing, hold={hold_bars} bars, no clear external cause"

    return GradedTrade(
        trade_id=trade_id,
        symbol=symbol,
        side=side,
        entry_price=entry_price,
        exit_price=exit_price,
        size=size,
        pnl=pnl,
        spread_cost=spread_cost,
        swap_cost=swap_cost,
        slippage=slippage,
        hold_bars=hold_bars,
        loss_cause=loss_cause,
        timestamp=int(time.time()),
        reflection=reflection,
    )


def write_graded_trades(trades: List[GradedTrade], out_path: Path) -> None:
    """Append graded trades to JSONL file for evolve sampler consumption."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("a", encoding="utf-8") as f:
        for t in trades:
            d = asdict(t)
            d["loss_cause"] = t.loss_cause.value
            f.write(json.dumps(d) + "\n")


def generate_reflection_hypotheses(trades: List[GradedTrade]) -> List[str]:
    """Generate reflection hypotheses from graded trades for evolve candidate sampler."""
    hypotheses = []
    causes = {}
    for t in trades:
        if t.loss_cause != LossCause.NONE:
            causes[t.loss_cause] = causes.get(t.loss_cause, 0) + 1

    for cause, count in causes.items():
        if count >= 3:  # threshold for hypothesis generation
            if cause == LossCause.SPREAD:
                hypotheses.append("Reduce position size during high-spread sessions; widen entry filters")
            elif cause == LossCause.REGIME:
                hypotheses.append("Add regime-transition filter; avoid entries near regime boundaries")
            elif cause == LossCause.NEWS:
                hypotheses.append("Implement news blackout window; skip entries 30min before/after high-impact events")
            elif cause == LossCause.CAP:
                hypotheses.append("Tighten per-symbol and portfolio capital limits; add correlation-aware sizing")
            elif cause == LossCause.TIMING:
                hypotheses.append("Review entry timing logic; test alternative session filters or confirmation bars")

    return hypotheses


def feed_evolve_sampler(hypotheses: List[str], sampler_path: Path) -> None:
    """Write hypotheses to evolve candidate sampler input."""
    sampler_path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "timestamp": int(time.time()),
        "hypotheses": hypotheses,
        "source": "post_trade_grader",
    }
    with sampler_path.open("w", encoding="utf-8") as f:
        json.dump(payload, f)


def run_post_trade_grading(
    closed_trades: List[dict],
    regime_at_entry: dict,
    regime_at_exit: dict,
    news_events: dict,
    max_cap_pct: float,
    used_cap_pct: dict,
    graded_out: Path,
    sampler_in: Path,
) -> List[str]:
    """
    Main entry point: grade closed trades, write graded log, feed evolve sampler.
    Returns list of generated hypotheses.
    """
    graded = []
    for t in closed_trades:
        tid = t["trade_id"]
        g = grade_trade(
            trade_id=tid,
            symbol=t["symbol"],
            side=t["side"],
            entry_price=t["entry_price"],
            exit_price=t["exit_price"],
            size=t["size"],
            spread_cost=t.get("spread_cost", 0.0),
            swap_cost=t.get("swap_cost", 0.0),
            slippage=t.get("slippage", 0.0),
            hold_bars=t.get("hold_bars", 0),
            regime_at_entry=regime_at_entry.get(tid, "unknown"),
            regime_at_exit=regime_at_exit.get(tid, "unknown"),
            news_events=news_events.get(tid, []),
            max_cap_pct=max_cap_pct,
            used_cap_pct=used_cap_pct.get(tid, 0.0),
        )
        graded.append(g)

    write_graded_trades(graded, graded_out)
    hypotheses = generate_reflection_hypotheses(graded)
    feed_evolve_sampler(hypotheses, sampler_in)
    return hypotheses

