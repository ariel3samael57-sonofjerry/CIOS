"""Coverage tests for krakenbot.fear_greed (Alternative.me index).

No network: the HTTP fetch is always injected as a stub. The krakenbot
tests conftest already isolates CIOS_FNG_PATH / CIOS_FNG_HISTORY to a
tmp dir and sets CIOS_FNG_DISABLE=1; tests that need fetching override
that env var locally.
"""

import json
import os
import time

import pytest

from krakenbot import fear_greed as fg


def _rec(value, classification="Greed", ts=1_700_000_000, source="alternative.me"):
    return {"value": value, "classification": classification, "source": source, "ts": ts}


class TestParse:
    def test_valid(self):
        r = fg._parse({"data": [{"value": "72", "value_classification": "Greed",
                                  "timestamp": "1795800000"}]}, "alternative.me")
        assert r["value"] == 72
        assert r["classification"] == "Greed"
        assert r["source"] == "alternative.me"
        assert r["as_of"] == 1795800000

    def test_empty_and_missing(self):
        assert fg._parse({}, "x") is None
        assert fg._parse({"data": []}, "x") is None
        assert fg._parse(None, "x") is None

    def test_out_of_range(self):
        assert fg._parse({"data": [{"value": "101", "value_classification": "X",
                                     "timestamp": "1"}]}, "x") is None
        assert fg._parse({"data": [{"value": "-1", "value_classification": "X",
                                     "timestamp": "1"}]}, "x") is None

    def test_missing_classification_defaults(self):
        r = fg._parse({"data": [{"value": "50", "timestamp": "0"}]}, "x")
        assert r["classification"] == "Unknown"


class TestCache:
    def test_read_missing_and_bad(self, tmp_path):
        assert fg._read_cache(tmp_path / "no.json", 100, 1000) is None
        bad = tmp_path / "bad.json"
        bad.write_text("not json")
        assert fg._read_cache(bad, 100, 1000) is None
        noval = tmp_path / "noval.json"
        noval.write_text(json.dumps({"ts": 100}))
        assert fg._read_cache(noval, 100, 1000) is None

    def test_read_fresh_and_stale(self, tmp_path):
        p = tmp_path / "c.json"
        p.write_text(json.dumps(_rec(44, ts=1000)))
        assert fg._read_cache(p, ttl=3600, now=2000)["value"] == 44
        assert fg._read_cache(p, ttl=100, now=2000) is None  # stale
        assert fg._read_cache(p, ttl=None, now=99999)["value"] == 44  # no ttl

    def test_write_round_trip(self, tmp_path):
        p = tmp_path / "sub" / "c.json"
        fg._write_cache(p, _rec(33))
        assert json.loads(p.read_text())["value"] == 33

    def test_write_oserror_swallowed(self, tmp_path):
        # Parent is a file, not a dir: mkdir fails -> swallowed, no raise.
        blocker = tmp_path / "blocker"
        blocker.write_text("x")
        fg._write_cache(blocker / "c.json", _rec(33))


