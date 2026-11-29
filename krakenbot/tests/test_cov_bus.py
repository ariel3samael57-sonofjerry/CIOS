"""Coverage tests for krakenbot bus / decision_feedback / research_bus /
tickfeed (the research<->decision message bus). All state goes to tmp
dirs; no network, no orders.
"""

import json
import time
from pathlib import Path

import pytest

from krakenbot import bus
from krakenbot import decision_feedback as DF
from krakenbot import research_bus as RB
from krakenbot import tickfeed as TF


def _findings_payload():
    return {
        "signal_stats": {"momentum": {"n": 40, "precision": 0.6, "fp_rate": 0.4}},
        "regime_stats": {"fng:Greed": {"n": 10, "win_rate": 0.5, "pnl": 1.0}},
        "candidates": [{"id": "c-1", "score": 1.5}],
        "confidence": 0.5,
    }


def _feedback_payload():
    return {
        "window_s": 7 * 86400,
        "signal_outcomes": {"momentum": {"n": 10, "wins": 4, "pnl": -2.0}},
        "regime_outcomes": {"fng:Greed": {"n": 10, "wins": 4, "pnl": -2.0}},
        "totals": {"trades": 10, "wins": 4, "pnl": -2.0, "fees": 1.0},
    }


class TestBus:
    def test_publish_consume_latest_stats(self, tmp_path):
        root = tmp_path / "bus"
        mid = bus.publish("research.findings", "research", _findings_payload(), root=root)
        assert mid == 1
        got = bus.consume("decision", root=root)
        assert len(got) == 1 and got[0]["topic"] == "research.findings"
        assert got[0]["payload"]["confidence"] == 0.5
        assert bus.consume("decision", root=root) == []  # cursor advanced
        lat = bus.latest("research.findings", root=root)
        assert lat["id"] == 1
        assert bus.stats(root=root) == {"research.findings": 1}
        assert bus.latest("research.macro", root=root) is None

    def test_validate_rejects(self, tmp_path):
        root = tmp_path / "bus"
        with pytest.raises(bus.BusError, match="unknown topic"):
            bus.publish("bogus.topic", "research", {}, root=root)
        with pytest.raises(bus.BusError, match="may not publish"):
            bus.publish("research.findings", "decision", _findings_payload(), root=root)
        bad = _findings_payload()
        del bad["confidence"]
        with pytest.raises(bus.BusError, match="missing field"):
            bus.publish("research.findings", "research", bad, root=root)
        bad2 = _findings_payload()
        bad2["confidence"] = "high"
        with pytest.raises(bus.BusError, match="wrong type"):
            bus.publish("research.findings", "research", bad2, root=root)
        bad3 = _findings_payload()
        bad3["candidates"] = [{"id": "c", "score": 1.0, "api_key": "x"}]
        with pytest.raises(bus.BusError, match="forbidden key"):
            bus.publish("research.findings", "research", bad3, root=root)
        bad4 = _findings_payload()
        bad4["candidates"] = [{"id": "c", "score": float("nan")}]
        with pytest.raises(bus.BusError, match="non-finite"):
            bus.publish("research.findings", "research", bad4, root=root)
        bad5 = _findings_payload()
        bad5["candidates"] = [{"id": "x" * 500, "score": 1.0}]
        with pytest.raises(bus.BusError, match="string too long"):
            bus.publish("research.findings", "research", bad5, root=root)
        # Allowed key containing a forbidden word.
        ok = _findings_payload()
        ok["candidates"] = [{"id": "c", "score": 1.0, "cash_tied_up_pct": 0.1}]
        assert bus.publish("research.findings", "research", ok, root=root) == 1

    def test_check_value_edges(self):
        with pytest.raises(bus.BusError, match="too deep"):
            bus._check_value({"a": {"b": {"c": {"d": {"e": {"f": 1}}}}}}, "$", 0)
        with pytest.raises(bus.BusError, match="unsupported type"):
            bus._check_value({1, 2}, "$", 0)
        with pytest.raises(bus.BusError, match="list too long"):
            bus._check_value(list(range(201)), "$", 0)
        with pytest.raises(bus.BusError, match="secret-like value"):
            bus._check_value("sk-abcdefghijklmnop1234", "$", 0)

    def test_consume_no_advance(self, tmp_path):
        root = tmp_path / "bus"
        bus.publish("research.findings", "research", _findings_payload(), root=root)
        assert len(bus.consume("decision", root=root, advance=False)) == 1
        assert len(bus.consume("decision", root=root, advance=False)) == 1


