"""Alpha strategies. Every alpha is shadow-only until promoted (see README)."""

from .base import AlphaBase, AlphaSignal  # noqa: F401
from .registry import AlphaRegistry, build_default_registry  # noqa: F401
