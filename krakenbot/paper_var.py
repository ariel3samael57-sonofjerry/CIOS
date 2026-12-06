"""Value-at-risk metrics for paper backtests (job #2568).

Paper only. This module reads numbers you give it (returns, equity curve
or a paper journal); it never places orders or talks to an exchange.

Conventions
-----------
* ``returns`` are simple per-period returns as fractions (0.01 = +1 %).
* VaR and expected shortfall (ES / CVaR) are reported as a positive loss
  fraction: ``var = 0.02`` means "with probability ``confidence`` the loss
  over one period does not exceed 2 % of equity".
* ``confidence`` is the VaR level, e.g. 0.95 or 0.99.

Methods
-------
* ``historical_var`` / ``historical_es``: empirical quantile of losses
  (linear interpolation, same as ``numpy.quantile(method="linear")``).
* ``parametric_var`` / ``parametric_es``: Gaussian (mean/stdev) model.
* ``cornish_fisher_var``: Gaussian quantile adjusted for skew and excess
  kurtosis, useful for fat-tailed crypto returns.
* ``scale_var``: square-root-of-time horizon scaling (an approximation
  that assumes i.i.d. returns; flagged in the report).
* ``kupiec_pof``: Kupiec proportion-of-failures backtest of a VaR series
  (likelihood-ratio statistic and p-value, chi-square with 1 dof).
* ``var_report``: one-call summary for a backtest.
"""

from __future__ import annotations

import itertools
import json
import math
import statistics
from collections.abc import Iterable, Sequence
from dataclasses import asdict, dataclass

__all__ = [
    "VarReport",
    "cornish_fisher_var",
    "historical_es",
    "historical_var",
    "kupiec_pof",
    "parametric_es",
    "parametric_var",
    "returns_from_equity",
    "returns_from_journal",
    "scale_var",
    "var_report",
]

_NORMAL = statistics.NormalDist()


def _check_confidence(confidence: float) -> None:
    if not 0.5 <= confidence < 1.0:
        raise ValueError("confidence must be in [0.5, 1.0)")


def _clean(returns: Iterable[float]) -> list[float]:
    out = []
    for r in returns:
        x = float(r)
        if not math.isfinite(x):
            raise ValueError("returns must be finite")
        out.append(x)
    if not out:
        raise ValueError("returns is empty")
    return out


def _quantile(sorted_xs: Sequence[float], q: float) -> float:
    """Linear-interpolated quantile of an already sorted list."""
    n = len(sorted_xs)
    if n == 1:
        return sorted_xs[0]
    pos = q * (n - 1)
    lo = math.floor(pos)
    hi = min(lo + 1, n - 1)
    frac = pos - lo
    return sorted_xs[lo] + (sorted_xs[hi] - sorted_xs[lo]) * frac


def returns_from_equity(equity: Iterable[float]) -> list[float]:
    """Simple returns from an ordered equity curve. Equity must stay > 0."""
    eq = [float(x) for x in equity]
    if len(eq) < 2:
        raise ValueError("need at least 2 equity points")
    if any(not math.isfinite(x) or x <= 0 for x in eq):
        raise ValueError("equity values must be finite and > 0")
    return [b / a - 1.0 for a, b in itertools.pairwise(eq)]


def historical_var(returns: Iterable[float], confidence: float = 0.95) -> float:
    """Empirical VaR (positive loss fraction; 0.0 if the quantile is a gain)."""
    _check_confidence(confidence)
    xs = sorted(_clean(returns))
    return max(0.0, -_quantile(xs, 1.0 - confidence))


def historical_es(returns: Iterable[float], confidence: float = 0.95) -> float:
    """Expected shortfall: mean loss of returns at or below the VaR quantile."""
    _check_confidence(confidence)
    xs = sorted(_clean(returns))
    cut = _quantile(xs, 1.0 - confidence)
    tail = [x for x in xs if x <= cut]
    return max(0.0, -statistics.fmean(tail))


def parametric_var(returns: Iterable[float], confidence: float = 0.95) -> float:
    """Gaussian VaR: -(mu + z * sigma) with z the (1 - confidence) quantile."""
    _check_confidence(confidence)
    xs = _clean(returns)
    if len(xs) < 2:
        raise ValueError("need at least 2 returns")
    mu = statistics.fmean(xs)
    sd = statistics.stdev(xs)
    z = _NORMAL.inv_cdf(1.0 - confidence)
    return max(0.0, -(mu + z * sd))


def parametric_es(returns: Iterable[float], confidence: float = 0.95) -> float:
    """Gaussian ES: -(mu - sigma * pdf(z) / (1 - confidence))."""
    _check_confidence(confidence)
    xs = _clean(returns)
    if len(xs) < 2:
        raise ValueError("need at least 2 returns")
    mu = statistics.fmean(xs)
    sd = statistics.stdev(xs)
    z = _NORMAL.inv_cdf(1.0 - confidence)
    return max(0.0, -(mu - sd * _NORMAL.pdf(z) / (1.0 - confidence)))


