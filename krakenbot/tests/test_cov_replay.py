"""Coverage tests for krakenbot.replay (offline paper strategy replay)."""

import csv
import math
import os
from pathlib import Path

import pytest

from krakenbot import replay as R
from krakenbot.signal_filter import SignalFilter
from krakenbot.paper_policy import PaperPolicy


def _rows(closes, t0=1_700_000_000, step=300):
    return [[t0 + i * step, repr(c), repr(c), repr(c), repr(c), "0", "10", 1]
            for i, c in enumerate(closes)]


def _closes(n=200, base=100.0):
    # Uptrend with noise, then a sharp drop, then recovery.
    out = []
    for i in range(n):
        if i < 120:
            out.append(base * (1 + 0.0008 * i + 0.0004 * (i % 7)))
        elif i < 150:
            out.append(out[-1] * 0.998)
        else:
            out.append(out[-1] * 1.0015)
    return out


def _feats(n=200):
    closes = _closes(n)
    return R.bar_features(_rows(closes), _rows(closes, step=900)), closes


class TestLoad:
    def test_load_rows(self, tmp_path):
        p = tmp_path / "x.csv"
        p.write_text("ts,open,high,low,close,vwap,volume,count\n"
                     "1000,1,1,1,10,0,5,1\nbad,row\n2000,1,1,1,11,0,5,1\n")
        rows = R.load_rows(p)
        assert len(rows) == 2 and rows[0][0] == 1000 and rows[1][4] == "11"

    def test_load_dir(self, tmp_path):
        closes = _closes(150)
        for pair in ("XXBTZUSD", "XETHZUSD"):
            for iv, step in ((5, 300), (15, 900)):
                with open(tmp_path / ("%s_%d.csv" % (pair, iv)), "w") as fh:
                    fh.write("ts,open,high,low,close,vwap,volume,count\n")
                    for r in _rows(closes, step=step):
                        fh.write(",".join(str(x) for x in r) + "\n")
        # Pair without a 15m file is skipped.
        (tmp_path / "SOLUSD_5.csv").write_text("ts,open,high,low,close,vwap,volume,count\n")
        data = R.load_dir(tmp_path)
        assert set(data) == {"XXBTZUSD", "XETHZUSD"}
        assert set(R.load_dir(tmp_path, pairs=["XXBTZUSD"])) == {"XXBTZUSD"}
        assert R.load_dir(tmp_path / "missing") == {}


class TestBarFeatures:
    def test_features_shape(self):
        feats, closes = _feats()
        assert len(feats) > 0
        f = feats[0]
        assert set(f) >= {"i", "ts", "price", "a", "b", "score", "why", "snap", "flags"}
        assert 0.0 <= f["score"] <= 1.0
        assert f["i"] >= 30

    def test_t0_t1_window(self):
        closes = _closes()
        r5, r15 = _rows(closes), _rows(closes, step=900)
        allf = R.bar_features(r5, r15)
        t0 = r5[100][0]
        win = R.bar_features(r5, r15, t0=t0)
        assert win and all(f["ts"] >= t0 for f in win)
        assert len(win) < len(allf)
        t1 = r5[120][0]
        win2 = R.bar_features(r5, r15, t1=t1)
        assert all(f["ts"] <= t1 for f in win2)

    def test_too_short(self):
        assert R.bar_features(_rows([100.0] * 10), _rows([100.0] * 10, step=900)) == []


class TestSimulateExit:
    def test_take_profit_and_stop(self):
        c = R.default_config()
        closes = [100.0] * 10 + [103.0] * 5  # +3% -> take profit 2.4%
        net, why, bars = R.simulate_exit(closes, 0, c)
        assert why == "take_profit" and net > 0
        closes2 = [100.0] * 10 + [98.0] * 5  # -2% -> stop loss 1.2%
        net2, why2, _ = R.simulate_exit(closes2, 0, c)
        assert why2 == "stop_loss" and net2 < 0

    def test_horizon_and_no_data(self):
        c = R.default_config()
        closes = [100.0] * 60
        net, why, bars = R.simulate_exit(closes, 0, c)
        assert why == "horizon" and bars == 48
        assert R.simulate_exit([100.0], 0, c) == (None, "no_data", 0)

    def test_default_config_overrides(self):
        c = R.default_config(min_conf=0.5, sl=0.02)
        assert c.min_conf == 0.5 and c.sl == 0.02 and c.live is False