class TestDecisionFeedback:
    def _journal(self, tmp_path):
        p = tmp_path / "journal.jsonl"
        now = time.time()
        lines = []
        for i in range(10):
            lines.append({"ts": now - 1000 + i * 10, "event": "SIGNAL",
                          "pair": "XXBTZUSD", "reasons": ["momentum"],
                          "shadow": {"flags": {"rsi": True},
                                     "fear_greed": {"classification": "Greed"}}})
            lines.append({"ts": now - 1000 + i * 10 + 5, "event": "PAPER_EXIT",
                          "pair": "XXBTZUSD", "pnl": -1.0 if i < 7 else 2.0,
                          "fee": 0.5})
        p.write_text("\n".join(json.dumps(x) for x in lines) + "\n")
        return p

    def test_read_tail(self, tmp_path):
        p = self._journal(tmp_path)
        evs = DF.read_tail(p)
        assert len(evs) == 20
        assert DF.read_tail(tmp_path / "no.jsonl") == []
        # max_bytes trims from the tail.
        assert len(DF.read_tail(p, max_bytes=10)) <= 1

    def test_outcomes(self, tmp_path):
        evs = DF.read_tail(self._journal(tmp_path))
        sig_o, reg_o, tot = DF.outcomes(evs, since=0)
        assert tot["trades"] == 10 and tot["wins"] == 3
        assert sig_o["momentum"]["n"] == 10
        assert reg_o["fng:Greed"]["n"] == 10
        # Events before `since` are ignored.
        sig2, _, tot2 = DF.outcomes(evs, since=time.time() + 1000)
        assert tot2["trades"] == 0

    def test_weak_areas(self):
        sig_o = {"momentum": {"n": 10, "wins": 2, "pnl": -5.0},
                 "good": {"n": 10, "wins": 8, "pnl": 5.0},
                 "tiny": {"n": 3, "wins": 0, "pnl": -1.0}}
        reqs = DF.weak_areas(sig_o, {})
        assert [r["area"] for r in reqs] == ["signal:momentum"]
        assert reqs[0]["priority"] > 0
        assert DF.weak_areas({}, {}) == []

    def test_build_hints(self):
        msgs = [{"topic": "research.findings", "ts": 1000.0, "payload": {
                    "signal_stats": {"momentum": {"n": 40, "precision": 0.8,
                                                  "fp_rate": 0.2}},
                    "confidence": 0.7}},
                {"topic": "research.webintel", "ts": 1001.0, "payload": {
                    "validated": False, "market": {"fear_greed": 70}}}]
        hints = DF.build_hints(msgs)
        assert hints["signal_weights"]["momentum"] == 1.5  # 0.8/0.5 clipped
        assert hints["features"]["webintel"]["weight"] == 0.0  # unvalidated
        assert hints["advisory_only"] is True

    def test_cycle(self, tmp_path, monkeypatch):
        root = tmp_path / "bus"
        j = self._journal(tmp_path)
        hints = tmp_path / "hints.json"
        out = DF.cycle(days=7, publish=True, root=root, journal=j, hints_path=hints)
        assert out["trades"] == 10
        assert out["feedback_id"] == 1
        # 3 weak areas: signal momentum, signal flag:rsi (shadow flag is a
        # separate outcome key), and regime fng:Greed — all 3/10 wins.
        # cycle() returns the request message ids; the areas live on the bus.
        assert len(out["requests"]) == 3
        msgs = bus.consume("research", root=root)
        reqs = [m["payload"] for m in msgs if m["topic"] == "decision.request"]
        assert {r["area"] for r in reqs} == {
            "signal:momentum", "signal:flag:rsi", "regime:fng:Greed"}
        assert hints.exists()
        assert json.loads(hints.read_text())["advisory_only"] is True
        # main() with module paths redirected to tmp (never the real bot dir).
        monkeypatch.setattr(DF, "JOURNAL", j)
        monkeypatch.setattr(DF, "HINTS", tmp_path / "hints2.json")
        monkeypatch.setenv("KRAKEN_BUS_DIR", str(tmp_path / "bus2"))
        assert DF.main(["--days", "7", "--no-publish"]) == 0
        assert (tmp_path / "hints2.json").exists()


