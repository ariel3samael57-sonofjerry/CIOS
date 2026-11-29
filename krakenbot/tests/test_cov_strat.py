"""Coverage tests for krakenbot.indicators / strategies and the evolve
strategy + backtest + skynet_bridge helpers. No network (skynet_bridge
subprocess is stubbed), no live trading.
"""

import math

import pytest

from krakenbot import indicators as IND
from krakenbot import strategies as ST
from krakenbot.evolve import backtest as BT
from krakenbot.evolve import skynet_bridge as SK
from krakenbot.evolve import strategy as GS
from krakenbot.evolve.backtest import Dataset, PairData
from krakenbot.evolve.genome import baseline_genome


def _rows(n=120, base=100.0, drift=0.001, t0=1_700_000_000, step=300):
    out = []
    for i in range(n):
        c = base * (1 + drift * i + 0.0005 * (i % 5))
        out.append([t0 + i * step, repr(c), repr(c), repr(c), repr(c), "0", "10", 1])
    return out


def _closes(n=120, base=100.0):
    return [base * (1 + 0.001 * i) for i in range(n)]


class TestIndicators:
    def test_ema(self):
        vals = [1.0, 2.0, 3.0, 4.0, 5.0]
        out = IND.ema(vals, 3)
        # SMA seed: [None, None, 2.0, 3.0, 4.0]
        assert out == [None, None, 2.0, 3.0, 4.0]
        assert IND.ema([], 3) == []
        assert IND.last_ema(vals, 3) == pytest.approx(4.0)

    def test_rsi(self):
        up = _closes(60)
        r = IND.rsi(up)
        assert r is not None and r > 70  # steady uptrend
        flat = [100.0] * 60
        assert IND.rsi(flat) is None or IND.rsi(flat) == 50.0
        assert IND.rsi([100.0] * 5) is None

    def test_macd(self):
        line, sig, hist = IND.macd(_closes(60))
        assert line is not None and sig is not None and hist is not None
        assert IND.macd([100.0] * 5) == (None, None, None)

    def test_ema_crossover(self):
        fast, slow, side = IND.ema_crossover(_closes(60))
        assert side == 1  # uptrend: fast above slow
        assert fast > slow

    def test_atr(self):
        rows = _rows(60)
        a = IND.atr(rows)
        assert a is not None and a > 0
        assert IND.atr([]) is None

    def test_bollinger_pct_b(self):
        b = IND.bollinger_pct_b(_closes(60))
        assert b is not None and 0.0 <= b <= 1.5

    def test_realized_vol(self):
        v = IND.realized_vol(_closes(60))
        assert v is not None and v >= 0

    def test_compute(self):
        snap = IND.compute(_rows(60))
        assert set(snap) >= {"price", "rsi", "macd", "macd_signal", "macd_hist",
                             "ema9", "ema21", "ema_cross", "atr", "atr_pct",
                             "percent_b", "rvol"}
        assert IND.compute([]) == {}

    def test_compute_series_and_flags(self):
        series = IND.compute_series(_rows(60))
        assert len(series) == 60
        assert series[-1]["price"] == pytest.approx(100.0 * (1 + 0.001 * 59 + 0.0005 * 4))
        assert IND.compute_series([]) == []
        fl = IND.flags(series[-1], 50)
        assert set(fl) >= {"rsi", "macd", "ema_cross", "atr", "bbands", "rvol", "fng"}
        assert fl["fng"] is False  # neutral fear/greed
        fl2 = IND.flags(series[-1], 5)  # extreme fear
        assert fl2["fng"] is True


class TestStrategies:
    def test_ensemble(self):
        a = {"mom": 0.01, "range": 0.02, "vr": 1.5, "ret": 0.005, "z": -1.5}
        b = {"mom": 0.01}
        score, why = ST.ensemble(a, b)
        assert score == pytest.approx(0.28 + 0.18 + 0.16 + 0.12 + 0.10 + 0.06)
        assert "multi_timeframe_trend" in why and "momentum" in why
        score0, why0 = ST.ensemble({"mom": 0.0, "range": 0.0, "vr": 1.0,
                                    "ret": 0.0, "z": 0.0}, {"mom": 0.0})
        assert score0 == 0.0 and why0 == []

    def test_shadow_terms(self):
        snap = IND.compute(_rows(60))
        score, why, fl = ST.shadow_terms(snap, 50)
        assert score == 0.0 and why == []  # no genome weights -> zero
        assert isinstance(fl, dict) and fl["ema_cross"] is True
        score2, _, _ = ST.shadow_terms(snap, 50, genome=baseline_genome({}))
        assert score2 == 0.0  # baseline TA weights are all 0

    def test_experimental_shadow(self):
        a = {"mom": 0.01, "range": 0.02, "vr": 1.5, "ret": 0.005, "z": -1.5}
        b = {"mom": 0.01}
        out = ST.experimental_shadow(a, b)
        assert out["status"] == "shadow_only"
        assert out["score"] == 0.0 and out["flags"]["fng"] is False