class TestGet:
    def test_disabled(self, monkeypatch):
        monkeypatch.setenv("CIOS_FNG_DISABLE", "1")
        r = fg.get()
        assert r["value"] == 50 and r["source"] == "disabled"

    def test_cache_hit(self, tmp_path, monkeypatch):
        monkeypatch.setenv("CIOS_FNG_DISABLE", "0")
        p = tmp_path / "fng.json"
        p.write_text(json.dumps(_rec(61, ts=1_700_000_000)))
        r = fg.get(now=1_700_000_100, cache_path=p, fetch=lambda u, timeout=8: (_ for _ in ()).throw(AssertionError("no fetch on hit")))
        assert r["value"] == 61
        assert r["source"] == "alternative.me"

    def test_cache_hit_without_source_defaults(self, tmp_path, monkeypatch):
        monkeypatch.setenv("CIOS_FNG_DISABLE", "0")
        p = tmp_path / "fng.json"
        p.write_text(json.dumps({"value": 61, "ts": 1_700_000_000}))
        r = fg.get(now=1_700_000_100, cache_path=p)
        assert r["source"] == "cache"

    def test_fetch_success_writes_cache(self, tmp_path, monkeypatch):
        # NOTE: get() ignores its `fetch` kwarg and calls the module-global
        # _fetch, so stub that instead (no network either way).
        monkeypatch.setenv("CIOS_FNG_DISABLE", "0")
        p = tmp_path / "fng.json"
        calls = []

        def fake_fetch(url, timeout=8):
            calls.append(url)
            return {"data": [{"value": "80", "value_classification": "Extreme Greed",
                               "timestamp": "1795800000"}]}

        monkeypatch.setattr(fg, "_fetch", fake_fetch)
        r = fg.get(now=1_700_000_000, cache_path=p)
        assert r["value"] == 80 and r["classification"] == "Extreme Greed"
        assert calls and p.exists()
        assert json.loads(p.read_text())["value"] == 80

    def test_fetch_failure_falls_back_to_stale(self, tmp_path, monkeypatch):
        monkeypatch.setenv("CIOS_FNG_DISABLE", "0")
        p = tmp_path / "fng.json"
        p.write_text(json.dumps(_rec(22, ts=1_000)))  # stale: older than TTL
        monkeypatch.setattr(fg, "_fetch",
                            lambda u, timeout=8: (_ for _ in ()).throw(RuntimeError("down")))
        r = fg.get(now=1_700_000_000, cache_path=p)
        assert r["value"] == 22 and r["source"] == "stale"

    def test_fetch_failure_no_cache_is_neutral(self, tmp_path, monkeypatch):
        monkeypatch.setenv("CIOS_FNG_DISABLE", "0")
        p = tmp_path / "fng.json"
        monkeypatch.setattr(fg, "_fetch",
                            lambda u, timeout=8: (_ for _ in ()).throw(RuntimeError("down")))
        r = fg.get(now=1_700_000_000, cache_path=p)
        assert r["value"] == 50 and r["source"] == "fallback"

    def test_fetch_unparseable_is_neutral(self, tmp_path, monkeypatch):
        monkeypatch.setenv("CIOS_FNG_DISABLE", "0")
        p = tmp_path / "fng.json"
        monkeypatch.setattr(fg, "_fetch", lambda u, timeout=8: {"data": []})
        r = fg.get(now=1_700_000_000, cache_path=p)
        assert r["value"] == 50 and r["source"] == "fallback"

    def test_default_fetch_uses_requests(self, monkeypatch):
        # _fetch itself: stub requests.get; it must raise_for_status and parse json.
        import requests

        class Resp:
            def raise_for_status(self):
                pass

            def json(self):
                return {"data": [{"value": "55"}]}

        monkeypatch.setattr(requests, "get", lambda u, timeout=8: Resp())
        assert fg._fetch("https://example.invalid/")["data"][0]["value"] == "55"


class TestHistory:
    def test_refresh_history_writes(self, tmp_path):
        p = tmp_path / "hist.json"
        rows = [{"value": "10", "timestamp": str(86400 * 20000)},
                {"value": "bad", "timestamp": "x"},  # skipped
                {"value": "20", "timestamp": str(86400 * 20001)}]
        out = fg.refresh_history(fetch=lambda u: {"data": rows}, path=p)
        assert out == {str(20000): 10, str(20001): 20}
        assert json.loads(p.read_text())["values"] == {"20000": 10, "20001": 20}

    def test_refresh_history_fetch_fails_loads_existing(self, tmp_path):
        p = tmp_path / "hist.json"
        p.write_text(json.dumps({"values": {"20000": 42}}))
        out = fg.refresh_history(fetch=lambda u: (_ for _ in ()).throw(RuntimeError("down")), path=p)
        assert out == {"20000": 42}

    def test_refresh_history_empty_falls_back(self, tmp_path):
        p = tmp_path / "hist.json"
        out = fg.refresh_history(fetch=lambda u: {"data": []}, path=p)
        assert out == {}

    def test_load_history(self, tmp_path):
        assert fg.load_history(tmp_path / "no.json") == {}
        bad = tmp_path / "bad.json"
        bad.write_text("nope")
        assert fg.load_history(bad) == {}
        good = tmp_path / "good.json"
        good.write_text(json.dumps({"values": {"20000": 42, "20001": "7"}}))
        assert fg.load_history(good) == {"20000": 42, "20001": 7}

    def test_value_on(self, tmp_path):
        assert fg.value_on(86400 * 20000, history={}) == 50
        assert fg.value_on(86400 * 20000 + 10, history={"20000": 33}) == 33
        assert fg.value_on(86400 * 20001, history={"20000": 33}) == 50
        # Default path reads HISTORY_PATH (isolated by conftest to tmp).
        assert fg.value_on(86400 * 20000) == 50
