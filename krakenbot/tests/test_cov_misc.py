"""Coverage tests for the smaller krakenbot modules: api, market,
execution, netfetch, paper_policy, signal_filter, paperbook, risk,
journal, scanner, genome, seal, strategy, backtest, decision_feedback,
research_bus, bus, tickfeed, skynet_bridge, indicators, strategies,
webintel, paper, effects. No network, no keys, no live trading.
"""

import json
import math
import os
import time
from pathlib import Path

import pytest

from krakenbot import api as API
from krakenbot import market as MK
from krakenbot import netfetch as NF
from krakenbot import paper_policy as PP
from krakenbot import risk as RK
from krakenbot import scanner as SC
from krakenbot import webintel as WI
from krakenbot.config import Config
from krakenbot.evolve import effects as E
from krakenbot.evolve import genome as G
from krakenbot.evolve import seal as SE
from krakenbot.execution import Execution
from krakenbot.journal import Journal
from krakenbot.paperbook import PaperBook, paper_fee, qualify_maker_fill
from krakenbot.signal_filter import SignalFilter, from_env


def _cfg(**kw):
    base = dict(key="k", secret="c2VjcmV0", base_url="https://api.kraken.com",
                nonce_path="data/kraken_nonce", poll=30, min_conf=0.62,
                max_pos=0.20, risk=0.01, daily_loss=0.03, max_positions=3,
                sl=0.012, tp=0.024, trail=0.010, max_spread=0.003,
                live=False, execute_orders=False, taker_fee=0.0026, cooldown=300)
    base.update(kw)
    return Config(**base)


def _rows(n=60, base=100.0, step=300, t0=1_700_000_000):
    return [[t0 + i * step, repr(base * (1 + 0.001 * i)), repr(base), repr(base),
             repr(base * (1 + 0.001 * i)), "0", "10", 1] for i in range(n)]


class FakeApi:
    def __init__(self):
        self.calls = []

    def private(self, m, d=None):
        self.calls.append((m, d))
        if m == "AddOrder":
            return {"txid": ["OID-9"]}
        return {"ZUSD": "100000"}

    def public(self, m, d=None):
        self.calls.append((m, d))
        if m == "AssetPairs":
            return {"XXBTZUSD": {"ordermin": "0.0001", "costmin": "0.5",
                                 "lot_decimals": 8},
                    "BAD": "not-a-dict"}
        if m == "Ticker":
            return {"XXBTZUSD": {"a": ["60010", "1", "1.0"], "b": ["59990", "1", "1.0"]},
                    "XETHZUSD": {"a": ["2001", "1", "1.0"], "b": ["1999", "1", "1.0"]}}
        if m == "OHLC":
            rows = [[1_700_000_000 + i * 300, "100", "101", "99", "100.5",
                     "100.2", "10", 5] for i in range(5)]
            return {"XXBTZUSD": rows, "last": 1_700_001_500}
        return {}


# ---------------------------------------------------------------- api
class TestApi:
    def test_is_rate_limited(self):
        assert API._is_rate_limited(429) is True
        assert API._is_rate_limited(529) is True
        assert API._is_rate_limited(200, "EAPI:Rate limit exceeded") is True
        assert API._is_rate_limited(200, "throttled") is True
        assert API._is_rate_limited(200, "ok") is False
        assert API._is_rate_limited(None, None) is False

    def test_public_success_and_retry(self, monkeypatch):
        c = _cfg()
        k = API.Kraken(c)
        k.min_interval = 0
        calls = {"n": 0}

        class Resp:
            def __init__(self, status, payload):
                self.status_code = status
                self._p = payload
                self.text = json.dumps(payload)

            def json(self):
                return self._p

            def raise_for_status(self):
                raise RuntimeError("http %s" % self.status_code)

        def fake_get(url, params=None, timeout=20):
            calls["n"] += 1
            if calls["n"] == 1:
                return Resp(429, {"error": ["EAPI:Rate limit exceeded"], "result": {}})
            return Resp(200, {"error": [], "result": {"XXBTZUSD": [[1, "2"]]}})

        monkeypatch.setattr(k.s, "get", fake_get)
        monkeypatch.setattr(time, "sleep", lambda s: None)
        assert k.public("OHLC") == {"XXBTZUSD": [[1, "2"]]}
        assert calls["n"] == 2

    def test_public_error_raises(self, monkeypatch):
        c = _cfg()
        k = API.Kraken(c)
        k.min_interval = 0

        class Resp:
            status_code = 200
            text = "{}"

            def json(self):
                return {"error": ["EGeneral:Invalid arguments"], "result": {}}

        monkeypatch.setattr(k.s, "get", lambda *a, **k: Resp())
        monkeypatch.setattr(time, "sleep", lambda s: None)
        with pytest.raises(API.KrakenError, match="EGeneral"):
            k.public("OHLC")

    def test_private_signs(self, tmp_path, monkeypatch):
        c = _cfg(nonce_path=str(tmp_path / "nonce"))
        k = API.Kraken(c)
        seen = {}

        class Resp:
            def json(self):
                return {"error": [], "result": {"ZUSD": "5"}}

        def fake_post(url, data=None, headers=None, timeout=25):
            seen["url"] = url
            seen["headers"] = headers
            seen["data"] = data
            return Resp()

        monkeypatch.setattr(k.s, "post", fake_post)
        assert k.private("Balance") == {"ZUSD": "5"}
        assert "API-Key" in seen["headers"] and "API-Sign" in seen["headers"]
        assert seen["data"]["nonce"]


