"""
Grid trading strategy for ranging markets.

Paper-only implementation. No live orders.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional
import math


@dataclass
class GridConfig:
    """Configuration for the grid strategy."""
    lower_bound: float
    upper_bound: float
    num_levels: int
    order_size: float
    fee_rate: float  # e.g., 0.0026 for 0.26%

    def __post_init__(self):
        if self.lower_bound >= self.upper_bound:
            raise ValueError("lower_bound must be less than upper_bound")
        if self.num_levels < 2:
            raise ValueError("num_levels must be at least 2")
        if self.order_size <= 0:
            raise ValueError("order_size must be positive")
        if self.fee_rate < 0:
            raise ValueError("fee_rate must be non-negative")


@dataclass
class GridLevel:
    """A single grid level."""
    price: float
    side: str  # 'buy' or 'sell'
    size: float
    filled: bool = False


class GridStrategy:
    """
    Grid trading strategy for ranging markets.
    
    - Bounded range [lower_bound, upper_bound]
    - Fixed number of levels
    - Fee-aware spacing (spacing > round-trip fees)
    - Auto-disable on breakout (price exits range)
    """

    def __init__(self, config: GridConfig):
        self.config = config
        self.levels: List[GridLevel] = []
        self.active = True
        self._build_grid()

    def _build_grid(self):
        """Build grid levels with fee-aware spacing."""
        self.levels = []
        price_step = (self.config.upper_bound - self.config.lower_bound) / (self.config.num_levels - 1)
        
        # Check if spacing is sufficient to cover round-trip fees
        # Round-trip fee cost per trade = 2 * fee_rate * price
        # We need price_step > 2 * fee_rate * avg_price
        avg_price = (self.config.lower_bound + self.config.upper_bound) / 2
        min_step_for_fees = 2 * self.config.fee_rate * avg_price
        
        if price_step <= min_step_for_fees:
            raise ValueError(
                f"Grid spacing {price_step:.6f} is too small to cover round-trip fees "
                f"(min required: {min_step_for_fees:.6f}). Increase range or reduce levels."
            )

        for i in range(self.config.num_levels):
            price = self.config.lower_bound + i * price_step
            # Alternate buy/sell: even indices are buys, odd are sells
            side = 'buy' if i % 2 == 0 else 'sell'
            self.levels.append(GridLevel(
                price=price,
                side=side,
                size=self.config.order_size
            ))

    def on_price_update(self, current_price: float) -> List[GridLevel]:
        """
        Process a price update. Returns list of newly triggered levels.
        
        Auto-disables if price breaks out of the grid range.
        """
        if not self.active:
            return []

        # Check for breakout
        if current_price < self.config.lower_bound or current_price > self.config.upper_bound:
            self.active = False
            return []

        triggered = []
        for level in self.levels:
            if level.filled:
                continue
            
            # Trigger buy if price drops to or below level
            # Trigger sell if price rises to or above level
            if level.side == 'buy' and current_price <= level.price:
                level.filled = True
                triggered.append(level)
            elif level.side == 'sell' and current_price >= level.price:
                level.filled = True
                triggered.append(level)

        return triggered

    def reset(self):
        """Reset all levels to unfilled state."""
        for level in self.levels:
            level.filled = False
        self.active = True

    def is_active(self) -> bool:
        """Check if strategy is still active (not broken out)."""
        return self.active

    def get_open_levels(self) -> List[GridLevel]:
        """Get all unfilled levels."""
        return [l for l in self.levels if not l.filled]

    def get_filled_levels(self) -> List[GridLevel]:
        """Get all filled levels."""
        return [l for l in self.levels if l.filled]


def create_grid_strategy(
    lower_bound: float,
    upper_bound: float,
    num_levels: int,
    order_size: float,
    fee_rate: float = 0.0026
) -> GridStrategy:
    """Factory function to create a GridStrategy."""
    config = GridConfig(
        lower_bound=lower_bound,
        upper_bound=upper_bound,
        num_levels=num_levels,
        order_size=order_size,
        fee_rate=fee_rate
    )
    return GridStrategy(config)


# --- appended from PR #201 (KRAKEN F2) ---
"""
Kraken Bot Strategies: Signal Confluence and Chop/Regime Filter

