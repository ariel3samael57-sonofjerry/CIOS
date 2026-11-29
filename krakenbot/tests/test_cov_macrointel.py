"""Coverage tests for krakenbot.macrointel (macro / forex intel).

No network: fetch_all/run are driven by a stub Fetcher object.
"""

import json
import math

import pytest

from krakenbot import macrointel as mi


def _series(base, n=40, step=0.002, start="2026-10-01"):
    import datetime
    d0 = datetime.date.fromisoformat(start)
    out = {}
    for i in range(n):
        out[(d0 + datetime.timedelta(days=i)).isoformat()] = base * (1 + step * i)
    return out


class StubFetcher:
    """Stand-in for netfetch.Fetcher: canned get/json per URL pattern."""

    def __init__(self, mapping=None):
        self.mapping = mapping or {}
        self.count = 0
        self.calls = []

    def get(self, url, ttl=0, **kw):
        self.calls.append(url)
        for pat, val in self.mapping.items():
            if pat in url:
                return val
        return None

    def json(self, url, ttl=0, max_bytes=0, **kw):
        self.calls.append(url)
        for pat, val in self.mapping.items():
            if pat in url:
                return val
        return None


class TestParsers:
    def test_fred_csv(self):
        body = b"DATE,SP500\n2026-11-01,6800.5\n2026-11-02,.\nbad,row\n2026-11-03,6810.0\n"
        out = mi.parse_fred_csv(body)
        assert out == {"2026-11-01": 6800.5, "2026-11-03": 6810.0}
        assert mi.parse_fred_csv(b"") == {}
        assert mi.parse_fred_csv(None) == {}

    def test_yahoo(self):
        js = {"chart": {"result": [{"timestamp": [1795600000, 1795686400],
                                     "indicators": {"quote": [{"close": [100.0, None]}]}}]}}
        out = mi.parse_yahoo(js)
        assert len(out) == 1 and list(out.values())[0] == 100.0
        assert mi.parse_yahoo({}) == {}
        assert mi.parse_yahoo({"chart": {"result": []}}) == {}

    def test_stooq(self):
        body = b"Date,Open,High,Low,Close,Volume\n2026-11-01,1,1,1,50.5,10\n2026-11-02,1,1,1,bad,10\n"
        assert mi.parse_stooq(body) == {"2026-11-01": 50.5}
        assert mi.parse_stooq(b"") == {}
        assert mi.parse_stooq(None) == {}

    def test_kraken_ohlc(self):
        js = {"result": {"XXBTZUSD": [[1795600000, "1", "2", "3", "60000", "4", "5", "6"],
                                      [1795686400, "1", "2", "3", "61000", "4", "5", "6"]],
                        "last": 1}}
        out = mi.parse_kraken_ohlc(js, "XXBTZUSD")
        assert len(out) == 2 and list(out.values()) == [60000.0, 61000.0]
        assert mi.parse_kraken_ohlc({}, "XXBTZUSD") == {}
        assert mi.parse_kraken_ohlc({"result": {}}, "XXBTZUSD") == {}


