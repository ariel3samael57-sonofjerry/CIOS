"""
Paper-only maker-fee entry simulation for Kraken bot.

Simulates post-only limit entries using maker fees and fill probability
derived from 5m bar ranges. Compares net expectancy against taker fills.
No order execution, no live trading, no secrets.
"""

from dataclasses import dataclass
from typing import List, Optional
import math


@dataclass
class Bar:
    """5-minute OHLCV bar."""
    open: float
    high: float
    low: float
    close: float
    volume: float


@dataclass
class FillResult:
    """Result of a simulated fill attempt."""
    filled: bool
    price: float
    fee: float
    net_pnl: float


def compute_fill_probability(bar: Bar, entry_price: float) -> float:
    """
    Estimate fill probability for a post-only limit order at entry_price
    based on whether the bar's range covers the entry price.
    
    If entry_price is within [low, high], assume 100% fill probability.
    Otherwise, 0% (post-only won't cross spread).
    """
    if bar.low <= entry_price <= bar.high:
        return 1.0
    return 0.0


def simulate_maker_entry(
    bars: List[Bar],
    entry_prices: List[float],
    maker_fee_rate: float,
    position_size: float,
    exit_prices: List[float]
) -> List[FillResult]:
    """
    Simulate maker (post-only limit) entries with maker fees.
    
    Args:
        bars: List of 5m OHLCV bars
        entry_prices: Proposed entry prices for each bar
        maker_fee_rate: Maker fee as decimal (e.g., 0.0026 for 0.26%)
        position_size: Position size in base currency
        exit_prices: Exit prices for each position
    
    Returns:
        List of FillResult for each simulated entry
    """
    results = []
    for i, bar in enumerate(bars):
        if i >= len(entry_prices) or i >= len(exit_prices):
            break
        
        entry_price = entry_prices[i]
        exit_price = exit_prices[i]
        
        fill_prob = compute_fill_probability(bar, entry_price)
        
        if fill_prob > 0.0:
            # Simulate fill at entry_price
            fee = position_size * entry_price * maker_fee_rate
            gross_pnl = position_size * (exit_price - entry_price)
            net_pnl = gross_pnl - fee
            results.append(FillResult(
                filled=True,
                price=entry_price,
                fee=fee,
                net_pnl=net_pnl
            ))
        else:
            # No fill
            results.append(FillResult(
                filled=False,
                price=entry_price,
                fee=0.0,
                net_pnl=0.0
            ))
    
    return results


def simulate_taker_entry(
    bars: List[Bar],
    entry_prices: List[float],
    taker_fee_rate: float,
    position_size: float,
    exit_prices: List[float]
) -> List[FillResult]:
    """
    Simulate taker (market/IOC) entries with taker fees for comparison.
    Taker orders always fill at the proposed price.
    """
    results = []
    for i, bar in enumerate(bars):
        if i >= len(entry_prices) or i >= len(exit_prices):
            break
        
        entry_price = entry_prices[i]
        exit_price = exit_prices[i]
        
        fee = position_size * entry_price * taker_fee_rate
        gross_pnl = position_size * (exit_price - entry_price)
        net_pnl = gross_pnl - fee
        
        results.append(FillResult(
            filled=True,
            price=entry_price,
            fee=fee,
            net_pnl=net_pnl
        ))
    
    return results


def compare_expectancy(
    maker_results: List[FillResult],
    taker_results: List[FillResult]
) -> dict:
    """
    Compare net expectancy between maker and taker simulations.
    """
    maker_filled = [r for r in maker_results if r.filled]
    taker_filled = [r for r in taker_results if r.filled]
    
    maker_avg = sum(r.net_pnl for r in maker_filled) / len(maker_filled) if maker_filled else 0.0
    taker_avg = sum(r.net_pnl for r in taker_filled) / len(taker_filled) if taker_filled else 0.0
    
    return {
        "maker_fill_rate": len(maker_filled) / len(maker_results) if maker_results else 0.0,
        "taker_fill_rate": len(taker_filled) / len(taker_results) if taker_results else 0.0,
        "maker_avg_net_pnl": maker_avg,
        "taker_avg_net_pnl": taker_avg,
        "maker_total_net_pnl": sum(r.net_pnl for r in maker_results),
        "taker_total_net_pnl": sum(r.net_pnl for r in taker_results),
        "maker_fee_total": sum(r.fee for r in maker_results),
        "taker_fee_total": sum(r.fee for r in taker_results),
    }