Paper-only module. No live trading.
Requires >=2 agreeing signals for entry.
Skips entries in low-ADX/choppy regimes.
"""

from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
import math


@dataclass
class Signal:
    """Represents a single trading signal."""
    name: str
    direction: int  # 1 for long, -1 for short, 0 for neutral
    strength: float = 1.0  # 0.0 to 1.0
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class RegimeState:
    """Represents the current market regime."""
    adx: float
    is_choppy: bool
    trend_strength: float  # 0.0 to 1.0


class SignalConfluenceFilter:
    """
    Filters signals based on confluence and market regime.
    
    Requirements:
    - At least 2 agreeing signals required for entry
    - Skip entries in low-ADX/choppy regimes
    - Measure false-positive rate before/after per signal
    """
    
    def __init__(self, min_signals: int = 2, min_adx: float = 20.0):
        """
        Initialize the confluence filter.
        
        Args:
            min_signals: Minimum number of agreeing signals required (default: 2)
            min_adx: Minimum ADX value to consider regime non-choppy (default: 20.0)
        """
        self.min_signals = min_signals
        self.min_adx = min_adx
        self._signal_stats: Dict[str, Dict[str, int]] = {}
    
    def _update_signal_stats(self, signal_name: str, was_correct: bool):
        """Update statistics for a signal's performance."""
        if signal_name not in self._signal_stats:
            self._signal_stats[signal_name] = {'total': 0, 'correct': 0}
        
        self._signal_stats[signal_name]['total'] += 1
        if was_correct:
            self._signal_stats[signal_name]['correct'] += 1
    
    def get_false_positive_rate(self, signal_name: str) -> float:
        """
        Get the false positive rate for a specific signal.
        
        Args:
            signal_name: Name of the signal
            
        Returns:
            False positive rate (0.0 to 1.0), or 0.0 if no data
        """
        stats = self._signal_stats.get(signal_name)
        if not stats or stats['total'] == 0:
            return 0.0
        
        false_positives = stats['total'] - stats['correct']
        return false_positives / stats['total']
    
    def assess_regime(self, adx: float) -> RegimeState:
        """
        Assess the current market regime based on ADX.
        
        Args:
            adx: Average Directional Index value
            
        Returns:
            RegimeState object describing the regime
        """
        is_choppy = adx < self.min_adx
        trend_strength = min(1.0, max(0.0, (adx - self.min_adx) / (50.0 - self.min_adx))) if adx >= self.min_adx else 0.0
        
        return RegimeState(
            adx=adx,
            is_choppy=is_choppy,
            trend_strength=trend_strength
        )
    
    def filter_signals(self, signals: List[Signal], adx: float) -> Optional[int]:
        """
        Filter signals based on confluence and regime.
        
        Args:
            signals: List of signals to evaluate
            adx: Current ADX value
            
        Returns:
            Direction (1 for long, -1 for short) if entry is allowed, None otherwise
        """
        # Assess regime
        regime = self.assess_regime(adx)
        
        # Skip entries in choppy regimes
        if regime.is_choppy:
            return None
        
        # Count agreeing signals by direction
        long_signals = [s for s in signals if s.direction == 1]
        short_signals = [s for s in signals if s.direction == -1]
        
        # Require minimum number of agreeing signals
        if len(long_signals) >= self.min_signals:
            return 1
        elif len(short_signals) >= self.min_signals:
            return -1
        
        return None
    
    def record_outcome(self, signals: List[Signal], direction: int, was_correct: bool):
        """
        Record the outcome of a trade for signal performance tracking.
        
        Args:
            signals: List of signals that were used
            direction: Direction of the trade (1 or -1)
            was_correct: Whether the trade was profitable
        """
        for signal in signals:
            if signal.direction == direction:
                self._update_signal_stats(signal.name, was_correct)


# Default instance for use in the bot
confluence_filter = SignalConfluenceFilter(min_signals=2, min_adx=20.0)


# --- appended from PR #203 (KRAKEN F4) ---
"""
krakenbot.strategies
=====================

Smart DCA (Dollar‑Cost Averaging) strategy with a hard cap on the number of
adds.  The implementation is deliberately lightweight and pure‑Python so that
it can be exercised in the paper‑only test harness without any external
dependencies.

The core entry point is :func:`smart_dca` which, given the current position,
historical price data and a set of risk parameters, returns a list of order
instructions for the next execution cycle.

The strategy follows the rules described in the CIOS “KRAKEN F4” specification:

* **Add cap** – at most ``max_adds`` additional buy orders may be placed during
  the life of the position.
* **Exposure limit** – the total notional exposure per coin must not exceed
  ``max_exposure_per_coin`` (expressed as a fraction of the total portfolio).
* **Catastrophic stop** – if the unrealised loss exceeds ``catastrophic_stop``
  (fraction of the entry price) no further adds are placed.
* **Exit rule** – positions are only exited when the realised profit exceeds the
  accumulated fees (``fees``) plus a breakeven buffer.

The function returns a list of dictionaries that can be fed directly to the
order‑placement layer of the bot.  Each dictionary contains the keys
``symbol``, ``side`` (``'buy'`` or ``'sell'``), ``quantity`` and ``price``.
"""