class TestResearchBus:
    def test_build_findings(self):
        audit = {
            "components": {"momentum": {"n": 50, "precision": 0.6,
                                        "fp_rate": 0.4, "avg_net_pct": 0.1}},
            "shadow_flags": {"rsi": {"n": 20, "precision": 0.5,
                                     "fp_rate": 0.5, "avg_net_pct": 0.0}},
            "conditions": {"atr_pct": [{"bucket": "[0, 0.002)", "n": 60,
                                        "precision": 0.2, "avg_net_pct": -0.5}]},
            "entry_signals": {"n": 250, "precision": 0.4},
        }
        board = [{"id": "c-1", "score": 1.5, "trades": 20, "win_rate": 0.6,
                  "signal_filter": {"atr_min": 0.004}, "policy": {"trail": 0.01}}]
        out = RB.build_findings(summary={"candidates": 5, "passed_validation": 1,
                                         "promoted": None}, audit=audit, board=board)
        assert out["signal_stats"]["momentum"]["n"] == 50
        assert out["regime_stats"]["atr_pct [0, 0.002)"]["win_rate"] == 0.2
        assert out["candidates"][0]["params"]["signal_filter"]["atr_min"] == 0.004
        assert out["confidence"] == 0.5  # 250/500
        assert out["research"]["candidates"] == 5
        assert RB.build_findings()["confidence"] == 0.0

    def test_publish_and_consume_feedback(self, tmp_path, monkeypatch):
        root = tmp_path / "bus"
        monkeypatch.setattr(RB, "REQUESTS", tmp_path / "requests.json")
        mid = RB.publish_findings(board=[{"id": "c-1", "score": 1.0}], root=root)
        assert mid == 1
        # Decision side publishes feedback + a request; research consumes both.
        bus.publish("decision.feedback", "decision", _feedback_payload(), root=root)
        bus.publish("decision.request", "decision",
                    {"area": "signal:momentum", "reason": "weak", "priority": 0.8},
                    root=root)
        out = RB.consume_feedback(root=root)
        assert out == {"consumed": 2, "open_requests": 1}
        data = json.loads((tmp_path / "requests.json").read_text())
        assert data["requests"][0]["area"] == "signal:momentum"
        assert data["feedback"]["totals"]["trades"] == 10
        # Second consume: nothing new.
        out2 = RB.consume_feedback(root=root)
        assert out2["consumed"] == 0 and out2["open_requests"] == 1

    def test_cycle(self, tmp_path, monkeypatch):
        root = tmp_path / "bus"
        monkeypatch.setattr(RB, "REQUESTS", tmp_path / "requests.json")
        journal = tmp_path / "journal.jsonl"
        journal.write_text("")
        hints = tmp_path / "hints.json"
        out = RB.cycle(summary={"candidates": 1}, audit={}, board=[],
                       root=root, journal=journal, hints_path=hints)
        assert out["published"] == 1
        assert out["consumed"] == 1  # the decision feedback published by df.cycle
        assert out["decision"]["trades"] == 0


class TestTickfeed:
    def test_interval(self, monkeypatch):
        assert TF.tick_interval_seconds({}) == 5
        assert TF.tick_interval_seconds({"PAPER_TICK_SECONDS": "1"}) == 2  # floor
        assert TF.tick_interval_seconds({"PAPER_TICK_SECONDS": "10"}) == 10
        assert TF.tick_interval_seconds({"PAPER_TICK_SECONDS": "bogus"}) == 5
        monkeypatch.setenv("PAPER_TICK_SECONDS", "3")
        assert TF.tick_interval_seconds() == 3

    def test_parse_ticker_row(self):
        r = TF.parse_ticker_row("XXBTZUSD", {"a": ["60010"], "b": ["59990"]}, ts=123.0)
        assert r == {"ts": 123.0, "pair": "XXBTZUSD", "bid": 59990.0,
                     "ask": 60010.0, "mid": 60000.0, "spread": 20 / 60000}
        assert TF.parse_ticker_row("X", {}) is None
        assert TF.parse_ticker_row("X", {"a": ["100"], "b": ["102"]}) is None
        assert TF.parse_ticker_row("X", {"a": ["0"], "b": ["0"]}) is None

    def test_poll_tick(self):
        class Api:
            def public(self, m, d=None):
                return {"XXBTZUSD": {"a": ["60010"], "b": ["59990"]},
                        "XETHZUSD": {"a": ["2001"], "b": ["1999"]}}

        recs = TF.poll_tick(Api(), ["XXBTZUSD", "XETHZUSD", "MISSING"], ts=5.0)
        assert [r["pair"] for r in recs] == ["XXBTZUSD", "XETHZUSD"]
        assert TF.poll_tick(Api(), []) == []

    def test_ring(self, tmp_path):
        p = tmp_path / "ticks.jsonl"
        ring = TF.TickRing(p, max_bytes=100000)
        assert ring.append([]) == 0
        assert ring.read_all() == []
        recs = [{"ts": 1.0, "pair": "XXBTZUSD", "bid": 1.0, "ask": 2.0,
                 "mid": 1.5, "spread": 0.5} for _ in range(5)]
        assert ring.append(recs) == 5
        assert len(ring.read_all()) == 5
        # Small cap: appending past it rotates, keeping the newest half.
        p2 = tmp_path / "small.jsonl"
        small = TF.TickRing(p2, max_bytes=200)
        small.append(recs)  # 5 lines, ~430 bytes -> rotate to 3
        assert len(small.read_all()) == 3
        # Corrupt lines are skipped on read.
        with open(p, "a") as fh:
            fh.write("not json\n")
        assert len(ring.read_all()) == 5

    def test_start_tick_ring(self, tmp_path):
        class Api:
            def public(self, m, d=None):
                return {"XXBTZUSD": {"a": ["60010"], "b": ["59990"]}}

        ring = TF.TickRing(tmp_path / "ticks.jsonl")
        thread, stop, r = TF.start_tick_ring(Api(), lambda: ["XXBTZUSD"],
                                            ring=ring, interval_s=2)
        try:
            time.sleep(0.2)
            assert len(r.read_all()) >= 1
        finally:
            stop.set()
            thread.join(timeout=5)
        assert r.last_error is None
