"""
Paper trading worker for Kraken AI Spot Bot.
Implements maker-only post-only limit orders with realistic fill simulation.
"""

import time
import json
import logging
from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any

logger = logging.getLogger(__name__)

@dataclass
class PaperOrder:
    """Represents a paper trading order."""
    order_id: str
    symbol: str
    side: str  # 'buy' or 'sell'
    price: float
    quantity: float
    status: str = 'open'  # 'open', 'filled', 'cancelled'
    created_at: float = field(default_factory=time.time)
    filled_at: Optional[float] = None
    fill_price: Optional[float] = None
    fees_paid: float = 0.0

class PaperWorker:
    """
    Simulates paper trading with maker-only post-only limit orders.
    Uses a realistic fill model where orders only fill if price trades through.
    """
    
    def __init__(self, maker_fee_rate: float = 0.0026):
        """
        Initialize paper worker.
        
        Args:
            maker_fee_rate: Fee rate for maker orders (default 0.26%)
        """
        self.maker_fee_rate = maker_fee_rate
        self.orders: List[PaperOrder] = []
        self._order_counter = 0
        
    def _generate_order_id(self) -> str:
        """Generate unique order ID."""
        self._order_counter += 1
        return f"paper-{self._order_counter}"
        
    def place_post_only_limit_order(
        self, 
        symbol: str, 
        side: str, 
        price: float, 
        quantity: float
    ) -> PaperOrder:
        """
        Place a post-only limit order.
        
        Args:
            symbol: Trading pair (e.g., 'XBTUSD')
            side: 'buy' or 'sell'
            price: Limit price
            quantity: Order quantity
            
        Returns:
            PaperOrder object
        """
        if side not in ('buy', 'sell'):
            raise ValueError(f"Invalid side: {side}")
        if price <= 0 or quantity <= 0:
            raise ValueError("Price and quantity must be positive")
            
        order = PaperOrder(
            order_id=self._generate_order_id(),
            symbol=symbol,
            side=side,
            price=price,
            quantity=quantity
        )
        self.orders.append(order)
        logger.info(f"Placed post-only limit {side} {quantity} {symbol} @ {price}")
        return order
        
    def simulate_fill(
        self, 
        order: PaperOrder, 
        current_price: float, 
        timestamp: Optional[float] = None
    ) -> bool:
        """
        Simulate order fill based on realistic market movement.
        
        Fill logic:
        - Buy orders fill if current_price <= order.price
        - Sell orders fill if current_price >= order.price
        
        Args:
            order: The paper order to check
            current_price: Current market price
            timestamp: Optional timestamp for fill
            
        Returns:
            True if order was filled, False otherwise
        """
        if order.status != 'open':
            return False
            
        should_fill = False
        if order.side == 'buy' and current_price <= order.price:
            should_fill = True
        elif order.side == 'sell' and current_price >= order.price:
            should_fill = True
            
        if should_fill:
            order.status = 'filled'
            order.filled_at = timestamp or time.time()
            order.fill_price = order.price
            # Calculate maker fees
            notional = order.fill_price * order.quantity
            order.fees_paid = notional * self.maker_fee_rate
            logger.info(
                f"Order {order.order_id} filled: {order.side} {order.quantity} "
                f"{order.symbol} @ {order.fill_price}, fees: {order.fees_paid:.4f}"
            )
            return True
            
        return False
        
    def get_open_orders(self) -> List[PaperOrder]:
        """Get all open orders."""
        return [o for o in self.orders if o.status == 'open']
        
    def get_filled_orders(self) -> List[PaperOrder]:
        """Get all filled orders."""
        return [o for o in self.orders if o.status == 'filled']
        
    def calculate_total_fees(self) -> float:
        """Calculate total fees paid on filled orders."""
        return sum(o.fees_paid for o in self.get_filled_orders())
        
    def cancel_order(self, order_id: str) -> bool:
        """Cancel an open order."""
        for order in self.orders:
            if order.order_id == order_id and order.status == 'open':
                order.status = 'cancelled'
                logger.info(f"Cancelled order {order_id}")
                return True
        return False


