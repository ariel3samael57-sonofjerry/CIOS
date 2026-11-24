"""
Kraken Research Module

Provides order book and volume signal extraction for paper trading.
Uses public Kraken API data only. No live orders, no keys, no secrets.
"""

import time
import logging
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Tuple

logger = logging.getLogger(__name__)


@dataclass
class OrderBookSnapshot:
    """Snapshot of the order book at a given timestamp."""
    timestamp: float
    bids: List[Tuple[float, float]]  # (price, size)
    asks: List[Tuple[float, float]]  # (price, size)


@dataclass
class VolumeSignal:
    """Volume-based signal features."""
    timestamp: float
    total_volume: float
    large_trades: List[Tuple[float, float]]  # (price, size)
    volume_spike: bool


class KrakenResearch:
    """
    Extracts research signals from public Kraken order book and trade data.
    
    Features:
    - Spread calculation
    - Depth imbalance
    - Volume spikes
    - Large wall detection
    """

    def __init__(self, pair: str = "XBTUSD", min_wall_size: float = 1.0):
        """
        Initialize research module.
        
        Args:
            pair: Trading pair (e.g., "XBTUSD")
            min_wall_size: Minimum size to consider a large wall
        """
        self.pair = pair
        self.min_wall_size = min_wall_size
        self._last_volume: Optional[float] = None
        self._volume_history: List[float] = []

    def calculate_spread(self, snapshot: OrderBookSnapshot) -> float:
        """
        Calculate the bid-ask spread.
        
        Args:
            snapshot: Order book snapshot
            
        Returns:
            Spread as absolute price difference
        """
        if not snapshot.bids or not snapshot.asks:
            return 0.0
        best_bid = snapshot.bids[0][0]
        best_ask = snapshot.asks[0][0]
        return best_ask - best_bid

    def calculate_depth_imbalance(self, snapshot: OrderBookSnapshot, levels: int = 10) -> float:
        """
        Calculate depth imbalance (bid volume vs ask volume).
        
        Args:
            snapshot: Order book snapshot
            levels: Number of levels to consider
            
        Returns:
            Imbalance ratio: (bid_vol - ask_vol) / (bid_vol + ask_vol)
            Range: [-1.0, 1.0] where positive favors bids
        """
        bid_vol = sum(size for _, size in snapshot.bids[:levels])
        ask_vol = sum(size for _, size in snapshot.asks[:levels])
        total = bid_vol + ask_vol
        if total == 0:
            return 0.0
        return (bid_vol - ask_vol) / total

    def detect_volume_spike(self, current_volume: float, window: int = 20) -> bool:
        """
        Detect volume spike compared to recent history.
        
        Args:
            current_volume: Current period volume
            window: Lookback window size
            
        Returns:
            True if volume spike detected
        """
        self._volume_history.append(current_volume)
        if len(self._volume_history) > window:
            self._volume_history.pop(0)
        
        if len(self._volume_history) < 5:
            return False
        
        avg = sum(self._volume_history[:-1]) / (len(self._volume_history) - 1)
        if avg == 0:
            return False
        
        # Spike if current volume is > 2x average
        return current_volume > 2 * avg

    def detect_large_walls(self, snapshot: OrderBookSnapshot) -> Dict[str, List[Tuple[float, float]]]:
        """
        Detect large walls in the order book.
        
        Args:
            snapshot: Order book snapshot
            
        Returns:
            Dict with 'bid_walls' and 'ask_walls' lists of (price, size)
        """
        bid_walls = [(price, size) for price, size in snapshot.bids if size >= self.min_wall_size]
        ask_walls = [(price, size) for price, size in snapshot.asks if size >= self.min_wall_size]
        return {
            "bid_walls": bid_walls,
            "ask_walls": ask_walls
        }

    def extract_features(self, snapshot: OrderBookSnapshot, current_volume: float) -> Dict[str, float]:
        """
        Extract all research features from a snapshot.
        
        Args:
            snapshot: Order book snapshot
            current_volume: Current period volume
            
        Returns:
            Dictionary of feature values
        """
        spread = self.calculate_spread(snapshot)
        imbalance = self.calculate_depth_imbalance(snapshot)
        spike = self.detect_volume_spike(current_volume)
        walls = self.detect_large_walls(snapshot)
        
        return {
            "spread": spread,
            "depth_imbalance": imbalance,
            "volume_spike": 1.0 if spike else 0.0,
            "num_bid_walls": float(len(walls["bid_walls"])),
            "num_ask_walls": float(len(walls["ask_walls"])),
            "total_bid_volume": sum(size for _, size in snapshot.bids),
            "total_ask_volume": sum(size for _, size in snapshot.asks),
        }
