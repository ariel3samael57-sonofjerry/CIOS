"""Tests for forexbot/session_volatility.py (job #5373, paper study only)."""

import json
import sys
from datetime import datetime, timedelta
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "forexbot"))

import session_volatility as sv


def make(pair="EUR_USD", days=30, quiet=0.0005, busy=0.0020, busy_hours=range(13, 17)):
    t0 = datetime(2026, 1, 5)  # a Monday
    times, high, low = [], [], []
    for k in range(days * 24):
        dt = t0 + timedelta(hours=k)
        r = busy if dt.hour in busy_hours else quiet
        times.append(dt.strftime("%Y-%m-%dT%H:%M:%SZ"))
        low.append(1.1)
        high.append(1.1 + r)
    return {"times": times, "high": high, "low": low}


def test_pip_size_and_sessions():
    assert sv.pip_size("USD_JPY") == 0.01 and sv.pip_size("EUR_USD") == 0.0001
    assert [sv.session_of_hour(h) for h in (0, 7, 8, 12, 13, 16, 17, 20, 21, 23)] == [
        "asian", "asian", "london", "london", "overlap", "overlap", "ny", "ny", "late", "late"]
    with pytest.raises(ValueError):
        sv.session_of_hour(24)


def test_hourly_ranges_skip_weekends_and_bad_rows():
    s = make(days=14)
    s["high"][5] = float("nan")
    s["high"][6] = 0.5       # high < low
    rows = sv.hourly_ranges(s, "EUR_USD")
    assert all(datetime.fromisoformat(t[:19]).weekday() < 5 for t, _, _ in rows)
    assert len(rows) == 10 * 24 - 2
    with pytest.raises(ValueError):
        sv.hourly_ranges({"times": ["a"], "high": [], "low": []}, "EUR_USD")


def test_by_hour_and_shares_sum_to_one():
    rows = sv.hourly_ranges(make(), "EUR_USD")
    h = sv.by_hour(rows)
    assert len(h) == 24 and h[14] == pytest.approx(20.0) and h[3] == pytest.approx(5.0)
    sh = sv.session_shares(h)
    assert sum(sh.values()) == pytest.approx(1.0)
    assert sh["overlap"] > 4 / 24      # busier than uniform
    with pytest.raises(ValueError):
        sv.session_shares({0: 0.0})


def test_intensity_relative_to_mean():
    h = sv.by_hour(sv.hourly_ranges(make(), "EUR_USD"))
    it = sv.per_hour_intensity(h)
    assert it["overlap"] > 1.0 > it["asian"]


def test_study_ranks_and_halves_agree_on_synthetic():
    candles = {"pairs": {"EUR_USD": make(), "USD_JPY": make("USD_JPY", busy=0.20, quiet=0.05)}}
    out = sv.study(candles)
    assert set(out["pairs"]) == {"EUR_USD", "USD_JPY"}
    assert out["pairs"]["EUR_USD"]["busiest_hour_utc"] in range(13, 17)
    for key in ("pooled_intensity", "first_half_intensity", "second_half_intensity"):
        assert max(out[key], key=out[key].get) == "overlap"


def test_short_series_skipped_and_cli(tmp_path, capsys):
    candles = {"pairs": {"EUR_USD": make(), "GBP_USD": {"times": ["2026-01-05T00:00:00Z"],
                                                         "high": [1.2], "low": [1.1]}}}
    p = tmp_path / "c.json"
    p.write_text(json.dumps(candles))
    assert sv.main([str(p)]) == 0
    out = json.loads(capsys.readouterr().out)
    assert list(out["pairs"]) == ["EUR_USD"]