# --- appended from PR #206 (KRAKEN F7) ---
"""
Paper trading worker for Kraken AI Spot Bot.
Implements volatility-adjusted position sizing (F7).
"""

import math
from dataclasses import dataclass
from typing import Optional


@dataclass
class SizingConfig:
    """Configuration for volatility-adjusted position sizing."""
    paper_equity: float = 100_000.0  # $100k paper equity
    risk_per_trade: float = 0.01     # 1% risk per trade
    atr_period: int = 14             # ATR calculation period
    min_order_size: float = 0.001    # Kraken min order size (base currency)
    max_exposure_per_coin: float = 0.10  # 10% max exposure per coin
    fee_rate: float = 0.0026         # Kraken taker fee (0.26%)


def calculate_atr(highs: list[float], lows: list[float], closes: list[float], period: int = 14) -> float:
    """
    Calculate Average True Range (ATR).
    
    Args:
        highs: List of high prices
        lows: List of low prices
        closes: List of close prices
        period: ATR period
    
    Returns:
        ATR value
    """
    if len(highs) < period or len(lows) < period or len(closes) < period:
        return 0.0
    true_ranges = []
    for i in range(1, len(closes)):
        tr1 = abs(highs[i] - lows[i])
        tr2 = abs(highs[i] - closes[i-1])
        tr3 = abs(lows[i] - closes[i-1])
        true_ranges.append(max(tr1, tr2, tr3))
    
    if len(true_ranges) < period:
        return 0.0
    # Use the last `period` true ranges
    recent_trs = true_ranges[-period:]
    return sum(recent_trs) / period


def calculate_position_size(
    current_price: float,
    atr_value: float,
    config: SizingConfig
) -> float:
    """
    Calculate volatility-adjusted position size.
    
    Position size = (Equity * Risk Per Trade) / (ATR * Multiplier)
    Capped by max exposure per coin and min order size.
    
    Args:
        current_price: Current market price
        atr_value: Average True Range value
        config: Sizing configuration
    
    Returns:
        Position size in base currency units
    """
    if current_price <= 0 or atr_value <= 0:
        return 0.0
    # Base position size based on risk
    risk_amount = config.paper_equity * config.risk_per_trade
    
    # ATR multiplier: assume 2x ATR as stop distance
    stop_distance = atr_value * 2.0
    
    if stop_distance <= 0:
        return 0.0
    # Position size in base currency
    position_size = risk_amount / stop_distance
    
    # Cap by max exposure per coin
    max_exposure_value = config.paper_equity * config.max_exposure_per_coin
    max_position_size = max_exposure_value / current_price
    
    if position_size > max_position_size:
        position_size = max_position_size
    
    # Check min order size
    if position_size < config.min_order_size:
        return 0.0
    # Round to 8 decimal places for Kraken
    return round(position_size, 8)


def calculate_order_value(
    position_size: float,
    current_price: float,
    config: SizingConfig
) -> float:
    """
    Calculate order value in quote currency (USD) including fees.
    
    Args:
        position_size: Position size in base currency
        current_price: Current market price
        config: Sizing configuration
    
    Returns:
        Order value in USD
    """
    if position_size <= 0 or current_price <= 0:
        return 0.0
    base_value = position_size * current_price
    fee = base_value * config.fee_rate
    return base_value + fee


def validate_position(
    position_size: float,
    current_price: float,
    config: SizingConfig
) -> tuple[bool, str]:
    """
    Validate position size against constraints.
    
    Args:
        position_size: Position size in base currency
        current_price: Current market price
        config: Sizing configuration
    
    Returns:
        Tuple of (is_valid, error_message)
    """
    if position_size <= 0:
        return False, "Position size must be positive"
    
    if position_size < config.min_order_size:
        return False, f"Position size {position_size} below min {config.min_order_size}"
    
    order_value = position_size * current_price
    max_exposure = config.paper_equity * config.max_exposure_per_coin
    
    if order_value > max_exposure:
        return False, f"Order value {order_value:.2f} exceeds max exposure {max_exposure:.2f}"
    
    return True, ""


