"""
Paper trading worker for Kraken AI Spot Bot.
Implements maker-only post-only limit orders with realistic fill simulation.
"""

import time
import logging
from dataclasses import dataclass, field
from typing import Optional, List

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
