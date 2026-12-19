def candidate_gen(candidates):
    ignore = {"macd", "ema_cross", "rvol", "momentum"}
    return [c for c in candidates if c.get("flag") not in ignore]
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


# --- appended from PR #205 (KRAKEN F6) ---
"""
Research module for Kraken AI Spot Bot.
Provides sentiment and news filtering using free public data sources.
"""

import requests
import logging
from datetime import datetime, timedelta
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)

class SentimentFilter:
    """
    Filter trading signals based on market sentiment from free sources.
    Uses Fear & Greed Index and public news trend counts.
    """
    
    def __init__(self, min_sentiment_score: float = 0.3, max_sentiment_score: float = 0.7):
        """
        Initialize the sentiment filter.
        
        Args:
            min_sentiment_score: Minimum acceptable sentiment score (0.0 to 1.0)
            max_sentiment_score: Maximum acceptable sentiment score (0.0 to 1.0)
        """
        self.min_sentiment_score = min_sentiment_score
        self.max_sentiment_score = max_sentiment_score
        self.last_update: Optional[datetime] = None
        self.current_sentiment: Optional[float] = None
        
    def fetch_fear_greed_index(self) -> Optional[float]:
        """
        Fetch the current Fear & Greed Index from a free API.
        
        Returns:
            Normalized sentiment score (0.0 to 1.0) or None if fetch fails
        """
        try:
            # Using alternative.me's free Fear & Greed Index API
            response = requests.get(
                "https://api.alternative.me/fng/?limit=1",
                timeout=5
            )
            response.raise_for_status()
            
            data = response.json()
            if data.get("data") and len(data["data"]) > 0:
                # Convert 0-100 scale to 0.0-1.0
                value = int(data["data"][0]["value"])
                return value / 100.0
        except Exception as e:
            logger.warning(f"Failed to fetch Fear & Greed Index: {e}")
            return None
    
    def fetch_news_trend_score(self) -> Optional[float]:
        """
        Fetch a simple news trend score from free public sources.
        This is a placeholder for integration with free news APIs.
        
        Returns:
            Normalized sentiment score (0.0 to 1.0) or None if fetch fails
        """
        try:
            # Placeholder: In production, this would query free news APIs
            # For now, return a neutral score
            return 0.5
        except Exception as e:
            logger.warning(f"Failed to fetch news trend score: {e}")
            return None
    
    def get_combined_sentiment(self) -> Optional[float]:
        """
        Calculate combined sentiment score from multiple sources.
        
        Returns:
            Combined sentiment score (0.0 to 1.0) or None if all sources fail
        """
        scores = []
        
        fng_score = self.fetch_fear_greed_index()
        if fng_score is not None:
            scores.append(fng_score)
            
        news_score = self.fetch_news_trend_score()
        if news_score is not None:
            scores.append(news_score)
            
        if not scores:
            return None
            
        # Simple average of available scores
        combined = sum(scores) / len(scores)
        self.current_sentiment = combined
        self.last_update = datetime.utcnow()
        
        return combined
    
    def is_signal_allowed(self, signal_type: str) -> bool:
        """
        Check if a trading signal is allowed based on current sentiment.
        
        Args:
            signal_type: Type of signal ('buy' or 'sell')
            
        Returns:
            True if signal is allowed, False otherwise
        """
        if self.current_sentiment is None:
            # If no sentiment data, allow signals by default (fail-open for paper trading)
            logger.debug("No sentiment data available, allowing signal by default")
            return True
            
        if signal_type == 'buy':
            # For buys, we want sentiment above minimum threshold
            return self.current_sentiment >= self.min_sentiment_score
        elif signal_type == 'sell':
            # For sells, we want sentiment below maximum threshold
            return self.current_sentiment <= self.max_sentiment_score
        else:
            logger.warning(f"Unknown signal type: {signal_type}")
            return False

def create_sentiment_filter(min_score: float = 0.3, max_score: float = 0.7) -> SentimentFilter:
    """
    Factory function to create a SentimentFilter instance.
    
    Args:
        min_score: Minimum acceptable sentiment score
        max_score: Maximum acceptable sentiment score
        
    Returns:
        Configured SentimentFilter instance
    """
    return SentimentFilter(min_sentiment_score=min_score, max_sentiment_score=max_score)