class TestMath:
    def test_returns(self):
        s = {"2026-11-01": 100.0, "2026-11-02": 110.0, "2026-11-03": 99.0}
        r = mi.returns(s)
        assert len(r) == 2
        assert r["2026-11-02"] == pytest.approx(math.log(1.1))
        lvl = mi.returns(s, level=True)
        assert lvl["2026-11-02"] == pytest.approx(10.0)
        # Non-positive prices are skipped in log mode.
        assert mi.returns({"a": 0.0, "b": 5.0, "c": 10.0}) == {"c": math.log(2.0)}

    def test_pearson(self):
        assert mi.pearson([1, 2, 3, 4, 5], [2, 4, 6, 8, 10]) == pytest.approx(1.0)
        assert mi.pearson([1, 2, 3, 4, 5], [10, 8, 6, 4, 2]) == pytest.approx(-1.0)
        assert mi.pearson([1, 2, 3], [1, 2, 3]) is None  # too few
        assert mi.pearson([1, 1, 1, 1, 1], [1, 2, 3, 4, 5]) is None  # no variance
        assert mi.pearson([1, 2, 3, 4, 5], [5, 5, 5, 5, 5]) is None

    def test_confidence(self):
        assert mi.confidence(None, 20) == 0.0
        assert mi.confidence(0.9, 5) == 0.0
        assert mi.confidence(0.9, 30) > 0.5
        assert mi.confidence(0.0, 30) == 0.0

    def test_aligned(self):
        a = {"d1": 1.0, "d2": 2.0, "d3": 3.0}
        b = {"d1": 10.0, "d2": 20.0, "d3": 30.0}
        xs, ys = mi.aligned(a, b)
        assert (xs, ys) == ([1.0, 2.0, 3.0], [10.0, 20.0, 30.0])
        xs, ys = mi.aligned(a, b, lag=1)  # a leads b by 1
        assert (xs, ys) == ([1.0, 2.0], [20.0, 30.0])
        xs, ys = mi.aligned(a, b, window=2)
        assert xs == [2.0, 3.0]
        xs, ys = mi.aligned(a, {"d9": 1.0})
        assert (xs, ys) == ([], [])

    def test_relate(self):
        m = _series(100.0, n=120)
        c = _series(60000.0, n=120)
        rel = mi.relate(mi.returns(m), mi.returns(c))
        assert rel["n"] == 90
        assert rel["corr90"] is not None and abs(rel["corr90"]) > 0.9
        assert rel["best_lag"] == 0
        # Too little overlap -> n is tiny and correlations are None.
        rel2 = mi.relate({"a": 0.01}, {"a": 0.02})
        assert rel2["corr30"] is None and rel2["n"] == 1

    def test_pct_change(self):
        assert mi.pct_change(_series(100.0, n=30), 20) is not None
        assert mi.pct_change(_series(100.0, n=10), 20) is None
        assert mi.pct_change({"a": 0.0, "b": 1.0}, 1) is None

    def test_regime(self):
        spx = _series(5000.0, n=30, step=0.001)
        vix = _series(15.0, n=30, step=0.0)
        r = mi.regime({"SPX": spx, "VIX": vix})
        assert r["risk"] == "on"
        vix_hi = _series(30.0, n=30, step=0.0)
        assert mi.regime({"SPX": spx, "VIX": vix_hi})["risk"] == "off"
        spx_down = _series(5000.0, n=30, step=-0.003)
        assert mi.regime({"SPX": spx_down, "VIX": vix})["risk"] == "off"
        assert mi.regime({})["risk"] == "neutral"
        # Dollar + curve.
        dxy = _series(100.0, n=30, step=0.002)
        us10 = _series(4.0, n=30, step=0.0)
        us2 = _series(3.0, n=30, step=0.0)
        r2 = mi.regime({"SPX": spx, "VIX": vix, "DXY": dxy, "US10Y": us10, "US2Y": us2})
        assert r2["dollar"] == "strong"
        assert r2["curve_10y_2y"] == pytest.approx(1.0)
        dxy_down = _series(100.0, n=30, step=-0.002)
        assert mi.regime({"DXY": dxy_down})["dollar"] == "weak"

    def test_r(self):
        assert mi._r(None) is None
        assert mi._r(1.23456) == 1.235


class TestHeadlines:
    def test_counts(self):
        heads = ["Bitcoin ETF inflows hit record", "Fed signals rate cut",
                 "Stocks plunge on recession fears", "Gold steady"]
        c = mi.headline_counts(heads)
        assert c["etf_flow"] == 1
        assert c["fed"] == 1
        assert c["risk_off"] == 1
        assert c["risk_on"] == 1  # "rate cut" matches risk_on too
        assert c["inflation"] == 0


class TestAnalyze:
    def test_analyze(self):
        series = {"SPX": _series(5000.0, n=60), "VIX": _series(15.0, n=60, step=0.0),
                  "M2": _series(21000.0, n=60, step=0.0005),
                  "CPI": _series(320.0, n=60, step=0.0005)}
        crypto = {"BTC": _series(60000.0, n=60)}
        flows = {"stablecoin_supply_usd": 250_000_000_000,
                 "stablecoin_supply_chg_7d_pct": 0.5,
                 "stablecoin_supply_chg_30d_pct": 1.2}
        heads = ["Bitcoin ETF inflows hit record", "Fed holds rates"]
        assets, reg, fl = mi.analyze(series, crypto, flows, heads)
        assert "SPX~BTC" in assets
        assert "M2~BTC" not in assets  # monthly series skipped for correlations
        assert reg["risk"] in ("on", "off", "neutral")
        assert "m2_yoy_pct" in reg and "cpi_yoy_pct" in reg
        assert fl["etf_headlines"] == 1
        assert "headlines" in reg