# ---------------------------------------------------------------- market
class TestMarket:
    def test_ohlc(self):
        api = FakeApi()
        rows = MK.ohlc(api, "XXBTZUSD", 5)
        assert len(rows) == 5 and rows[0][4] == "100.5"
        assert api.calls[-1] == ("OHLC", {"pair": "XXBTZUSD", "interval": 5})

    def test_feat(self):
        rows = _rows(60)
        f = MK.feat(rows)
        assert f["price"] == pytest.approx(100.0 * 1.059)
        assert f["mom"] > 0 and f["range"] >= 0
        assert MK.feat(_rows(10)) == {}

    def test_spread_frac(self):
        assert MK.spread_frac({"a": ["102", "1"], "b": ["100", "1"]}) == pytest.approx(2 / 101)
        assert MK.spread_frac({}) is None
        assert MK.spread_frac({"a": ["100"], "b": ["102"]}) is None  # crossed
        assert MK.spread_frac({"a": ["0"], "b": ["0"]}) is None
        assert MK.spread_frac(None) is None

    def test_ticker_spreads(self):
        api = FakeApi()
        out = MK.ticker_spreads(api, ["XXBTZUSD", "XETHZUSD", "MISSING"])
        assert out["XXBTZUSD"] == pytest.approx(20 / 60000)
        assert out["MISSING"] is None
        assert MK.ticker_spreads(api, []) == {}


# ---------------------------------------------------------------- execution
class TestExecution:
    def test_paper_buy_and_idempotent(self, tmp_path):
        j = Journal(tmp_path / "j.jsonl")
        ex = Execution(FakeApi(), _cfg(), j, execute_orders=False)
        r1 = ex.buy("XXBTZUSD", 0.01)
        assert r1["state"] == "PAPER_FILLED"
        r2 = ex.buy("XXBTZUSD", 0.01, cl_ord_id=r1["cl_ord_id"])
        assert r2 == r1  # idempotent skip
        assert "ORDER_IDEMPOTENT_SKIP" in (tmp_path / "j.jsonl").read_text()

    def test_live_buy(self, tmp_path):
        j = Journal(tmp_path / "j.jsonl")
        ex = Execution(FakeApi(), _cfg(live=True, execute_orders=True), j,
                       execute_orders=True)
        r = ex.buy("XXBTZUSD", 0.01, cl_ord_id="KAI-test1")
        assert r["state"] == "SUBMITTED" and r["txid"] == ["OID-9"]


# ---------------------------------------------------------------- netfetch
class TestNetfetch:
    def test_clean_text(self):
        assert NF.clean_text("  hello   world  ") == "hello world"
        assert NF.clean_text("<b>bold</b> &amp; free") == "bold & free"
        assert NF.clean_text("x" * 500, limit=10) == "x" * 10

    def test_parse_feed(self):
        body = b"""<rss><channel>
        <item><title>BTC rallies</title><link>https://x/1</link>
        <pubDate>Mon, 24 Nov 2026 10:00:00 GMT</pubDate></item>
        <item><title>ETH steady</title><link>https://x/2</link></item>
        </channel></rss>"""
        items = NF.parse_feed(body)
        assert len(items) == 2
        assert items[0]["title"] == "BTC rallies"
        assert items[0]["published"] == "Mon, 24 Nov 2026 10:00:00 GMT"
        assert NF.parse_feed(b"not xml") == []
        assert NF.parse_feed(None) == []

    def test_fetcher_allowed_and_get(self, tmp_path, monkeypatch):
        monkeypatch.setattr(NF, "cache_dir", lambda: tmp_path)

        def opener(url, headers, max_bytes=NF.MAX_BYTES):
            if url.endswith("/robots.txt"):
                return 200, b"User-agent: *\nDisallow: /robots.txt\n"
            return 200, b"hello"

        f = NF.Fetcher(opener=opener, now=lambda: 1000.0, sleep=lambda s: None)
        assert f.allowed("https://example.com/a") is True
        assert f.allowed("https://example.com/robots.txt") is False
        assert f.allowed("http://example.com/a") is False  # not https
        assert f.get("https://example.com/x") == b"hello"
        assert f.get("https://example.com/x") == b"hello"  # from disk cache

    def test_fetcher_json(self, tmp_path, monkeypatch):
        monkeypatch.setattr(NF, "cache_dir", lambda: tmp_path)

        def opener(url, headers, max_bytes=NF.MAX_BYTES):
            if url.endswith("/robots.txt"):
                return 200, b"User-agent: *\n"
            return 200, b'{"a": 1}'

        f = NF.Fetcher(opener=opener, now=lambda: 1000.0, sleep=lambda s: None)
        assert f.json("https://example.com/j") == {"a": 1}


