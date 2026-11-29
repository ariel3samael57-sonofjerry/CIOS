"""Coverage tests for krakenbot.paper_report (paper dashboard snapshot)."""

import json
import os
from pathlib import Path

from krakenbot import paper_report as pr


def _state():
    return {
        "trades": 10, "wins": 6, "cash": 99500.0, "realized": 123.45,
        "fees": 12.34,
        "positions": {
            "XXBTZUSD": {"qty": 0.5, "entry": 60000.0, "mark": 61000.0},
            "XETHZUSD": {"qty": 2.0, "entry": 2000.0},  # no mark -> uses entry
        },
    }


class TestBuildDashboard:
    def test_empty_state(self):
        d = pr.build_dashboard({})
        assert d["mode"] == "paper" and d["paper_only"] is True
        assert d["equity"] == 0.0 and d["cash"] == 0.0
        assert d["trades"] == 0 and d["win_rate"] == 0.0
        assert d["open_positions"] == []
        assert d["version"] == pr.DASHBOARD_VERSION

    def test_positions_and_math(self):
        d = pr.build_dashboard(_state(), pid=123, version="9",
                               signals=[{"a": 1}], rejects=[{"b": 2}],
                               dislocations=[{"c": 3}],
                               universe=["XXBTZUSD"], fear_greed={"value": 50})
        assert d["pid"] == 123 and d["version"] == "9"
        # BTC: (61000-60000)*0.5 = 500 unrealized; ETH: 0.
        assert d["unrealized"] == 500.0
        # equity = 99500 + 0.5*61000 + 2*2000 = 134000.
        assert d["equity"] == 134000.0
        assert d["win_rate"] == 0.6
        assert d["last_signals"] == [{"a": 1}]
        assert d["universe"] == ["XXBTZUSD"]
        assert d["fear_greed"] == {"value": 50}

    def test_positions_helper_defaults(self):
        out = pr._positions({"positions": {"X": {"qty": 1}}})
        assert out[0]["entry"] == 0.0 and out[0]["mark"] == 0.0
        assert pr._positions({}) == []
        assert pr._positions({"positions": None}) == []


class TestStatusText:
    def test_text(self):
        d = pr.build_dashboard(_state())
        txt = pr.status_text(d)
        assert txt.startswith("paper equity=134000.00 cash=99500.00")
        # entry/mark use :.4g, so 60000 -> 6e+04 and 61000 -> 6.1e+04.
        assert "open XXBTZUSD qty=0.5 entry=6e+04 mark=6.1e+04 unrealized=500.00" in txt
        assert "open XETHZUSD" in txt


class TestTailEvents:
    def test_missing_file(self, tmp_path):
        assert pr._tail_events(tmp_path / "no.jsonl", ("SIGNAL",)) == {"SIGNAL": []}

    def test_mixed_lines_and_limit(self, tmp_path):
        p = tmp_path / "journal.jsonl"
        lines = ['{"event": "SIGNAL", "pair": "A", "ts": 1}',
                 'not json at all',
                 '{"event": "OTHER", "pair": "B"}']
        lines += ['{"event": "SIGNAL", "pair": "P%d", "ts": %d}' % (i, i) for i in range(8)]
        p.write_text("\n".join(lines) + "\n")
        out = pr._tail_events(p, ("SIGNAL", "OTHER"), limit=5)
        assert len(out["SIGNAL"]) == 5  # last 5 of 9
        assert out["SIGNAL"][-1]["pair"] == "P7"
        assert out["OTHER"][0]["pair"] == "B"


class TestBuildFromBotDir:
    def test_full_dir(self, tmp_path):
        data = tmp_path / "data"
        data.mkdir()
        (data / "paper_state.json").write_text(json.dumps(_state()))
        (data / "fear_greed.json").write_text(json.dumps({"value": 42}))
        (data / "universe.json").write_text(json.dumps({"pairs": ["XXBTZUSD"]}))
        (data / "journal.jsonl").write_text(
            '{"event": "SIGNAL", "pair": "XXBTZUSD", "ts": 5}\n'
            '{"event": "FILTER_REJECTED", "pair": "XETHZUSD", "ts": 6, "reason": "atr"}\n'
            '{"event": "OPPORTUNITY_REJECTED", "pair": "SOLUSD", "ts": 7, "reasons": ["mom"]}\n')
        d = pr.build_from_bot_dir(tmp_path, pid=7)
        assert d["pid"] == 7
        assert d["equity"] == 134000.0
        assert d["fear_greed"] == {"value": 42}
        assert d["universe"] == ["XXBTZUSD"]
        assert d["last_signals"] == [{"ts": 5, "pair": "XXBTZUSD"}]
        assert len(d["last_rejects"]) == 2
        assert d["last_rejects"][0]["reason"] == "atr"
        assert d["last_rejects"][1]["reason"] == "mom"

    def test_missing_files(self, tmp_path):
        d = pr.build_from_bot_dir(tmp_path)
        assert d["equity"] == 0.0 and d["universe"] == []
        assert d["fear_greed"] is None

    def test_corrupt_state_json(self, tmp_path):
        data = tmp_path / "data"
        data.mkdir()
        (data / "paper_state.json").write_text("{broken")
        d = pr.build_from_bot_dir(tmp_path)
        assert d["equity"] == 0.0


class TestWriteDashboard:
    def test_writes_all_paths(self, tmp_path):
        d = pr.build_dashboard(_state())
        a = tmp_path / "a" / "dash.json"
        b = tmp_path / "b" / "dash.json"
        text = pr.write_dashboard(d, [a, b])
        assert json.loads(a.read_text())["equity"] == 134000.0
        assert json.loads(b.read_text()) == json.loads(text)


class TestMain:
    def test_main_writes_dashboard(self, tmp_path, monkeypatch):
        # main() writes under KRAKEN_DIR and Path.home()/cios/state.
        data = tmp_path / "data"
        data.mkdir()
        (data / "paper_state.json").write_text(json.dumps(_state()))
        (tmp_path / "VERSION").write_text("9.9.9-test")
        monkeypatch.setenv("KRAKEN_DIR", str(tmp_path))
        home = tmp_path / "home"
        monkeypatch.setattr(Path, "home", classmethod(lambda cls: home))
        pr.main()
        assert json.loads((data / "paper_dashboard.json").read_text())["equity"] == 134000.0
        assert json.loads((home / "cios" / "state" / "krakenbot-dashboard.json").read_text())["equity"] == 134000.0

    def test_main_no_version_file(self, tmp_path, monkeypatch):
        data = tmp_path / "data"
        data.mkdir()
        monkeypatch.setenv("KRAKEN_DIR", str(tmp_path))
        home = tmp_path / "home"
        monkeypatch.setattr(Path, "home", classmethod(lambda cls: home))
        pr.main()  # no VERSION file -> version stays None, still writes
        assert (data / "paper_dashboard.json").exists()