from dataclasses import dataclass
from typing import List, Dict, Sequence

@dataclass(frozen=True)
class Position:
    """Current position for a single asset."""
    symbol: str
    entry_price: float          # Weighted average entry price
    quantity: float            # Positive for long, negative for short
    adds_placed: int            # Number of DCA adds already placed
    realised_fees: float        # Accumulated fees paid on this position

def _unrealised_loss_pct(position: Position, current_price: float) -> float:
    """Return the unrealised loss as a fraction of the entry price."""
    if position.quantity == 0:
        return 0.0
    direction = 1 if position.quantity > 0 else -1
    pnl = direction * (current_price - position.entry_price) * abs(position.quantity)
    return -pnl / (position.entry_price * abs(position.quantity))

def smart_dca(
    position: Position,
    price_history: Sequence[float],
    *,
    max_adds: int = 5,
    max_exposure_per_coin: float = 0.20,
    catastrophic_stop: float = 0.30,
    fees: float = 0.0015,
    portfolio_value: float = 100_000.0,
    add_fraction: float = 0.02,
) -> List[Dict[str, object]]:
    """
    Generate order instructions for a Smart DCA strategy.

    Parameters
    ----------
    position: Position
        Current position for the asset.
    price_history: Sequence[float]
        Recent price points (most recent last).  Used to compute the current price.
    max_adds: int
        Hard cap on the number of additional buy orders.
    max_exposure_per_coin: float
        Maximum allowed exposure as a fraction of the total portfolio.
    catastrophic_stop: float
        Loss fraction beyond which no further adds are placed.
    fees: float
        Per‑trade fee fraction (e.g., 0.0015 for 0.15%).
    portfolio_value: float
        Total portfolio value used to compute exposure limits.
    add_fraction: float
        Fraction of the portfolio to use for each DCA add.

    Returns
    -------
    List[Dict[str, object]]
        Order dictionaries ready for submission.
    """
    if not price_history:
        return []

    current_price = price_history[-1]
    orders: List[Dict[str, object]] = []

    # 1. Check catastrophic stop – stop adding if loss exceeds threshold.
    loss_pct = _unrealised_loss_pct(position, current_price)
    if loss_pct >= catastrophic_stop:
        # No further adds; consider exiting if loss is too large.
        return orders

    # 2. Determine if we can add more based on the hard cap.
    if position.adds_placed >= max_adds:
        return orders

    # 3. Compute current exposure and ensure we stay under the per‑coin limit.
    current_exposure = abs(position.quantity) * current_price
    max_exposure = max_exposure_per_coin * portfolio_value
    if current_exposure >= max_exposure:
        return orders

    # 4. Determine add size – a fixed fraction of the portfolio, capped by the
    #    remaining exposure allowance.
    target_add_notional = add_fraction * portfolio_value
    remaining_exposure = max_exposure - current_exposure
    add_notional = min(target_add_notional, remaining_exposure)
    if add_notional <= 0:
        return orders

    add_quantity = add_notional / current_price
    # Round to 8 decimal places (typical for crypto) to avoid excessive precision.
    add_quantity = round(add_quantity, 8)

    if add_quantity <= 0:
        return orders

    orders.append({
        "symbol": position.symbol,
        "side": "buy",
        "quantity": add_quantity,
        "price": current_price,
    })
    return orders


# --- Research entry signals (job #390, repaired 2026-12-05) ---
# Candidate entry signals behind genes defaulting to 0; paper only.
# Incoming Signal renamed to EntrySignal: main already defines Signal
# (confluence filter) with a different shape.

@dataclass
class Bar:
    """A single OHLCV bar."""
    ts: int          # unix timestamp (seconds)
    open: float
    high: float
    low: float
    close: float
    volume: float


@dataclass
class EntrySignal:
    """An entry signal with metadata."""
    ts: int
    side: str         # 'long' or 'short'
    price: float
    reason: str
    strength: float   # 0.0 to 1.0


def compute_atr(bars: List[Bar], period: int = 14) -> List[float]:
    """Compute Average True Range."""
    if len(bars) < period + 1:
        return [0.0] * len(bars)

    trs = [0.0]
    for i in range(1, len(bars)):
        h = bars[i].high
        l = bars[i].low
        pc = bars[i - 1].close
        tr = max(h - l, abs(h - pc), abs(l - pc))
        trs.append(tr)

    atrs = [0.0] * len(bars)
    # Initial ATR
    atrs[period] = sum(trs[1:period + 1]) / period
    for i in range(period + 1, len(bars)):
        atrs[i] = (atrs[i - 1] * (period - 1) + trs[i]) / period

    return atrs


