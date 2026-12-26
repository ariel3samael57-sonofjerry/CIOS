"""Shared financial-analysis math library (botlib).

Paper-trading bots only (Kraken crypto arm + OANDA forex arm). Paper
only — never live trading, never real money.

Pure stdlib (``math``, ``statistics``) — no third-party dependencies, so
both arms can import it without dependency risk.

This package also carries the sibling news-sentiment modules
(``sentiment``, ``event_study``, ``news_strategy``), built alongside the
math library; they are imported directly (``from botlib import
sentiment``), not re-exported here.
"""

from .indicators import (
    sma, ema, wma, macd, adx, ichimoku, parabolic_sar,
    rsi, stochastic, williams_r, roc, cci,
    bollinger, atr, keltner, donchian, historical_volatility,
    obv, vwap, accumulation_distribution,
    fibonacci_retracements, pivot_points,
    rolling_correlation, cointegration, zscore,
    volatility_regime, trend_vs_range, hurst,
)
from .strategies import (
    REGISTRY, make_strategy, combine_signals, composite_strategy,
    sample_candidates,
    STRATEGY_CLASSES, STRATEGY_CLASS_TAGS,
    strategies_by_class, classes_of_strategy,
    backtest_strategy, class_metrics, kelly_size_for,
    ema_cross, macd_trend, adx_trend, rsi_mean_reversion,
    bollinger_mean_reversion, zscore_mean_reversion, momentum,
    donchian_breakout, bollinger_squeeze_breakout, atr_breakout,
    atr_stop_target, pairs_zscore,
    rsi_ema_scalp, swing_breakout, position_trend,
    aggressive_momentum_breakout,
)
from .backtest import backtest
from .validate import validate_strategy, t_test_pvalue, benjamini_hochberg
from .advanced import (
    garch_fit, garch_forecast, ewma_volatility, forecast_volatility,
    detect_regimes, regime_persistence,
    kelly_fraction, risk_of_ruin,
    ou_half_life, ou_half_life_detail,
)
from .trials import record_trial, load_trials
from .self_analysis import (
    analyze_trades, compare_live_vs_backtest,
    detect_failure_patterns, improvement_directives,
)
from .failure_analysis import (
    record_failure, load_failures,
    analyze_failures, decision_rule_changes,
    trade_to_failure, gate_rejection_to_failure,
)

__version__ = "0.1.0"

__all__ = [
    "sma", "ema", "wma", "macd", "adx", "ichimoku", "parabolic_sar",
    "rsi", "stochastic", "williams_r", "roc", "cci",
    "bollinger", "atr", "keltner", "donchian", "historical_volatility",
    "obv", "vwap", "accumulation_distribution",
    "fibonacci_retracements", "pivot_points",
    "rolling_correlation", "cointegration", "zscore",
    "volatility_regime", "trend_vs_range", "hurst",
    "REGISTRY", "make_strategy", "combine_signals", "composite_strategy",
    "sample_candidates",
    "STRATEGY_CLASSES", "STRATEGY_CLASS_TAGS",
    "strategies_by_class", "classes_of_strategy",
    "backtest_strategy", "class_metrics", "kelly_size_for",
    "ema_cross", "macd_trend", "adx_trend", "rsi_mean_reversion",
    "bollinger_mean_reversion", "zscore_mean_reversion", "momentum",
    "donchian_breakout", "bollinger_squeeze_breakout", "atr_breakout",
    "atr_stop_target", "pairs_zscore",
    "rsi_ema_scalp", "swing_breakout", "position_trend",
    "aggressive_momentum_breakout",
    "backtest",
    "validate_strategy", "t_test_pvalue", "benjamini_hochberg",
    "garch_fit", "garch_forecast", "ewma_volatility",
    "forecast_volatility", "detect_regimes", "regime_persistence",
    "kelly_fraction", "risk_of_ruin",
    "ou_half_life", "ou_half_life_detail",
    "record_trial", "load_trials",
    "analyze_trades", "compare_live_vs_backtest",
    "detect_failure_patterns", "improvement_directives",
    "record_failure", "load_failures",
    "analyze_failures", "decision_rule_changes",
    "trade_to_failure", "gate_rejection_to_failure",
]