# ---------------------------------------------------------------- paper_policy
class TestPaperPolicy:
    def test_net_return(self):
        assert PP.net_return(100.0, 100.0, 0.0026, 0.0005) < 0  # fees eat flat
        assert PP.net_return(100.0, 110.0, 0.0026, 0.0005) > 0.09
        assert PP.net_return(0.0, 100.0, 0.0026, 0.0005) == 0.0

    def test_snapshot_and_effective(self):
        snap = PP.snapshot_policy({"trail": 0.01})
        assert snap["trail"] == 0.01 and snap["catastrophic_stop"] == 0.10
        cur = {"catastrophic_stop": 0.05, "trail": 0.002, "min_net_profit": 0.005,
               "arm_buffer": 0.001}
        out, legacy = PP.effective_params(cur, pos={"policy": snap})
        assert out["catastrophic_stop"] == 0.10  # snapshot wider wins
        assert out["min_net_profit"] == 0.002    # looser threshold wins
        out2, legacy2 = PP.effective_params(cur)
        assert legacy2 is True

    def test_open_drawdown_blocked(self):
        pos = {"XXBTZUSD": {"entry": 100.0, "mark": 96.0, "entry_fee_rate": 0.0026}}
        assert PP.open_drawdown_blocked(pos, None) is True
        pos2 = {"XXBTZUSD": {"entry": 100.0, "mark": 99.5, "entry_fee_rate": 0.0026}}
        assert PP.open_drawdown_blocked(pos2, None) is False
        assert PP.open_drawdown_blocked({}, None) is False

    def test_exit_reason(self):
        c = _cfg()
        pol = PP.PaperPolicy(c, mins={}, slippage={})
        snap = PP.snapshot_policy({})
        # Flat / small gain: no exit (must clear min_net after fees).
        assert pol.exit_reason("XXBTZUSD", 100.0, 100.5, 100.5, 60) is None
        # Catastrophic stop at -10% net.
        assert pol.exit_reason("XXBTZUSD", 100.0, 89.0, 100.0, 60) == "catastrophic_stop"
        # Max hold.
        assert pol.exit_reason("XXBTZUSD", 100.0, 100.5, 100.5, 96 * 3600 + 1) == "time_stop"
        # Unarmed stop: -4% net within 24h (needs a snapshot: legacy positions skip it).
        assert pol.exit_reason("XXBTZUSD", 100.0, 95.5, 100.0, 3600,
                               pos={"policy": snap}) == "unarmed_stop"
        # Unarmed time stop: held past 24h without arming.
        assert pol.exit_reason("XXBTZUSD", 100.0, 100.5, 100.5, 24 * 3600 + 1,
                               pos={"policy": snap}) == "unarmed_time_stop"
        # Armed trail: peaked +5%, now back below the trail.
        assert pol.exit_reason("XXBTZUSD", 100.0, 104.0, 105.0, 3600) == "trail_profit"
        # Profit lock: armed, fell back to a small positive net (0 < net <= min_net).
        assert pol.exit_reason("XXBTZUSD", 100.0, 100.7, 103.0, 3600) == "profit_lock"

    def test_record_exit_and_multiplier(self):
        c = _cfg()
        pol = PP.PaperPolicy(c, mins={}, slippage={})
        for r in (0.01, 0.02, -0.01):
            pol.record_exit("XXBTZUSD", r)
        assert pol.pair_multiplier("XXBTZUSD") > 0.5
        assert pol.pair_multiplier("UNKNOWN") == 1.0

    def test_size(self):
        c = _cfg()
        pol = PP.PaperPolicy(c, mins={"XXBTZUSD": {"ordermin": 0.0001,
                                                   "costmin": 0.5,
                                                   "lot_decimals": 8}},
                             slippage={"XXBTZUSD": 0.001})
        qty, why = pol.size("XXBTZUSD", 60000.0, 100000.0, 100000.0, score=0.9)
        assert qty > 0 and why == "ok"
        qty2, why2 = pol.size("XXBTZUSD", 60000.0, 1.0, 1.0, score=0.9)
        assert qty2 == 0 and why2 == "below_min_order"
        qty3, why3 = pol.size("XXBTZUSD", 0.0, 100000.0, 100000.0)
        assert (qty3, why3) == (0.0, "no_cash_or_price")

    def test_slip_roundtrip_takeprofit(self):
        c = _cfg()
        pol = PP.PaperPolicy(c, mins={}, slippage={"XXBTZUSD": 0.001})
        assert pol.slip("XXBTZUSD") == 0.001
        assert pol.round_trip_cost("XXBTZUSD") == pytest.approx(2 * 0.0026 + 2 * 0.001)
        # take_profit_level is a gross-gain fraction, never below fees+min_net.
        assert pol.take_profit_level("XXBTZUSD") == pytest.approx(0.024)

    def test_load_mins_slippage_params(self, tmp_path, monkeypatch):
        mins = tmp_path / "mins.json"
        mins.write_text(json.dumps({"XXBTZUSD": {"ordermin": 0.001}}))
        assert PP.load_mins(mins)["XXBTZUSD"]["ordermin"] == 0.001
        assert PP.load_mins(tmp_path / "no.json") == {}
        meta = tmp_path / "meta.json"
        meta.write_text(json.dumps({"slippage": {"XXBTZUSD": 0.002}}))
        assert PP.load_slippage(meta) == {"XXBTZUSD": 0.002}
        assert PP.load_slippage(tmp_path / "no.json") == {}
        pid, fp, pp, mt = PP.load_params(tmp_path / "no.json")
        assert (pid, fp, pp, mt) == ("default", {}, {}, None)
        p = tmp_path / "params.json"
        p.write_text(json.dumps({"id": "c-1", "signal_filter": {"atr_min": 0.004},
                                 "policy": {"trail": 0.01}}))
        pid, fp, pp, mt = PP.load_params(p)
        assert pid == "c-1" and fp["atr_min"] == 0.004 and mt is not None

    def test_refresh_mins(self, tmp_path):
        out = PP.refresh_mins(FakeApi(), path=tmp_path / "mins.json")
        assert out["XXBTZUSD"]["ordermin"] == 0.0001
        assert "BAD" not in out
        assert (tmp_path / "mins.json").exists()

    def test_policy_from_env(self, tmp_path, monkeypatch):
        c = _cfg()
        monkeypatch.setenv("KRAKENBOT_PAPER_POLICY", "off")
        assert PP.policy_from_env(c, tmp_path) is None
        monkeypatch.setenv("KRAKENBOT_PAPER_POLICY", "on")
        pol = PP.policy_from_env(c, tmp_path)
        assert isinstance(pol, PP.PaperPolicy)