def compute_ema(values: List[float], period: int) -> List[float]:
    """Compute Exponential Moving Average."""
    if not values:
        return []
    k = 2.0 / (period + 1)
    emas = [values[0]]
    for i in range(1, len(values)):
        emas.append(values[i] * k + emas[-1] * (1 - k))
    return emas


def signal_1h_trend_5m_pullback(
    bars_1h: List[Bar],
    bars_5m: List[Bar],
    trend_period: int = 20,
    pullback_atr_mult: float = 1.0,
) -> Optional[EntrySignal]:
    """
    1h trend + 5m pullback entry.

    Long: 1h EMA(trend_period) rising, 5m price pulls back to within
          pullback_atr_mult * ATR below 1h EMA.
    Short: mirror.
    """
    if len(bars_1h) < trend_period + 2 or len(bars_5m) < 2:
        return None

    closes_1h = [b.close for b in bars_1h]
    ema_1h = compute_ema(closes_1h, trend_period)

    # Trend direction: compare last two EMA values
    if len(ema_1h) < 2:
        return None

    ema_now = ema_1h[-1]
    ema_prev = ema_1h[-2]

    atrs_5m = compute_atr(bars_5m, period=14)
    atr_now = atrs_5m[-1] if atrs_5m else 0.0
    if atr_now <= 0:
        return None

    last_5m_close = bars_5m[-1].close

    # Long: 1h trend up, 5m pullback
    if ema_now > ema_prev:
        threshold = ema_now - pullback_atr_mult * atr_now
        if last_5m_close <= threshold:
            strength = min(1.0, (threshold - last_5m_close) / atr_now)
            return EntrySignal(
                ts=bars_5m[-1].ts,
                side='long',
                price=last_5m_close,
                reason='1h_trend_5m_pullback',
                strength=strength,
            )

    # Short: 1h trend down, 5m bounce
    if ema_now < ema_prev:
        threshold = ema_now + pullback_atr_mult * atr_now
        if last_5m_close >= threshold:
            strength = min(1.0, (last_5m_close - threshold) / atr_now)
            return EntrySignal(
                ts=bars_5m[-1].ts,
                side='short',
                price=last_5m_close,
                reason='1h_trend_5m_pullback',
                strength=strength,
            )

    return None


def signal_atr_expansion_breakout(
    bars: List[Bar],
    atr_period: int = 14,
    expansion_mult: float = 1.5,
) -> Optional[EntrySignal]:
    """
    ATR-expansion breakout entry.

    Long: close breaks above prior high by expansion_mult * ATR.
    Short: close breaks below prior low by expansion_mult * ATR.
    """
    if len(bars) < atr_period + 2:
        return None

    atrs = compute_atr(bars, period=atr_period)
    atr_now = atrs[-1]
    if atr_now <= 0:
        return None

    last = bars[-1]
    prior_high = max(b.high for b in bars[-atr_period - 1:-1])
    prior_low = min(b.low for b in bars[-atr_period - 1:-1])

    if last.close > prior_high + expansion_mult * atr_now:
        strength = min(1.0, (last.close - prior_high) / (expansion_mult * atr_now))
        return EntrySignal(
            ts=last.ts,
            side='long',
            price=last.close,
            reason='atr_expansion_breakout',
            strength=strength,
        )

    if last.close < prior_low - expansion_mult * atr_now:
        strength = min(1.0, (prior_low - last.close) / (expansion_mult * atr_now))
        return EntrySignal(
            ts=last.ts,
            side='short',
            price=last.close,
            reason='atr_expansion_breakout',
            strength=strength,
        )

    return None


def signal_volume_confirmed_range_break(
    bars: List[Bar],
    range_period: int = 20,
    vol_mult: float = 1.5,
) -> Optional[EntrySignal]:
    """
    Volume-confirmed range break entry.

    Long: close breaks above range high AND volume > vol_mult * avg volume.
    Short: close breaks below range low AND volume > vol_mult * avg volume.
    """
    if len(bars) < range_period + 1:
        return None

    window = bars[-range_period - 1:-1]
    range_high = max(b.high for b in window)
    range_low = min(b.low for b in window)
    avg_vol = sum(b.volume for b in window) / range_period

    last = bars[-1]

    if last.close > range_high and last.volume > vol_mult * avg_vol:
        strength = min(1.0, last.volume / (vol_mult * avg_vol))
        return EntrySignal(
            ts=last.ts,
            side='long',
            price=last.close,
            reason='volume_confirmed_range_break',
            strength=strength,
        )

    if last.close < range_low and last.volume > vol_mult * avg_vol:
        strength = min(1.0, last.volume / (vol_mult * avg_vol))
        return EntrySignal(
            ts=last.ts,
            side='short',
            price=last.close,
            reason='volume_confirmed_range_break',
            strength=strength,
        )

    return None
