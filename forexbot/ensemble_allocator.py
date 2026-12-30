"""
Ensemble allocator with vol-targeting, correlation matrix, and drawdown throttle.
Paper-only: no live orders, propose-only with executed=False.
"""
from __future__ import annotations
import numpy as np
from dataclasses import dataclass
from typing import List, Dict, Optional
from collections import deque


@dataclass
class SleeveState:
    name: str
    target_vol: float
    current_weight: float = 0.0
    recent_returns: deque = None
    max_weight: float = 0.5
    min_weight: float = 0.0

    def __post_init__(self):
        if self.recent_returns is None:
            self.recent_returns = deque(maxlen=252)


@dataclass
class AllocationResult:
    weights: Dict[str, float]
    correlation_matrix: np.ndarray
    portfolio_vol: float
    drawdown_throttle: float
    executed: bool = False


class EnsembleAllocator:
    def __init__(
        self,
        sleeves: List[SleeveState],
        target_portfolio_vol: float = 0.10,
        correlation_window: int = 63,
        max_sleeve_weight: float = 0.5,
        drawdown_throttle_threshold: float = 0.10,
        drawdown_throttle_factor: float = 0.5,
    ):
        self.sleeves = {s.name: s for s in sleeves}
        self.target_portfolio_vol = target_portfolio_vol
        self.correlation_window = correlation_window
        self.max_sleeve_weight = max_sleeve_weight
        self.drawdown_throttle_threshold = drawdown_throttle_threshold
        self.drawdown_throttle_factor = drawdown_throttle_factor
        self._correlation_matrix: Optional[np.ndarray] = None
        self._sleeve_names = [s.name for s in sleeves]

    def update_returns(self, sleeve_name: str, return_val: float) -> None:
        if sleeve_name in self.sleeves:
            self.sleeves[sleeve_name].recent_returns.append(return_val)
            self._correlation_matrix = None

    def _compute_correlation_matrix(self) -> np.ndarray:
        n = len(self._sleeve_names)
        if n == 0:
            return np.eye(0)

        returns_matrix = []
        min_len = float('inf')
        for name in self._sleeve_names:
            returns = list(self.sleeves[name].recent_returns)
            if len(returns) < 2:
                returns = [0.0] * self.correlation_window
            returns_matrix.append(returns[-self.correlation_window:])
            min_len = min(min_len, len(returns_matrix[-1]))

        if min_len < 2:
            return np.eye(n)

        trimmed = [r[-min_len:] for r in returns_matrix]
        arr = np.array(trimmed, dtype=float)
        corr = np.corrcoef(arr)
        corr = np.nan_to_num(corr, nan=0.0, posinf=1.0, neginf=-1.0)
        np.fill_diagonal(corr, 1.0)
        return corr

    def _compute_sleeve_vols(self) -> Dict[str, float]:
        vols = {}
        for name in self._sleeve_names:
            returns = list(self.sleeves[name].recent_returns)
            if len(returns) >= 2:
                vol = float(np.std(returns, ddof=1) * np.sqrt(252))
            else:
                vol = self.sleeves[name].target_vol
            vols[name] = max(vol, 1e-6)
        return vols

    def _equal_risk_weights(self, vols: Dict[str, float]) -> Dict[str, float]:
        inv_vols = {k: 1.0 / v for k, v in vols.items()}
        total_inv = sum(inv_vols.values())
        if total_inv == 0:
            return {k: 1.0 / len(vols) for k in vols}
        return {k: v / total_inv for k, v in inv_vols.items()}

    def _apply_correlation_adjustment(
        self, weights: Dict[str, float], corr: np.ndarray
    ) -> Dict[str, float]:
        n = len(self._sleeve_names)
        if n <= 1:
            return weights

        w_vec = np.array([weights[name] for name in self._sleeve_names])
        portfolio_var = w_vec @ corr @ w_vec
        if portfolio_var <= 0:
            return weights

        target_var = self.target_portfolio_vol ** 2
        scale = np.sqrt(target_var / portfolio_var)
        scaled = w_vec * scale

        result = {}
        for i, name in enumerate(self._sleeve_names):
            result[name] = float(np.clip(scaled[i], self.sleeves[name].min_weight, self.sleeves[name].max_weight))

        total = sum(result.values())
        if total > 0:
            result = {k: v / total for k, v in result.items()}
        return result

    def _compute_drawdown_throttle(self) -> float:
        max_dd = 0.0
        for name in self._sleeve_names:
            returns = list(self.sleeves[name].recent_returns)
            if len(returns) < 2:
                continue
            cum = np.cumprod(1.0 + np.array(returns))
            peak = np.maximum.accumulate(cum)
            dd = (peak - cum) / peak
            max_dd = max(max_dd, float(np.max(dd)))

        if max_dd >= self.drawdown_throttle_threshold:
            return self.drawdown_throttle_factor
        return 1.0

    def allocate(self) -> AllocationResult:
        corr = self._compute_correlation_matrix()
        self._correlation_matrix = corr

        vols = self._compute_sleeve_vols()
        weights = self._equal_risk_weights(vols)
        weights = self._apply_correlation_adjustment(weights, corr)

        throttle = self._compute_drawdown_throttle()
        weights = {k: v * throttle for k, v in weights.items()}

        w_vec = np.array([weights[name] for name in self._sleeve_names])
        portfolio_vol = float(np.sqrt(w_vec @ corr @ w_vec)) if len(w_vec) > 0 else 0.0

        for name in self._sleeve_names:
            self.sleeves[name].current_weight = weights[name]

        return AllocationResult(
            weights=weights,
            correlation_matrix=corr,
            portfolio_vol=portfolio_vol,
            drawdown_throttle=throttle,
            executed=False,
        )

    def get_correlation_matrix(self) -> np.ndarray:
        if self._correlation_matrix is None:
            self._correlation_matrix = self._compute_correlation_matrix()
        return self._correlation_matrix


def create_default_allocator(
    sleeve_names: List[str],
    target_vols: Optional[List[float]] = None,
    target_portfolio_vol: float = 0.10,
) -> EnsembleAllocator:
    if target_vols is None:
        target_vols = [0.15] * len(sleeve_names)
    sleeves = [
        SleeveState(name=n, target_vol=v, max_weight=0.5, min_weight=0.0)
        for n, v in zip(sleeve_names, target_vols)
    ]
    return EnsembleAllocator(sleeves, target_portfolio_vol=target_portfolio_vol)
