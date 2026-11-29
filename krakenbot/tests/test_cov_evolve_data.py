"""Coverage tests for krakenbot.evolve.data (public OHLC cache).

No network: PublicClient is driven by a fake session; refresh() by a
fake client. All writes go to a tmp DATA_ROOT. Effects are declared
explicitly (fs.data / net.public) where the module requires them.
"""

import csv
import json
import time

import pytest

from krakenbot.evolve import data as D
from krakenbot.evolve.effects import declare


def _rows(ts0=1_700_000_000, n=10, step=300, price=100.0):
    return [[ts0 + i * step, str(price), str(price), str(price), str(price),
             "0", "10", "1"] for i in range(n)]


class FakeSession:
    def __init__(self, payload=None, error=None):
        self.payload = payload or {"error": [], "result": {"XXBTZUSD": _rows()}}
        self.error = error
        self.calls = []

    def get(self, url, params=None, timeout=20):
        self.calls.append((url, params))

        class Resp:
            def __init__(self, payload):
                self._p = payload

            def json(self):
                return self._p

        if self.error:
            raise self.error
        return Resp(self.payload)


class FakeClient:
    """Stand-in for PublicClient with canned OHLC + Spread results."""

    def __init__(self, fail_pairs=()):
        self.fail_pairs = set(fail_pairs)

    def public(self, method, params=None):
        pair = (params or {}).get("pair")
        if pair in self.fail_pairs:
            raise RuntimeError("pair down")
        if method == "OHLC":
            return {"XXBTZUSD": _rows(), "last": 1}
        if method == "Spread":
            return {"XXBTZUSD": [[1_700_000_000, "59990", "60010"],
                                 [1_700_000_300, "59995", "60005"]], "last": 1}
        raise RuntimeError("unknown method " + method)


class TestTrimLoadSaveMerge:
    def test_trim_lookback(self):
        rows = _rows(n=400)
        now = 1_700_000_000 + 399 * 300
        out = D.trim_lookback(rows, 5, days=1, now=now)
        # 1 day + 80-bar warmup (80*5min=6.67h) -> keeps roughly the last ~31h.
        assert len(out) < 400 and len(out) > 300
        assert out[-1][0] == rows[-1][0]
        assert D.trim_lookback(rows, 5, days=0) == rows
        assert D.trim_lookback([], 5) == []

    def test_load_save_csv_roundtrip(self, tmp_path, monkeypatch):
        monkeypatch.setattr(D, "DATA_ROOT", tmp_path)
        with declare("fs.data"):
            D.save_csv("XXBTZUSD", 5, _rows(n=5))
        got = D.load_csv("XXBTZUSD", 5)
        assert len(got) == 5 and got[0][0] == 1_700_000_000
        assert D.load_csv("NOPE", 5) == []
        # Header row is skipped on load.
        assert all(r[0] != "ts" for r in got)

    def test_merge(self):
        old = _rows(n=5)
        new = _rows(ts0=1_700_000_000 + 5 * 300, n=5)
        now = 1_700_000_000 + 10 * 300
        merged = D.merge(old, new, 5, now)
        assert len(merged) == 10
        # Open (not yet closed) bars are dropped.
        merged2 = D.merge(old, _rows(ts0=now, n=1), 5, now)
        assert len(merged2) == 5
        # Overlap replaces by ts.
        dup = D.merge(old, [old[0]], 5, now)
        assert len(dup) == 5

    def test_path_sanitizes(self, tmp_path, monkeypatch):
        monkeypatch.setattr(D, "DATA_ROOT", tmp_path)
        p = D._path("XXBT/ZUSD!", 5)
        assert p.name == "XXBTZUSD_5.csv" and p.parent == tmp_path / "ohlc"


class TestSlippage:
    def test_clamps(self):
        assert D.slippage_for(0.0001) == 0.0005  # floor
        assert D.slippage_for(0.004) == 0.002    # half the spread
        assert D.slippage_for(1.0) == 0.02       # cap