# ---------------------------------------------------------------- signal_filter
class TestSignalFilter:
    def _ctx(self, now=1_700_040_000):
        # 04:20 ET (outside the 16-20 block window).
        return {"pair": "XXBTZUSD",
                "a": {"range": 0.02},
                "b": {"mom": 0.02},
                "snap": {"atr_pct": 0.005, "rsi": 50.0, "percent_b": 0.5},
                "now": now}

    def test_passes(self):
        sf = SignalFilter()
        ctx = self._ctx()
        assert sf.check(ctx["pair"], ctx["a"], ctx["b"], ctx["snap"], now=ctx["now"]) is None

    def test_gates(self):
        sf = SignalFilter()
        ctx = self._ctx()
        assert sf.check("X", {"range": 0.02}, {"mom": 0.02}, {"atr_pct": 0.001},
                        now=ctx["now"]) == "min_edge_atr"
        assert sf.check("X", {"range": 0.001}, {"mom": 0.02}, {"atr_pct": 0.005},
                        now=ctx["now"]) == "min_edge_range"
        assert sf.check("X", {"range": 0.02}, {"mom": 0.001}, {"atr_pct": 0.005},
                        now=ctx["now"]) == "weak_trend15"
        # 17:00 ET is in the block window.
        import datetime
        from zoneinfo import ZoneInfo
        dt = datetime.datetime(2026, 11, 24, 17, 0, tzinfo=ZoneInfo("America/New_York"))
        assert sf.check("X", ctx["a"], ctx["b"], ctx["snap"],
                        now=dt.timestamp()) == "hour_et_16_20"
        # Overbought RSI.
        assert sf.check("X", ctx["a"], ctx["b"], {"atr_pct": 0.005, "rsi": 80.0},
                        now=ctx["now"], reasons=["momentum"]) == "rsi_overbought"
        assert sf.check("X", ctx["a"], ctx["b"], {"atr_pct": 0.005, "percent_b": 1.2},
                        now=ctx["now"], reasons=["momentum"]) == "bb_overbought"
        # Extreme fear + weak score.
        assert sf.check("X", ctx["a"], ctx["b"], ctx["snap"], now=ctx["now"],
                        score=0.62, fng={"value": 10}) == "extreme_fear_weak"
        # Same fear but strong score passes.
        assert sf.check("X", ctx["a"], ctx["b"], ctx["snap"], now=ctx["now"],
                        score=0.9, fng={"value": 10}) is None

    def test_disabled(self):
        sf = SignalFilter(enabled=False)
        assert sf.check("X", {}, {}, {}, now=1) is None

    def test_record_exit_cooldowns(self):
        sf = SignalFilter()
        now = 1_700_040_000  # 04:20 ET, outside the 16-20 block window
        sf.record_exit("XXBTZUSD", -10.0, now=now)
        assert sf.streak == 1
        ctx = self._ctx(now=now + 100)
        assert sf.check("XXBTZUSD", ctx["a"], ctx["b"], ctx["snap"],
                        now=now + 100) == "loss_cooldown"
        sf.record_exit("XXBTZUSD", 5.0, now=now + 200)
        assert sf.streak == 0
        # Three straight losses -> pair cold + streak pause.
        sf2 = SignalFilter()
        for i in range(3):
            sf2.record_exit("XXBTZUSD", -1.0, now=now + i * 10)
        assert sf2.check("XXBTZUSD", ctx["a"], ctx["b"], ctx["snap"],
                         now=now + 100) in ("streak_pause", "pair_cold", "loss_cooldown")

    def test_save_load_roundtrip(self, tmp_path):
        p = tmp_path / "sf.json"
        sf = SignalFilter(state_path=p)
        sf.record_exit("XXBTZUSD", -1.0, now=1_700_040_000)
        sf2 = SignalFilter(state_path=p)
        assert sf2.streak == 1 and sf2.last_loss_ts["XXBTZUSD"] == 1_700_040_000
        bad = tmp_path / "bad.json"
        bad.write_text("nope")
        SignalFilter(state_path=bad)  # corrupt state is ignored, no raise

    def test_from_env(self, tmp_path, monkeypatch):
        monkeypatch.setenv("KRAKENBOT_SIGNAL_FILTER", "off")
        sf = from_env(tmp_path / "sf.json")
        assert sf.enabled is False
        monkeypatch.setenv("KRAKENBOT_SIGNAL_FILTER", "on")
        assert from_env(tmp_path / "sf.json").enabled is True


