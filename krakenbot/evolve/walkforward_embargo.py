"""Walk-forward with an embargo gap between train and test (jobs #4668/#5713).

Paper only, read-only on cached OHLC. ``embargo_splits`` builds anchored
(expanding-train) walk-forward folds: each fold's training data ends ``embargo``
bars *before* its test block starts, so nothing that overlaps the test block's
lookback or open trades is used for fitting. ``assert_no_leak`` checks that
property on any list of splits. ``oos_report`` picks the best SMA pair on each
fold's train data and scores it on the test block, with and without the gap,
so the effect of the embargo can be read off real candles.
"""

from __future__ import annotations

import argparse
import json
from collections.abc import Sequence

Split = tuple[int, int, int]  # (train_end_exclusive, test_start, test_end_exclusive)


def embargo_splits(n: int, n_folds: int = 4, embargo: int = 0, test_frac: float = 0.4) -> list[Split]:
    """Anchored folds: train is ``[0, test_start - embargo)``; the last ``test_frac`` is test."""
    if n_folds < 1:
        raise ValueError("n_folds must be >= 1")
    if embargo < 0:
        raise ValueError("embargo must be >= 0")
    if not 0 < test_frac < 1:
        raise ValueError("test_frac must be in (0, 1)")
    size = int(n * test_frac) // n_folds
    if size < 1:
        raise ValueError("series too short")
    first = n - size * n_folds
    out: list[Split] = []
    for k in range(n_folds):
        start = first + k * size
        train_end = start - embargo
        if train_end < 2:
            raise ValueError("embargo leaves no training data")
        out.append((train_end, start, start + size))
    return out


def assert_no_leak(splits: Sequence[Split], embargo: int) -> None:
    """Raise if any train block comes within ``embargo`` bars of its test block or overlaps it."""
    for train_end, test_start, test_end in splits:
        if test_start - train_end < embargo:
            raise AssertionError(f"gap {test_start - train_end} < embargo {embargo}")
        if test_end <= test_start:
            raise AssertionError("empty test block")


def _best_pair(closes: Sequence[float], grid, fee: float):
    from krakenbot.evolve.wf_stability import sma_trade_returns

    best, best_score = None, None
    for f, s in grid:
        eq = 1.0
        for r in sma_trade_returns(closes, f, s, fee):
            eq *= 1 + r
        if best_score is None or eq > best_score:
            best, best_score = (f, s), eq
    return best


def _score(closes: Sequence[float], pair, fee: float) -> float:
    from krakenbot.evolve.wf_stability import sma_trade_returns

    eq = 1.0
    for r in sma_trade_returns(closes, pair[0], pair[1], fee):
        eq *= 1 + r
    return eq - 1


def oos_folds(closes: Sequence[float], embargo: int = 0, n_folds: int = 4, grid=None,
              fee: float = 0.0026) -> list[dict]:
    """Per fold: chosen pair (best on train) and its return on the test block."""
    from krakenbot.evolve.wf_stability import DEFAULT_GRID

    grid = grid or DEFAULT_GRID
    out = []
    for train_end, start, end in embargo_splits(len(closes), n_folds, embargo):
        pair = _best_pair(closes[:train_end], grid, fee)
        out.append({"pair": pair, "oos": _score(closes[start:end], pair, fee)})
    return out


def oos_report(paths: Sequence, embargo: int = 96, n_folds: int = 4, fee: float = 0.0026) -> dict:
    """Mean out-of-sample return with no gap vs ``embargo`` bars, over files long enough."""
    from krakenbot.evolve.wf_stability import load_closes

    a_all, b_all, changed, folds, files = [], [], 0, 0, 0
    for p in paths:
        closes = load_closes(p)
        try:
            a = oos_folds(closes, 0, n_folds, fee=fee)
            b = oos_folds(closes, embargo, n_folds, fee=fee)
        except ValueError:
            continue
        files += 1
        for x, y in zip(a, b):
            a_all.append(x["oos"])
            b_all.append(y["oos"])
            folds += 1
            changed += x["pair"] != y["pair"]
    mean = lambda v: sum(v) / len(v) if v else 0.0
    return {"files": files, "folds": folds, "embargo": embargo, "mean_oos_no_gap": mean(a_all),
            "mean_oos_embargo": mean(b_all), "pair_changed_share": changed / folds if folds else 0.0}


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Walk-forward embargo effect on Kraken OHLC (jobs #4668/#5713).")
    ap.add_argument("csv", nargs="+", help="Kraken OHLC CSVs (read-only)")
    ap.add_argument("--embargo", type=int, default=96, help="bars between train end and test start")
    ap.add_argument("--folds", type=int, default=4)
    a = ap.parse_args(argv)
    print(json.dumps(oos_report(a.csv, a.embargo, a.folds), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
