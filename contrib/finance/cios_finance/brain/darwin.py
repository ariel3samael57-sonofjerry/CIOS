"""NeoCortex V3 ``MarketCortex``: Darwin RL network + whale tracker.

torch loads only when a network is built. Fixes against the original:
* a ReLU was missing between the 64-unit and output layers (two linear
  layers in a row collapse into one);
* ``evolve`` regressed the max Q-value toward the reward regardless of the
  action taken; it now regresses Q[action].
"""

from __future__ import annotations

from typing import Any, Sequence

from ..features.indicators import whale_imbalance
from .ml import MissingDependency

ACTIONS = ("buy", "sell", "neutral")


def build_darwin_network(input_dim: int = 20):
    try:
        import torch.nn as nn
    except ImportError as exc:  # pragma: no cover - depends on extras
        raise MissingDependency("pip install torch (requirements-extras.txt)") from exc
    return nn.Sequential(
        nn.Linear(input_dim, 128),
        nn.ReLU(),
        nn.Linear(128, 64),
        nn.ReLU(),
        nn.Linear(64, len(ACTIONS)),
    )


class MarketCortex:
    def __init__(self, input_dim: int = 20, lr: float = 1e-3):
        self.input_dim = input_dim
        self.lr = lr
        self._model = None
        self._opt = None

    @staticmethod
    def whale_imbalance(order_book: dict[str, Any] | None) -> float:
        return whale_imbalance(order_book)

    def _ensure(self):
        if self._model is None:
            import torch

            self._model = build_darwin_network(self.input_dim)
            self._opt = torch.optim.Adam(self._model.parameters(), lr=self.lr)

    def act(self, state: Sequence[float]) -> str:
        import torch

        self._ensure()
        with torch.no_grad():
            q = self._model(torch.as_tensor(list(state), dtype=torch.float32))
        return ACTIONS[int(q.argmax())]

    def evolve(self, state: Sequence[float], action: int, reward: float) -> float:
        import torch

        self._ensure()
        q = self._model(torch.as_tensor(list(state), dtype=torch.float32))
        loss = (q[action] - torch.tensor(float(reward))) ** 2
        self._opt.zero_grad()
        loss.backward()
        self._opt.step()
        return float(loss)