class TestFetchAll:
    def _mapping(self):
        fred = b"DATE,VALUE\n2026-10-01,6800.0\n2026-11-01,6900.0\n"
        yahoo = {"chart": {"result": [{"timestamp": [1795600000],
                                        "indicators": {"quote": [{"close": [2700.0]}]}}]}}
        frank = {"rates": {"2026-11-01": {"EUR": 0.92, "JPY": 150.0, "GBP": 0.79, "CNY": 7.1}}}
        kraken = {"result": {"XXBTZUSD": [[1795600000, "1", "2", "3", "60000", "4", "5", "6"]],
                             "last": 1}}
        stables = {"peggedAssets": [
            {"pegType": "peggedUSD", "circulating": {"peggedUSD": 1e11},
             "circulatingPrevWeek": {"peggedUSD": 9.9e10},
             "circulatingPrevMonth": {"peggedUSD": 9.5e10}}]}
        rss = b"<rss><channel><item><title>Bitcoin ETF inflows</title></item></channel></rss>"
        return {
            "fredgraph.csv": fred,
            "finance.yahoo.com": yahoo,
            "stooq.com": b"Date,Close\n2026-11-01,2700.0\n",
            "frankfurter": frank,
            "api.kraken.com": kraken,
            "stablecoins.llama.fi": stables,
            "cnbc.com": rss,
            "feeds.content.dowjones.io": rss,
        }

    def test_fetch_all_canned(self):
        f = StubFetcher(self._mapping())
        series, crypto, flows, heads, sources = mi.fetch_all(f, days=200)
        assert "SPX" in series and "GOLD" in series
        assert "BTC" in crypto
        assert flows["stablecoin_supply_usd"] == 100_000_000_000
        assert flows["stablecoin_supply_chg_7d_pct"] is not None
        assert any("ETF" in h for h in heads)
        assert sources["fred_SPX"]["ok"] is True
        assert sources["frankfurter"]["ok"] is True

    def test_fetch_all_empty(self):
        f = StubFetcher({})
        series, crypto, flows, heads, sources = mi.fetch_all(f, days=200)
        assert series == {} and crypto == {} and heads == []
        assert flows["stablecoin_supply_usd"] is None
        assert all(not v["ok"] for v in sources.values())


class TestRun:
    def test_run_no_publish(self, monkeypatch):
        monkeypatch.setattr(mi, "fetch_all",
                            lambda f, days=200: ({"SPX": _series(5000.0, n=60)},
                                                {"BTC": _series(60000.0, n=60)},
                                                {"stablecoin_supply_usd": 1},
                                                ["Bitcoin ETF inflows"], {}))
        out = mi.run(publish=False, fetcher=StubFetcher())
        assert out["pairs"] >= 1
        assert out["regime"]["risk"] in ("on", "off", "neutral")
        assert out["bus_id"] is None

    def test_run_publish(self, monkeypatch):
        monkeypatch.setattr(mi, "fetch_all",
                            lambda f, days=200: ({"SPX": _series(5000.0, n=60)},
                                                {"BTC": _series(60000.0, n=60)},
                                                {"stablecoin_supply_usd": 1}, [], {}))
        import krakenbot.bus as bus
        monkeypatch.setattr(bus, "publish", lambda *a, **k: "mid-123")
        out = mi.run(publish=True, fetcher=StubFetcher())
        assert out["bus_id"] == "mid-123"

    def test_main(self, monkeypatch):
        monkeypatch.setattr(mi, "run", lambda publish=True: {"bus_id": None, "pairs": 0})
        assert mi.main(["--no-publish"]) == 0
        assert mi.main([]) == 0  # publish=True path still uses the stub