# ---------------------------------------------------------------- paperbook
class TestPaperbook:
    def test_fee_and_maker(self):
        assert paper_fee("maker") == 0.0016
        assert paper_fee("taker") == 0.0026
        assert paper_fee("other") == 0.0026
        assert qualify_maker_fill("buy", 100.0, 100.0) == (True, 100.0, "maker")
        assert qualify_maker_fill("buy", 101.0, 100.0) == (False, None, "taker")
        assert qualify_maker_fill("sell", 100.0, 100.0) == (True, 100.0, "maker")
        assert qualify_maker_fill("sell", 99.0, 100.0) == (False, None, "taker")
        assert qualify_maker_fill("buy", "bad", 100.0) == (False, None, "taker")
        assert qualify_maker_fill("buy", 100.0, 100.0, spread=0.002) == (True, 100.0, "maker")

    def test_book_flow(self, tmp_path):
        b = PaperBook(tmp_path / "state.json", start_cash=1000.0)
        assert b.buy("XXBTZUSD", 0.01, 60000.0, 0.0026) is True
        assert b.cash < 1000.0
        assert b.buy("XXBTZUSD", 0.01, 60000.0, 0.0026) is False  # already open
        assert b.buy("XETHZUSD", 100.0, 60000.0, 0.0026) is False  # unaffordable
        b.mark("XXBTZUSD", 61000.0)
        assert b.equity() > 1000.0
        r = b.sell("XXBTZUSD", 61000.0, 0.0026)
        assert r["pnl"] > 0 and b.trades == 1 and b.wins == 1
        assert b.sell("XXBTZUSD", 61000.0, 0.0026) is None
        # Persistence round trip.
        b2 = PaperBook(tmp_path / "state.json")
        assert b2.restored is True and b2.trades == 1

    def test_corrupt_file(self, tmp_path):
        p = tmp_path / "state.json"
        p.write_text("{broken")
        b = PaperBook(p)
        assert b.restored is False and b.cash == 1000.0
        assert list(tmp_path.glob("state.corrupt-*"))