def _moments(xs: Sequence[float]) -> tuple[float, float, float, float]:
    n = len(xs)
    mu = statistics.fmean(xs)
    m2 = sum((x - mu) ** 2 for x in xs) / n
    if m2 == 0:
        return mu, 0.0, 0.0, 0.0
    m3 = sum((x - mu) ** 3 for x in xs) / n
    m4 = sum((x - mu) ** 4 for x in xs) / n
    return mu, statistics.stdev(xs), m3 / m2**1.5, m4 / m2**2 - 3.0


def cornish_fisher_var(returns: Iterable[float], confidence: float = 0.95) -> float:
    """Modified (Cornish-Fisher) VaR using sample skew and excess kurtosis."""
    _check_confidence(confidence)
    xs = _clean(returns)
    if len(xs) < 4:
        raise ValueError("need at least 4 returns")
    mu, sd, s, k = _moments(xs)
    z = _NORMAL.inv_cdf(1.0 - confidence)
    zcf = (
        z
        + (z * z - 1) * s / 6
        + (z**3 - 3 * z) * k / 24
        - (2 * z**3 - 5 * z) * s * s / 36
    )
    return max(0.0, -(mu + zcf * sd))


def scale_var(var_1: float, periods: float) -> float:
    """Square-root-of-time scaling of a one-period VaR (i.i.d. assumption)."""
    if var_1 < 0 or periods <= 0:
        raise ValueError("var_1 must be >= 0 and periods > 0")
    return var_1 * math.sqrt(periods)


def _chi2_1_sf(x: float) -> float:
    """Survival function of chi-square with 1 dof."""
    if x <= 0:
        return 1.0
    return math.erfc(math.sqrt(x / 2.0))


def kupiec_pof(exceptions: int, observations: int, confidence: float) -> tuple[float, float]:
    """Kupiec proportion-of-failures test.

    Returns ``(lr_statistic, p_value)``. A small p-value (< 0.05) means the
    observed exception rate is inconsistent with ``1 - confidence``.
    """
    _check_confidence(confidence)
    if observations <= 0 or not 0 <= exceptions <= observations:
        raise ValueError("need 0 <= exceptions <= observations and observations > 0")
    p = 1.0 - confidence
    n, x = observations, exceptions
    phat = x / n

    def ll(prob: float) -> float:
        total = 0.0
        if n - x:
            total += (n - x) * math.log(1.0 - prob)
        if x:
            total += x * math.log(prob)
        return total

    lr = -2.0 * (ll(p) - (ll(phat) if 0 < phat < 1 else 0.0))
    lr = max(lr, 0.0)
    return lr, _chi2_1_sf(lr)


def returns_from_journal(path: str, equity: float = 10_000.0) -> list[float]:
    """Per-trade returns on a fixed notional book from a paper journal.

    Reads PAPER_EXIT events (``pnl`` and ``fee`` fields) from a krakenbot
    journal JSONL and returns ``(pnl - fee) / equity`` per closed trade.
    Lines that are not valid JSON or not PAPER_EXIT are ignored.
    """
    if equity <= 0:
        raise ValueError("equity must be > 0")
    out = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            try:
                ev = json.loads(line)
            except ValueError:
                continue
            if not isinstance(ev, dict) or ev.get("event") != "PAPER_EXIT":
                continue
            try:
                pnl = float(ev.get("pnl", 0.0))
                fee = float(ev.get("fee", 0.0) or 0.0)
            except (TypeError, ValueError):
                continue
            out.append((pnl - fee) / equity)
    return out


@dataclass(frozen=True)
class VarReport:
    n: int
    confidence: float
    historical_var: float
    historical_es: float
    parametric_var: float
    parametric_es: float
    cornish_fisher_var: float
    exceptions: int
    kupiec_lr: float
    kupiec_p: float
    horizon: float
    horizon_var: float

    def as_dict(self) -> dict:
        return asdict(self)


def var_report(
    returns: Iterable[float], confidence: float = 0.95, horizon: float = 1.0
) -> VarReport:
    """Full VaR summary of a backtest return series.

    ``exceptions`` counts in-sample returns with a loss larger than the
    historical VaR; the Kupiec test on that count checks calibration.
    """
    xs = _clean(returns)
    if len(xs) < 4:
        raise ValueError("need at least 4 returns")
    hv = historical_var(xs, confidence)
    exc = sum(1 for x in xs if -x > hv)
    lr, p = kupiec_pof(exc, len(xs), confidence)
    return VarReport(
        n=len(xs),
        confidence=confidence,
        historical_var=hv,
        historical_es=historical_es(xs, confidence),
        parametric_var=parametric_var(xs, confidence),
        parametric_es=parametric_es(xs, confidence),
        cornish_fisher_var=cornish_fisher_var(xs, confidence),
        exceptions=exc,
        kupiec_lr=lr,
        kupiec_p=p,
        horizon=horizon,
        horizon_var=scale_var(hv, horizon),
    )


if __name__ == "__main__":  # pragma: no cover - manual paper-journal check
    import sys

    rets = returns_from_journal(sys.argv[1])
    print(json.dumps(var_report(rets, 0.95).as_dict(), indent=2))