# --- appended from PR #214 (time-of-day gene) ---
"""
Research module for Kraken AI Spot Bot.

Contains research genes and validation logic.
"""

from datetime import datetime, timezone
from zoneinfo import ZoneInfo

ET = ZoneInfo("America/New_York")

# Research gene: Time-of-day false positive rates
# Data: Nov 16-23 week
# 16:00-20:00 ET: 87% false positive rate
# 04:00-08:00 ET: 59% false positive rate
TIME_OF_DAY_FP_RATES = {
    "16_20_ET": 0.87,
    "04_08_ET": 0.59,
}

# Validation state
# Requires at least 3 more weeks of data before promotion
TIME_OF_DAY_WEEKS_COLLECTED = 1  # Nov 16-23 week
TIME_OF_DAY_MIN_WEEKS_REQUIRED = 4  # 1 + 3 more weeks


def get_time_of_day_fp_rate(hour_et: int) -> float | None:
    """
    Get the false positive rate for a given hour in ET.
    
    Args:
        hour_et: Hour in Eastern Time (0-23)
        
    Returns:
        False positive rate as float, or None if no data available
    """
    if 16 <= hour_et < 20:
        return TIME_OF_DAY_FP_RATES["16_20_ET"]
    elif 4 <= hour_et < 8:
        return TIME_OF_DAY_FP_RATES["04_08_ET"]
    return None


def is_time_of_day_gene_validated() -> bool:
    """
    Check if the time-of-day gene has enough data for promotion.
    
    Returns:
        True if at least 3 more weeks of data have been collected
    """
    return TIME_OF_DAY_WEEKS_COLLECTED >= TIME_OF_DAY_MIN_WEEKS_REQUIRED

# --- Candidate generation: weak-flag exclusion (job #2535, PAPER ONLY) ---
# Self-dev research found these entry flags weakest: each had a win rate
# under 0.26 and net pnl below -4.3 over 78-169 paper trades. Candidate
# generation ignores them; they stay available to analysis and reporting.
EXCLUDED_CANDIDATE_FLAGS = frozenset({"macd", "ema_cross", "rvol", "momentum"})


def _flag_name(flag: str) -> str:
    """Normalise 'flag:macd' / 'MACD' / ' macd ' to 'macd'."""
    return flag.strip().lower().removeprefix("flag:")


def candidate_flags(flags, excluded=EXCLUDED_CANDIDATE_FLAGS) -> list[str]:
    """Return flags usable for candidate generation, order kept, de-duplicated."""
    seen = set()
    out = []
    for flag in flags:
        name = _flag_name(flag)
        if not name or name in excluded or name in seen:
            continue
        seen.add(name)
        out.append(name)
    return out


def generate_candidates(flag_stats: dict[str, dict[str, float]],
                        excluded=EXCLUDED_CANDIDATE_FLAGS,
                        min_trades: int = 30) -> list[str]:
    """
    Rank candidate flags from per-flag paper stats.

    flag_stats maps flag -> {"trades": n, "win_rate": wr, "pnl": p}.
    Excluded flags and flags with fewer than min_trades trades are skipped;
    the rest are ordered by win rate, then pnl, both descending.
    """
    rows = []
    for flag, st in flag_stats.items():
        name = _flag_name(flag)
        if name in excluded or st.get("trades", 0) < min_trades:
            continue
        rows.append((st.get("win_rate", 0.0), st.get("pnl", 0.0), name))
    rows.sort(key=lambda r: (-r[0], -r[1], r[2]))
    return [r[2] for r in rows]


if __name__ == "__main__":
    # Simple test
    filter_instance = create_sentiment_filter()
    sentiment = filter_instance.get_combined_sentiment()
    if sentiment is not None:
        print(f"Current sentiment: {sentiment:.3f}")
        print(f"Buy allowed: {filter_instance.is_signal_allowed('buy')}")
        print(f"Sell allowed: {filter_instance.is_signal_allowed('sell')}")
    else:
        print("Could not fetch sentiment data")