@dataclass
class ShadowPosition:
    """Represents a position in a shadow paper book."""
    symbol: str
    side: str  # 'buy' or 'sell'
    size: float
    entry_price: float
    entry_time: float
    unrealized_pnl: float = 0.0
    realized_pnl: float = 0.0


@dataclass
class ShadowPaperBook:
    """
    In-memory shadow paper trading book for a single research candidate.
    
    This book simulates paper trading in isolation. It:
    - Maintains its own positions and cash balance
    - Processes signals independently
    - Logs events with SHADOW_ prefix
    - Has no effect on the main paper book
    """
    candidate_id: str
    initial_cash: float = 10000.0
    cash: float = field(init=False)
    positions: Dict[str, ShadowPosition] = field(init=False, default_factory=dict)
    event_log: List[Dict[str, Any]] = field(init=False, default_factory=list)
    created_at: float = field(init=False, default_factory=time.time)
    
    def __post_init__(self):
        self.cash = self.initial_cash
        self._log_event("SHADOW_INIT", {
            "candidate_id": self.candidate_id,
            "initial_cash": self.initial_cash
        })
    
    def _log_event(self, event_type: str, data: Dict[str, Any]) -> None:
        """Log an event with SHADOW_ prefix."""
        event = {
            "timestamp": time.time(),
            "event_type": event_type,
            "candidate_id": self.candidate_id,
            "data": data
        }
        self.event_log.append(event)
    
    def on_bar(self, bar: Dict[str, Any]) -> None:
        """
        Process a new bar and update unrealized PnL.
        
        Args:
            bar: Dictionary with 'symbol', 'price', 'timestamp'
        """
        symbol = bar.get("symbol")
        price = bar.get("price")
        
        if symbol and price and symbol in self.positions:
            pos = self.positions[symbol]
            if pos.side == "buy":
                pos.unrealized_pnl = (price - pos.entry_price) * pos.size
            else:  # sell
                pos.unrealized_pnl = (pos.entry_price - price) * pos.size
            
            self._log_event("SHADOW_BAR_UPDATE", {
                "symbol": symbol,
                "price": price,
                "unrealized_pnl": pos.unrealized_pnl
            })
    
    def on_signal(self, signal: Dict[str, Any]) -> None:
        """
        Process a trading signal.
        
        Args:
            signal: Dictionary with 'symbol', 'side', 'size', 'price'
        """
        symbol = signal.get("symbol")
        side = signal.get("side")
        size = signal.get("size", 0.0)
        price = signal.get("price")
        
        if not all([symbol, side, price]):
            return
        
        if side not in ("buy", "sell"):
            return
        
        # Check if we have enough cash for buys
        if side == "buy" and size * price > self.cash:
            self._log_event("SHADOW_REJECT_INSUFFICIENT_CASH", {
                "symbol": symbol,
                "required": size * price,
                "available": self.cash
            })
            return
        
        # Execute the trade
        if side == "buy":
            self.cash -= size * price
            self.positions[symbol] = ShadowPosition(
                symbol=symbol,
                side="buy",
                size=size,
                entry_price=price,
                entry_time=time.time()
            )
        else:  # sell
            self.cash += size * price
            if symbol in self.positions:
                del self.positions[symbol]
        
        self._log_event("SHADOW_TRADE", {
            "symbol": symbol,
            "side": side,
            "size": size,
            "price": price
        })
    
    def get_summary(self) -> Dict[str, Any]:
        """Get a summary of the shadow book state."""
        total_unrealized = sum(pos.unrealized_pnl for pos in self.positions.values())
        return {
            "candidate_id": self.candidate_id,
            "cash": self.cash,
            "positions": len(self.positions),
            "total_unrealized_pnl": total_unrealized,
            "event_count": len(self.event_log)
        }
