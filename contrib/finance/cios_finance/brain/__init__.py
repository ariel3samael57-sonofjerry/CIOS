"""Signal brains. Heavy ML libraries (sklearn, torch) load only when used."""

from .hurst_fourier import HurstFourierBrain  # noqa: F401
from .ml import DirectionClassifier, MissingDependency  # noqa: F401
from .darwin import MarketCortex  # noqa: F401
