"""
Sideways Mean-Reversion Sleeve

Gated by ADX low/range regime. Uses Bollinger Bands and RSI for mean reversion
entries, ATR-based stops, spread filter (ATR >= 3x spread), and time stop.
Pre-registered parameters, no runtime tuning.
"""
from dataclasses import dataclass
from typing import Optional
import math


@dataclass(frozen=True)
class SidewaysParams:
    """Pre-registered parameters (no tuning at runtime)."""
    adx_period: int = 14
    adx_threshold: float = 20.0          # ADX below this = range regime
    bb_period: int = 20
    bb_std: float = 2.0
    rsi_period: int = 14
    rsi_oversold: float = 30.0
    rsi_overbought: float = 70.0
    atr_period: int = 14
    atr_mult_sl: float = 1.5             # stop loss = entry +/- atr_mult_sl * ATR
    atr_mult_tp: float = 2.0             # take profit = entry +/- atr_mult_tp * ATR
    spread_atr_ratio_min: float = 3.0    # ATR >= 3 * spread
    time_stop_bars: int = 48             # max bars in trade
    min_bars_between_trades: int = 5     # cooldown


@dataclass
class SidewaysState:
    """Runtime state (no persistent tuning)."""
    bars_since_trade: int = 0
    in_position: bool = False
    position_side: int = 0               # +1 long, -1 short
    entry_price: float = 0.0
    entry_bar: int = 0
    stop_price: float = 0.0
    target_price: float = 0.0


def _sma(values: list[float], period: int) -> Optional[float]:
    if len(values) < period:
        return None
    return sum(values[-period:]) / period


def _stddev(values: list[float], period: int, mean: Optional[float] = None) -> Optional[float]:
    if len(values) < period:
        return None
    if mean is None:
        mean = _sma(values, period)
    if mean is None:
        return None
    variance = sum((x - mean) ** 2 for x in values[-period:]) / period
    return math.sqrt(variance)


def _rsi(closes: list[float], period: int) -> Optional[float]:
    if len(closes) < period + 1:
        return None
    gains = []
    losses = []
    for i in range(-period, 0):
        diff = closes[i] - closes[i - 1]
        if diff >= 0:
            gains.append(diff)
            losses.append(0.0)
        else:
            gains.append(0.0)
            losses.append(-diff)
    avg_gain = sum(gains) / period
    avg_loss = sum(losses) / period
    if avg_loss == 0:
        return 100.0
    rs = avg_gain / avg_loss
    return 100.0 - (100.0 / (1.0 + rs))


def _atr(highs: list[float], lows: list[float], closes: list[float], period: int) -> Optional[float]:
    if len(highs) < period + 1 or len(lows) < period + 1 or len(closes) < period + 1:
        return None
    trs = []
    for i in range(-period, 0):
        h = highs[i]
        l = lows[i]
        pc = closes[i - 1]
        tr = max(h - l, abs(h - pc), abs(l - pc))
        trs.append(tr)
    return sum(trs) / period


def _adx(highs: list[float], lows: list[float], closes: list[float], period: int) -> Optional[float]:
    """Simplified ADX (Wilder's smoothing omitted for determinism; uses SMA)."""
    if len(highs) < period + 1 or len(lows) < period + 1 or len(closes) < period + 1:
        return None
    plus_dm = []
    minus_dm = []
    trs = []
    for i in range(-period, 0):
        h, l, pc = highs[i], lows[i], closes[i - 1]
        up = h - highs[i - 1]
        down = lows[i - 1] - l
        plus_dm.append(up if up > down and up > 0 else 0.0)
        minus_dm.append(down if down > up and down > 0 else 0.0)
        tr = max(h - l, abs(h - pc), abs(l - pc))
        trs.append(tr)
    atr_val = sum(trs) / period
    if atr_val == 0:
        return 0.0
    plus_di = 100.0 * (sum(plus_dm) / period) / atr_val
    minus_di = 100.0 * (sum(minus_dm) / period) / atr_val
    dx = 100.0 * abs(plus_di - minus_di) / (plus_di + minus_di) if (plus_di + minus_di) > 0 else 0.0
    return dx