# ---------------------------------------------------------------- risk
class TestRisk:
    def test_entry_gates(self):
        c = _cfg()
        assert RK.entry(0, 100.0, 0.9, c).reason == "no_cash_or_price"
        assert RK.entry(1000.0, 100.0, 0.5, c).reason == "confidence"
        assert RK.entry(1000.0, 100.0, 0.9, c, open_positions=3).reason == "max_positions"
        assert RK.entry(1000.0, 100.0, 0.9, c, daily_pnl=-0.03).reason == "daily_loss_kill_switch"
        assert RK.entry(1000.0, 100.0, 0.9, c, spread=None).reason == "spread_unknown"
        assert RK.entry(1000.0, 100.0, 0.9, c, spread=0.01).reason == "spread"
        g = RK.entry(100000.0, 60000.0, 0.9, c, spread=0.001)
        assert g.ok and g.qty > 0
        assert RK.entry(100000.0, 60000.0, 0.9, _cfg(taker_fee=1.5)).reason == "invalid_fee"

    def test_exit_levels_and_should_exit(self):
        c = _cfg()
        sl, tp, tr = RK.exit_levels(100.0, c)
        assert (sl, tp) == (98.8, 102.4)
        assert RK.should_exit(100.0, 98.0, 100.0, c) == "stop_loss"
        assert RK.should_exit(100.0, 103.0, 103.0, c) == "take_profit"
        # take_profit is checked first: a price above take is never trailing.
        assert RK.should_exit(100.0, 103.5, 105.0, c) == "take_profit"
        # Below take but below peak*(1-trail): trailing stop fires.
        assert RK.should_exit(100.0, 102.0, 105.0, c) == "trailing_stop"
        assert RK.should_exit(100.0, 101.0, 101.0, c) is None


# ---------------------------------------------------------------- journal
class TestJournal:
    def test_event_and_tail(self, tmp_path):
        j = Journal(tmp_path / "j.jsonl")
        j.event("A", x=1)
        j.event("B", y=2)
        txt = j.tail_text()
        assert "A" in txt and "B" in txt
        assert Journal(tmp_path / "no.jsonl").tail_text() == "No journal yet."

    def test_rotate(self, tmp_path, monkeypatch):
        import krakenbot.journal as JM
        monkeypatch.setattr(JM, "ROTATE_BYTES", 10)
        j = Journal(tmp_path / "j.jsonl")
        j.event("A", x="x" * 50)
        j.event("B", y=1)  # triggers rotate of the oversized file
        assert list(tmp_path.glob("journal-*.jsonl"))


