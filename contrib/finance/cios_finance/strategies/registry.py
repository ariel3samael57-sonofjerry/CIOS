"""
Alpha Registry (from Kraken Alpha 13.0-reconstructed, extended with merged alphas)
==============================
Discovers and loads all Alpha modules. Separates live vs experimental.
"""

from __future__ import annotations

from typing import Dict, List

from .base import AlphaBase


class AlphaRegistry:
    def __init__(self):
        self._alphas: Dict[str, AlphaBase] = {}
        self._live: List[AlphaBase] = []
        self._experimental: List[AlphaBase] = []

    def register(self, alpha: AlphaBase) -> None:
        if alpha.alpha_id in self._alphas:
            raise ValueError(f"Duplicate alpha_id: {alpha.alpha_id}")
        self._alphas[alpha.alpha_id] = alpha
        if alpha.is_experimental or alpha.reconstructed:
            self._experimental.append(alpha)
        else:
            self._live.append(alpha)

    def get(self, alpha_id: str) -> AlphaBase | None:
        return self._alphas.get(alpha_id)

    def all(self) -> List[AlphaBase]:
        return list(self._alphas.values())

    def live_only(self) -> List[AlphaBase]:
        """Alphas allowed to influence live decisions."""
        return [a for a in self._alphas.values() if not (a.is_experimental or a.reconstructed)]

    def experimental_only(self) -> List[AlphaBase]:
        return [a for a in self._alphas.values() if a.is_experimental or a.reconstructed]

    def by_family(self, family: str) -> List[AlphaBase]:
        return [a for a in self._alphas.values() if a.family == family]

    def summary(self) -> dict:
        return {
            "total": len(self._alphas),
            "live_eligible": len(self.live_only()),
            "experimental_or_reconstructed": len(self.experimental_only()),
            "by_family": {
                fam: len(self.by_family(fam))
                for fam in ["trend", "momentum", "breakout", "mean_reversion", "volume", "relative_strength"]
            },
        }


def build_default_registry(config: dict | None = None) -> AlphaRegistry:
    """
    Build registry with reconstructed family examples.
    In a full system this would auto-discover alpha_09.py … alpha_68.py.
    """
    from .families.trend import AlphaTrendMTF
    from .families.momentum import AlphaMomentum
    from .families.breakout import AlphaBreakout
    from .families.mean_reversion import AlphaMeanReversion
    from .families.volume import AlphaVolumeConfirm
    from .families.relative_strength import AlphaRelativeStrength
    from .merged import MERGED_ALPHAS

    reg = AlphaRegistry()
    # These are reconstructed examples — all marked experimental/reconstructed
    for cls in [
        AlphaTrendMTF,
        AlphaMomentum,
        AlphaBreakout,
        AlphaMeanReversion,
        AlphaVolumeConfirm,
        AlphaRelativeStrength,
        *MERGED_ALPHAS,
    ]:
        reg.register(cls(config=config))

    return reg