def sideways_signal(
    highs: list[float],
    lows: list[float],
    closes: list[float],
    spreads: list[float],
    params: SidewaysParams,
    state: SidewaysState,
) -> tuple[int, SidewaysState]:
    """
    Returns (signal, new_state).
    signal: +1 long entry, -1 short entry, 0 no action, 2 exit long, -2 exit short.
    """
    new_state = SidewaysState(
        bars_since_trade=state.bars_since_trade + 1,
        in_position=state.in_position,
        position_side=state.position_side,
        entry_price=state.entry_price,
        entry_bar=state.entry_bar,
        stop_price=state.stop_price,
        target_price=state.target_price,
    )

    # Need enough bars for all indicators
    min_bars = max(params.adx_period, params.bb_period, params.rsi_period, params.atr_period) + 2
    if len(closes) < min_bars or len(spreads) < 1:
        return 0, new_state

    # Current spread (use latest)
    spread = spreads[-1]

    # Regime filter: ADX low
    adx_val = _adx(highs, lows, closes, params.adx_period)
    if adx_val is None or adx_val >= params.adx_threshold:
        # Not in range regime; exit any position
        if new_state.in_position:
            sig = -2 if new_state.position_side > 0 else 2
            new_state.in_position = False
            new_state.position_side = 0
            new_state.bars_since_trade = 0
            return sig, new_state
        return 0, new_state

    # Spread filter: ATR >= 3 * spread
    atr_val = _atr(highs, lows, closes, params.atr_period)
    if atr_val is None or atr_val < params.spread_atr_ratio_min * spread:
        return 0, new_state

    # Indicators
    bb_mid = _sma(closes, params.bb_period)
    bb_std = _stddev(closes, params.bb_period, bb_mid)
    rsi_val = _rsi(closes, params.rsi_period)

    if bb_mid is None or bb_std is None or rsi_val is None:
        return 0, new_state

    bb_upper = bb_mid + params.bb_std * bb_std
    bb_lower = bb_mid - params.bb_std * bb_std
    price = closes[-1]

    # Manage existing position
    if new_state.in_position:
        new_state.bars_since_trade = len(closes) - 1 - new_state.entry_bar

        # Time stop
        if new_state.bars_since_trade >= params.time_stop_bars:
            sig = -2 if new_state.position_side > 0 else 2
            new_state.in_position = False
            new_state.position_side = 0
            new_state.bars_since_trade = 0
            return sig, new_state

        # Stop / target
        if new_state.position_side > 0:
            if price <= new_state.stop_price:
                new_state.in_position = False
                new_state.position_side = 0
                new_state.bars_since_trade = 0
                return -2, new_state
            if price >= new_state.target_price:
                new_state.in_position = False
                new_state.position_side = 0
                new_state.bars_since_trade = 0
                return -2, new_state
        else:
            if price >= new_state.stop_price:
                new_state.in_position = False
                new_state.position_side = 0
                new_state.bars_since_trade = 0
                return 2, new_state
            if price <= new_state.target_price:
                new_state.in_position = False
                new_state.position_side = 0
                new_state.bars_since_trade = 0
                return 2, new_state

        return 0, new_state

    # No position: check entry conditions (mean reversion)
    if new_state.bars_since_trade < params.min_bars_between_trades:
        return 0, new_state

    # Long: price at lower band, RSI oversold
    if price <= bb_lower and rsi_val <= params.rsi_oversold:
        new_state.in_position = True
        new_state.position_side = 1
        new_state.entry_price = price
        new_state.entry_bar = len(closes) - 1
        new_state.stop_price = price - params.atr_mult_sl * atr_val
        new_state.target_price = price + params.atr_mult_tp * atr_val
        new_state.bars_since_trade = 0
        return 1, new_state

    # Short: price at upper band, RSI overbought
    if price >= bb_upper and rsi_val >= params.rsi_overbought:
        new_state.in_position = True
        new_state.position_side = -1
        new_state.entry_price = price
        new_state.entry_bar = len(closes) - 1
        new_state.stop_price = price + params.atr_mult_sl * atr_val
        new_state.target_price = price - params.atr_mult_tp * atr_val
        new_state.bars_since_trade = 0
        return -1, new_state

    return 0, new_state


# Backward-compat alias for tests
SidewaysMRSleeve = sideways_signal
SidewaysParams.__doc__ = "Pre-registered parameters for sideways mean-reversion sleeve."
SidewaysState.__doc__ = "Runtime state for sideways mean-reversion sleeve."