# ---------------------------------------------------------------- scanner
class TestScanner:
    def _ticker(self):
        return {
            "XXBTZUSD": {"a": ["60010"], "b": ["59990"], "v": ["100", "2000"],
                         "c": ["60000"]},
            "XETHZUSD": {"a": ["2001"], "b": ["1999"], "v": ["50", "500"],
                         "c": ["2000"]},
            "XXBTZEUR": {"a": ["55000"], "b": ["54900"], "v": ["10", "100"],
                         "c": ["55000"]},
            "BADPAIR": {"a": ["1"], "b": ["1"], "v": ["1", "1"], "c": ["1"]},
        }

    def _asset_pairs(self):
        return {"XXBTZUSD": {"altname": "XBTUSD", "wsname": "XBT/USD",
                             "status": "online", "quote": "ZUSD", "base": "XXBT"},
                "XETHZUSD": {"altname": "ETHUSD", "wsname": "ETH/USD",
                             "status": "online", "quote": "ZUSD", "base": "XETH"},
                "XXBTZEUR": {"altname": "XBTEUR", "wsname": "XBT/EUR",
                             "status": "online", "quote": "ZEUR", "base": "XXBT"},
                "XBTUSD.d": {"altname": "XBTUSD.d", "status": "online",
                             "quote": "ZUSD", "base": "XXBT"}}

    def test_candidates_and_rank(self):
        cands = SC._candidates(self._asset_pairs())
        names = [n for n, _ in cands]
        assert "XXBTZUSD" in names and "XETHZUSD" in names
        assert "XXBTZEUR" not in names  # not USD quote
        assert "XBTUSD.d" not in names  # dark pool
        names, vols = SC.rank_liquid_usd(self._asset_pairs(), self._ticker())
        assert names[0] == "XXBTZUSD"  # highest USD volume
        assert "XETHZUSD" in names and vols["XXBTZUSD"] > vols["XETHZUSD"]

    def test_usd_volume(self):
        assert SC._usd_volume({"v": ["1", "2000"], "c": ["100"]}) == 200000.0
        assert SC._usd_volume({}) == 0.0
        # No close price ("c") -> no volume, even with a "p" field present.
        assert SC._usd_volume({"v": ["1", "2000"], "p": ["90"]}) == 0.0
        assert SC._usd_volume({"v": ["1", "2000"]}) == 0.0

    def test_cache_roundtrip(self, tmp_path):
        p = tmp_path / "cache.json"
        SC._save_cache(p, ["A", "B"], {"A": 1.0, "B": 2.0}, "ticker")
        data = SC._load_cache(p, ttl=3600, now=time.time())
        assert data["pairs"] == ["A", "B"] and data["volumes"] == {"A": 1.0, "B": 2.0}
        assert data["source"] == "ticker"
        assert SC._load_cache(p, ttl=1, now=time.time() + 100) is None
        assert SC._load_cache(tmp_path / "no.json") is None

    def test_liquid_pairs_uses_cache(self, tmp_path):
        SC.clear_cache()
        p = tmp_path / "cache.json"
        SC._save_cache(p, ["XXBTZUSD"], {"XXBTZUSD": 1e9}, "ticker")
        api = FakeApi()
        out = SC.liquid_usd_pairs(api, limit=1, cache_path=p, now=time.time())
        assert out == ["XXBTZUSD"]
        assert not any(m == "Ticker" for m, _ in api.calls)
        SC.clear_cache()

    def test_liquid_pairs_fetches(self, tmp_path, monkeypatch):
        SC.clear_cache()

        class TickerApi(FakeApi):
            def public(self, m, d=None):
                if m == "AssetPairs":
                    return {"XXBTZUSD": {"altname": "XBTUSD", "wsname": "XBT/USD",
                                         "status": "online", "quote": "ZUSD",
                                         "base": "XXBT"},
                            "XETHZUSD": {"altname": "ETHUSD", "wsname": "ETH/USD",
                                         "status": "online", "quote": "ZUSD",
                                         "base": "XETH"}}
                return {}

        monkeypatch.setattr(SC, "_fetch_ticker",
                            lambda api, names, batch=80: self._ticker())
        out = SC.liquid_usd_pairs(TickerApi(), limit=2,
                                  cache_path=tmp_path / "c.json",
                                  now=time.time())
        assert out == ["XXBTZUSD", "XETHZUSD"]
        SC.clear_cache()

    def test_pairs_and_clear_cache(self, tmp_path, monkeypatch):
        monkeypatch.setattr(SC, "liquid_usd_pairs", lambda api, limit=None, **k: ["A"])
        assert SC.pairs(FakeApi()) == ["A"]
        SC.clear_cache()  # no cache file -> no raise


# ---------------------------------------------------------------- genome/seal/strategy/backtest/effects
class TestGenome:
    def test_baseline_and_validate(self):
        g = G.baseline_genome({})
        ok, why = G.validate_py(g, 0.0026)
        assert ok is True
        ok2, why2 = G.validate_py({"w_trend": 99.0}, 0.0026)
        assert ok2 is False and "out of bounds" in why2
        ok3, why3 = G.validate_py({"bogus_gene": 1.0}, 0.0026)
        assert ok3 is False and "unknown gene" in why3
        assert G.hard_limits_of(_cfg())["taker_fee"] == 0.0026

    def test_apply_and_suggestions(self):
        g = G.baseline_genome({})
        # w_trend 0.9 is above its 0.50 cap -> clipped to 0.50.
        g2 = G.apply_suggestions(g, {"genes": {"w_trend": 0.9}}, 0.0026)
        assert g2 is not None and g2["w_trend"] == 0.5
        assert G.apply_suggestions(g, None) is None
        g3 = G.apply_genome(_cfg(), g)
        assert g3 is not None and g3.min_conf == 0.62