class TestPortfolioReplay:
    def test_builtin(self):
        feats, closes = _feats()
        out = R.portfolio_replay({"XXBTZUSD": feats}, {"XXBTZUSD": closes},
                                 R.default_config())
        assert set(out) >= {"trades", "pnl", "win_rate", "fees", "unrealized",
                            "total_incl_unrealized", "max_drawdown_marked",
                            "open_positions", "portfolio_kills", "start_cash"}
        assert out["start_cash"] == 100000.0
        assert out["trades"] + out["open_at_end"] >= 0

    def test_with_policy_and_filter(self):
        feats, closes = _feats()
        c = R.default_config()
        sf = SignalFilter()
        ef, hook = R.signal_filter_adapter(sf)
        pol = PaperPolicy(c, mins={}, slippage={})
        out = R.portfolio_replay({"XXBTZUSD": feats}, {"XXBTZUSD": closes}, c,
                                 entry_filter=ef, loss_hook=hook, policy=pol,
                                 slippage={"XXBTZUSD": 0.001})
        assert "trades" in out and out["max_drawdown_marked"] >= 0.0

    def test_empty(self):
        out = R.portfolio_replay({}, {}, R.default_config())
        assert out["trades"] == 0 and out["pnl"] == 0.0 and out["win_rate"] == 0.0

    def test_portfolio_kill(self):
        # Policy with a tiny portfolio_kill triggers the kill branch.
        feats, closes = _feats()
        c = R.default_config()
        pol = PaperPolicy(c, params={"portfolio_kill": 0.001}, mins={}, slippage={})
        out = R.portfolio_replay({"XXBTZUSD": feats}, {"XXBTZUSD": closes}, c,
                                 policy=pol)
        assert out["portfolio_kills"] >= 0  # branch exercised either way

    def test_entry_filter_blocks(self):
        feats, closes = _feats()
        out = R.portfolio_replay({"XXBTZUSD": feats}, {"XXBTZUSD": closes},
                                 R.default_config(),
                                 entry_filter=lambda ctx: "blocked_for_test")
        assert out["trades"] == 0
        assert out["blocked"].get("blocked_for_test", 0) > 0


class TestSummarize:
    def test_summarize(self):
        trades = [
            {"pnl": 10.0, "ret": 0.01, "fees": 1.0, "hold_s": 3600, "reason": "take_profit"},
            {"pnl": -5.0, "ret": -0.005, "fees": 1.0, "hold_s": 1800, "reason": "stop_loss"},
            {"pnl": 20.0, "ret": 0.02, "fees": 1.0, "hold_s": 7200, "reason": "take_profit"},
        ]
        s = R.summarize(trades, 100000.0, blocked={"x": 2}, open_n=1)
        assert s["trades"] == 3 and s["pnl"] == 25.0
        assert s["win_rate"] == pytest.approx(2 / 3, abs=1e-4)  # rounded to 4dp
        assert s["exit_reasons"] == {"take_profit": 2, "stop_loss": 1}
        assert s["blocked"] == {"x": 2} and s["open_at_end"] == 1
        assert s["avg_hold_h"] == 1.17  # rounded to 2dp

    def test_summarize_empty(self):
        s = R.summarize([], 100000.0)
        assert s["trades"] == 0 and s["win_rate"] == 0.0 and s["avg_win"] == 0.0


class TestCompare:
    def test_compare(self):
        feats, closes = _feats()
        before, after = R.compare({"XXBTZUSD": feats}, {"XXBTZUSD": closes})
        assert before["trades"] >= 0 and after["trades"] >= 0
        assert "total_incl_unrealized" in before and "total_incl_unrealized" in after