class TestPublicClient:
    def test_public_ok(self):
        with declare("net.public"):
            c = D.PublicClient(session=FakeSession(), min_interval=0)
            res = c.public("OHLC", {"pair": "XXBTZUSD"})
        assert "XXBTZUSD" in res

    def test_public_error_raises(self):
        with declare("net.public"):
            c = D.PublicClient(
                session=FakeSession(payload={"error": ["EGeneral:bad"], "result": {}}),
                min_interval=0)
            with pytest.raises(RuntimeError, match="EGeneral"):
                c.public("OHLC")

    def test_public_requires_effect(self):
        c = D.PublicClient(session=FakeSession(), min_interval=0)
        with pytest.raises(Exception):
            c.public("OHLC")

    def test_public_paces(self, monkeypatch):
        sleeps = []
        monkeypatch.setattr(time, "sleep", lambda s: sleeps.append(s))
        with declare("net.public"):
            c = D.PublicClient(session=FakeSession(), min_interval=1.1)
            c.public("OHLC")
            c.public("OHLC")  # second call waits
        assert sleeps and sleeps[0] > 0


class TestFetch:
    def test_fetch_pair(self, tmp_path, monkeypatch):
        monkeypatch.setattr(D, "DATA_ROOT", tmp_path)
        with declare("fs.data"):
            n = D.fetch_pair(FakeClient(), "XXBTZUSD", 5, now=1_700_000_000 + 10 * 300)
        assert n == 10
        assert (tmp_path / "ohlc" / "XXBTZUSD_5.csv").exists()

    def test_fetch_spread(self):
        assert D.fetch_spread(FakeClient(), "XXBTZUSD") == pytest.approx(
            (20 / 60000 + 10 / 60000) / 2, abs=1e-4)

    def test_fetch_spread_empty(self):
        class Empty(FakeClient):
            def public(self, method, params=None):
                return {"XXBTZUSD": [], "last": 1}
        assert D.fetch_spread(Empty(), "XXBTZUSD") == 0.002

    def test_cache_bytes_and_cap(self, tmp_path, monkeypatch):
        monkeypatch.setattr(D, "DATA_ROOT", tmp_path)
        (tmp_path / "ohlc").mkdir()
        (tmp_path / "ohlc" / "A_5.csv").write_text("x" * 1000)
        (tmp_path / "meta.json").write_text("{}")
        assert D.cache_bytes() >= 1000
        # Cap so small that enforce_cap must trim.
        monkeypatch.setattr(D, "CACHE_CAP_BYTES", 10)
        with declare("fs.data"):
            size = D.enforce_cap()
        assert size <= 1000  # trimmed at least once

    def test_load_meta(self, tmp_path, monkeypatch):
        monkeypatch.setattr(D, "DATA_ROOT", tmp_path)
        assert D.load_meta() == {}
        (tmp_path / "meta.json").write_text(json.dumps({"pairs": ["A"]}))
        assert D.load_meta() == {"pairs": ["A"]}

    def test_universe(self, monkeypatch):
        import krakenbot.scanner as sc
        monkeypatch.setattr(sc, "liquid_usd_pairs", lambda client, limit=None: ["A", "B"])
        assert D.universe(FakeClient(), limit=2) == ["A", "B"]


class TestRefresh:
    def test_refresh(self, tmp_path, monkeypatch):
        monkeypatch.setattr(D, "DATA_ROOT", tmp_path)
        monkeypatch.setattr(D, "universe", lambda client, limit=None: ["XXBTZUSD"])
        import krakenbot.fear_greed as fg
        monkeypatch.setattr(fg, "refresh_history", lambda **kw: {})
        with declare("fs.data"):
            meta = D.refresh(client=FakeClient(), pairs=["XXBTZUSD"])
        assert meta["pairs"] == ["XXBTZUSD"]
        assert meta["errors"] == 0
        assert meta["slippage"]["XXBTZUSD"] > 0
        assert meta["cache_bytes"] >= 0
        assert (tmp_path / "meta.json").exists()

    def test_refresh_pair_failure_counted(self, tmp_path, monkeypatch):
        monkeypatch.setattr(D, "DATA_ROOT", tmp_path)
        import krakenbot.fear_greed as fg
        monkeypatch.setattr(fg, "refresh_history", lambda **kw: {})
        logs = []
        with declare("fs.data"):
            meta = D.refresh(client=FakeClient(fail_pairs={"XXBTZUSD"}),
                             pairs=["XXBTZUSD"], log=logs.append)
        assert meta["errors"] == 1
        assert logs and "skip XXBTZUSD" in logs[0]