class TestSeal:
    def test_store_roundtrip(self, tmp_path, monkeypatch):
        monkeypatch.setattr(SE, "CIOS_LOG", tmp_path / "evolve_cios.log")
        store = SE.SealStore(tmp_path)
        g = G.baseline_genome({})
        guard = {k: True for k in ("python_validate", "skynet_validate", "oos_margin",
                                   "oos_positive", "oos_trades", "oos_drawdown",
                                   "val_positive")}
        rec = store.promote(g, {"net": 0.01}, guard, parent=None, fee=0.0026)
        assert rec["id"] and rec["seal"]
        ok, why = store.verify_chain()
        assert ok is True
        rec2, why2 = store.load_verified(0.0026)
        assert rec2 is not None and rec2["id"] == rec["id"] and why2 == "ok"
        lineage = store.lineage()
        assert lineage[0]["id"] == rec["id"]
        assert store.get(rec["id"])["id"] == rec["id"]
        assert store.get("no-such-id") is None
        rb = store.rollback("baseline", 0.0026, G.baseline_genome({}))
        assert rb["kind"] == "baseline"
        # A promotion with a failed guard is refused.
        bad_guard = dict(guard, oos_margin=False)
        with pytest.raises(RuntimeError, match="promotion refused"):
            store.promote(g, {}, bad_guard, parent=None, fee=0.0026)
        with pytest.raises(KeyError):
            store.rollback("no-such-id", 0.0026)


class TestEffects:
    def test_declare_and_require(self):
        assert E.declared() == []
        with pytest.raises(Exception):
            E.require("fs.data")
        with E.declare("fs.data"):
            E.require("fs.data")
            assert E.declared() == ["fs.data"]
        assert E.declared() == []
        with pytest.raises(Exception):
            E.require("exchange.private")
        with pytest.raises(Exception):
            with E.declare("exchange.private"):
                pass
        with pytest.raises(Exception):
            with E.declare("bogus.effect"):
                pass


# ---------------------------------------------------------------- webintel
class TestWebintel:
    def test_score_text(self):
        out = WI.score_text("Bitcoin ETF inflows hit record")
        assert out["XXBTZUSD"][0] > 0  # bullish event
        assert "bullish" in out["XXBTZUSD"][1]
        assert WI.score_text("Stocks plunge on recession fears") == {}
        assert WI.score_text("Gold steady") == {}

    def test_item_id(self):
        assert WI.item_id("rss", "Hello World") == WI.item_id("rss", "Hello World")
        assert WI.item_id("rss", "Hello") != WI.item_id("rss", "World")

    def test_collect_and_aggregate(self, tmp_path, monkeypatch):
        import sys
        import types
        # collect() tries the botlib NewsAPI fetcher; stub it out so no
        # network or key file is involved. Patch the REAL module's function,
        # not just sys.modules: collect() does `from botlib import
        # keyed_datasources`, and once the real module has been imported by
        # an earlier test in the same process, that from-import resolves via
        # the botlib package attribute and bypasses a sys.modules stub.
        import botlib.keyed_datasources as _real_kd
        monkeypatch.setattr(_real_kd, "fetch_newsapi_everything",
                            lambda *a, **k: {"ok": False})
        stub = types.ModuleType("botlib.keyed_datasources")
        stub.fetch_newsapi_everything = lambda *a, **k: {"ok": False}
        monkeypatch.setitem(sys.modules, "botlib.keyed_datasources", stub)
        # Point the Fetcher's disk cache at tmp: the worker's real cache is
        # warm with live RSS data, and a fake now=1000 makes it look fresh.
        monkeypatch.setenv("KRAKEN_INTEL_DIR", str(tmp_path / "intel"))
        f = NF.Fetcher(opener=lambda *a, **k: (_ for _ in ()).throw(
            RuntimeError("no net")), now=lambda: 1000.0, sleep=lambda s: None)
        items, sources, market = WI.collect(f)
        assert items == [] and market["fear_greed"] is None
        assert sources["coindesk"]["ok"] is False
        items = [{"source": "rss", "text": "Bitcoin ETF inflows hit record"},
                 {"source": "rss", "text": "Bitcoin ETF inflows hit record"}]
        coins, seen, fresh = WI.aggregate(items, {"trending": []})
        assert fresh == 1  # deduped by item_id
        assert coins["XXBTZUSD"]["n"] == 1
        assert coins["XXBTZUSD"]["score"] == pytest.approx(0.2)

    def test_run_and_main(self, tmp_path, monkeypatch):
        monkeypatch.setattr(WI, "intel_dir", lambda: tmp_path)
        monkeypatch.setattr(WI, "collect", lambda f: (
            [{"source": "rss", "text": "Bitcoin ETF inflows hit record"}],
            {"coindesk": {"ok": True, "items": 1, "ts": 1000}},
            {"fear_greed": 70, "fear_greed_prev": 65, "trending": [],
             "kraken_status": "ok"}))
        out = WI.run(publish=False, use_ai=False)
        assert out["coins"] == 1 and out["fresh_items"] == 1
        assert out["bus_id"] is None
        assert (tmp_path / "webintel-history.jsonl").exists()
        assert WI.main(["--no-publish"]) == 0