class TestEvolveStrategy:
    def test_min_rows(self):
        g = baseline_genome({})
        assert GS.min_rows(g) == max(30, 12, 20, 20)

    def test_features_and_score(self):
        g = baseline_genome({})
        rows = _rows(120)
        f = GS.features(rows, g)
        assert isinstance(f, dict)
        assert set(f) >= {"price", "ret", "mom", "z", "vr", "range"}
        assert GS.features(_rows(10), g) == {}  # below min_rows
        s, why = GS.score(f, f, g)
        assert isinstance(s, float) and 0.0 <= s <= 1.0
        assert isinstance(why, list)


class TestBacktest:
    def _ds(self):
        pairs = [PairData("XXBTZUSD", _rows(300, base=60000.0),
                          _rows(100, base=60000.0, step=900), 0.001),
                 PairData("XETHZUSD", _rows(300, base=2000.0),
                          _rows(100, base=2000.0, step=900), 0.001)]
        return Dataset(pairs)

    def test_dataset_segments(self):
        ds = self._ds()
        seg = ds.segments()
        assert set(seg) == {"train", "val", "test"}
        assert seg["train"][0] == 61
        assert seg["test"][1] == len(ds.grid)

    def test_simulate(self):
        ds = self._ds()
        g = baseline_genome({})
        hard = {"daily_loss": 0.03, "max_positions": 3, "max_pos": 0.20,
                "risk": 0.01, "taker_fee": 0.0026}
        seg = ds.segments()
        out = BT.simulate(ds, g, hard, *seg["train"])
        assert set(out) >= {"fitness", "net", "entries", "closed", "maxdd"}
        assert out["entries"] >= 0

    def test_walk_forward(self):
        ds = self._ds()
        g = baseline_genome({})
        hard = {"daily_loss": 0.03, "max_positions": 3, "max_pos": 0.20,
                "risk": 0.01, "taker_fee": 0.0026}
        seg = ds.segments()
        out = BT.walk_forward(ds, g, hard, *seg["train"])
        assert "wf_fitness" in out and "net" in out
        assert "fold_fitness" in out or "folds" in out

    def test_metrics_and_fitness(self):
        equity = [1.0 + 0.0001 * i for i in range(11)]  # ends +0.1%
        m = BT.metrics(equity, 10, 8, 5, 100.0, 40.0, 5.0,
                       {"stop_loss": 3}, 0)
        assert m["entries"] == 10 and m["net"] == pytest.approx(0.001)
        assert m["win_rate"] == pytest.approx(5 / 8)
        assert m["profit_factor"] == pytest.approx(2.5)
        assert isinstance(BT.fitness(m), float)
        assert BT.fitness({"entries": 0, "net": 0.0, "sharpe": 0.0,
                           "sortino": 0.0, "maxdd": 0.0}) == -3.0
        assert BT.metrics([1.0], 0, 0, 0, 0.0, 0.0, 0.0, {}, 0)["fitness"] == -3.0


class TestSkynetBridge:
    def test_lit_and_map(self):
        assert SK._lit(True) == "true"
        assert SK._lit(False) == "false"
        assert SK._lit(3) == "3"
        assert SK._lit(1.5) == "1.5"
        assert SK._lit(2.0) == "2.0"
        assert SK._lit("a\"b") == '"a\\"b"'
        with pytest.raises(ValueError):
            SK._lit(float("inf"))
        with pytest.raises(TypeError):
            SK._lit([1])
        assert SK._map({"w_trend": 0.28, "mom_lb": 12}) == '{"w_trend": 0.28, "mom_lb": 12}'

    def test_decode(self):
        g = SK.decode("w_trend=0.28;mom_lb=12;")
        assert g == {"w_trend": 0.28, "mom_lb": 12}

    def test_run_ops_unknown_op(self):
        with pytest.raises(ValueError, match="unknown op"):
            SK.run_ops([("bogus", {}, 1, 0.5)])

    def test_run_ops_stubbed(self, monkeypatch):
        monkeypatch.setattr(SK, "_run",
                            lambda body, timeout=120: ["G|w_trend=0.3;mom_lb=12;",
                                                      "V|ok"])
        g = baseline_genome({})
        out = SK.run_ops([("mutate", g, 1, 0.5), ("validate", g, 0.0026)])
        assert out[0] == {"w_trend": 0.3, "mom_lb": 12}
        assert out[1] == (True, "ok")

    def test_run_ops_line_mismatch(self, monkeypatch):
        monkeypatch.setattr(SK, "_run", lambda body, timeout=120: ["G|w_trend=0.3;"])
        with pytest.raises(SK.SkynetUnavailable, match="lines for"):
            SK.run_ops([("mutate", baseline_genome({}), 1, 0.5),
                        ("mutate", baseline_genome({}), 2, 0.5)])

    def test_run_requires_effect(self, monkeypatch):
        # _run requires the subprocess.skynet effect and a launcher.
        with pytest.raises(Exception):
            SK._run("print(1);")
