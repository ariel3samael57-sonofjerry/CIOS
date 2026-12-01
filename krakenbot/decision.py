"""
Market regime classifier for Kraken spot bot.

Classifies market conditions into:
- trend: Strong directional movement
- range: Sideways price action
- high_vol: High volatility without clear direction
- low_liquidity: Thin order book / wide spreads

Returns a regime string that can be used to route to appropriate strategies.
"""

from dataclasses import dataclass
from typing import Optional
import math


@dataclass
class MarketData:
    """Minimal market data snapshot for regime classification."""
    price: float
    high_24h: float
    low_24h: float
    volume_24h: float
    bid: float
    ask: float
    atr_14: float  # Average True Range over 14 periods
    rsi_14: float  # Relative Strength Index over 14 periods
    adx_14: float  # Average Directional Index over 14 periods


def classify_regime(market: MarketData) -> str:
    """
    Classify the current market regime.
    
    Args:
        market: MarketData snapshot
        
    Returns:
        One of: 'trend', 'range', 'high_vol', 'low_liquidity'
    """
    # Check for low liquidity first (takes precedence)
    if _is_low_liquidity(market):
        return 'low_liquidity'
    
    # Calculate volatility relative to price
    price_range = market.high_24h - market.low_24h
    vol_ratio = price_range / market.price if market.price > 0 else 0
    
    # Check for high volatility
    if vol_ratio > 0.05:  # >5% daily range
        return 'high_vol'
    
    # Check for trend using ADX
    if market.adx_14 > 25:
        return 'trend'
    
    # Default to range
    return 'range'


def _is_low_liquidity(market: MarketData) -> bool:
    """
    Determine if market has low liquidity.
    
    Criteria:
    - Spread > 0.1% of price
    - Volume below threshold (relative to typical)
    """
    if market.price <= 0:
        return True
    
    spread = market.ask - market.bid
    spread_pct = spread / market.price
    
    # Low liquidity if spread is wide or volume is very low
    if spread_pct > 0.001:  # >0.1% spread
        return True
    
    # Volume threshold (adjust based on asset)
    if market.volume_24h < 100000:  # < $100k daily volume
        return True
    
    return False


def get_strategy_for_regime(regime: str) -> str:
    """
    Map regime to recommended strategy.
    
    Args:
        regime: One of 'trend', 'range', 'high_vol', 'low_liquidity'
        
    Returns:
        Strategy name: 'trend_following', 'grid', 'dca', 'stand_aside'
    """
    strategy_map = {
        'trend': 'trend_following',
        'range': 'grid',
        'high_vol': 'dca',
        'low_liquidity': 'stand_aside'
    }
    return strategy_map.get(regime, 'stand_aside')


def should_trade(regime: str, confidence: float = 0.5) -> bool:
    """
    Determine if trading should proceed based on regime and confidence.
    
    Args:
        regime: Market regime
        confidence: Confidence score (0.0 to 1.0)
        
    Returns:
        True if trading should proceed
    """
    # Never trade in low liquidity
    if regime == 'low_liquidity':
        return False
    
    # Require higher confidence for high volatility
    if regime == 'high_vol':
        return confidence >= 0.7
    
    # Standard confidence threshold
    return confidence >= confidence


if __name__ == '__main__':
    # Simple test
    market = MarketData(
        price=100.0,
        high_24h=105.0,
        low_24h=95.0,
        volume_24h=500000,
        bid=99.9,
        ask=100.1,
        atr_14=2.0,
        rsi_14=55.0,
        adx_14=30.0
    )
    
    regime = classify_regime(market)
    strategy = get_strategy_for_regime(regime)
    print(f"Regime: {regime}")
    print(f"Strategy: {strategy}")
    print(f"Should trade: {should_trade(regime)}")
