"""Coverage tests for krakenbot.evolve.__main__ (evolve CLI).

runner.read_bot_settings and the SealStore are stubbed; no real evolve
run, no bot restart, no subprocess.
"""

import json

import pytest

from krakenbot.evolve import __main__ as M
from krakenbot.evolve.effects import declare


class FakeStore:
    """Stand-in for SealStore with canned verified/lineage data."""

    def __init__(self, *a, **k):
        self._rec = {"id": "champ-1", "kind": "genome",
                     "seal": "deadbeef" * 8, "genome": {"w_trend": 0.5}}

    def load_verified(self, fee):
        return self._rec, "verified"

    def verify_chain(self):
        return True, "chain ok"

    def lineage(self):
        return [dict(self._rec, parent=None),
                {"id": "champ-0", "kind": "baseline", "parent": None,
                 "seal": "cafebabe" * 8}]

    def rollback(self, target, fee, baseline):
        return {"id": target, "kind": "genome"}


@pytest.fixture(autouse=True)
def _patch(monkeypatch):
    monkeypatch.setattr(M.runner, "read_bot_settings",
                        lambda evolve_dir=None: ({"taker_fee": 0.0026}, {"min_conf": 0.62}))
    monkeypatch.setattr(M, "SealStore", FakeStore)
    monkeypatch.setattr(M.runner, "bot_processes", lambda: {"paper": ["123"], "live": []})
    monkeypatch.setattr(M.runner, "active_strategy", lambda evolve_dir=None: "champ-1")
    monkeypatch.setattr(M.runner, "restart_paper_bot", lambda bot_dir=None, log=print: (True, "pid 123"))
    monkeypatch.setattr(M.runner, "cap_memory", lambda mb: None)
    monkeypatch.setattr(M.runner, "run",
                        lambda **kw: {"promoted": None, "restart": False, "elapsed_s": 1.5,
                                      "evaluated": 4, "generations": 1,
                                      "early_stop": False, "resumed": False})


class TestMain:
    def test_run(self, capsys):
        assert M.main(["run", "--no-fetch", "--pop", "4", "--gens", "1",
                       "--budget-min", "1"]) == 0
        out = json.loads(capsys.readouterr().out)
        assert out["promoted"] is None and out["evaluated"] == 4

    def test_status(self, capsys):
        assert M.main(["status"]) == 0
        out = json.loads(capsys.readouterr().out)
        assert out["champion"] == "champ-1" and out["reason"] == "verified"
        assert out["chain"] == [True, "chain ok"]

    def test_list(self, capsys):
        assert M.main(["list"]) == 0
        out = capsys.readouterr().out
        assert "champ-1 genome parent=None deadbeefdead" in out
        assert "champ-0 baseline" in out

    def test_verify_ok(self, capsys):
        assert M.main(["verify"]) == 0
        assert "chain ok" in capsys.readouterr().out

    def test_verify_bad(self, monkeypatch, capsys):
        monkeypatch.setattr(FakeStore, "verify_chain", lambda self: (False, "broken"))
        assert M.main(["verify"]) == 1

    def test_rollback(self, capsys):
        with declare("fs.evolve", "bot.restart.paper"):
            assert M.main(["rollback", "champ-0", "--restart"]) == 0
        out = capsys.readouterr().out
        assert "current champion: champ-0 genome" in out
        assert "(True, 'pid 123')" in out

    def test_sync_in_sync(self, capsys):
        assert M.main(["sync"]) == 0
        assert "in sync: champ-1" in capsys.readouterr().out

    def test_sync_out_of_sync(self, monkeypatch, capsys):
        monkeypatch.setattr(M.runner, "active_strategy", lambda evolve_dir=None: "builtin")
        with declare("bot.restart.paper"):
            assert M.main(["sync"]) == 0
        assert "champion champ-1 != running builtin" in capsys.readouterr().out

    def test_restart(self, capsys):
        with declare("bot.restart.paper"):
            assert M.main(["restart"]) == 0
        assert "(True, 'pid 123')" in capsys.readouterr().out

    def test_no_args_exits_2(self):
        with pytest.raises(SystemExit) as ei:
            M.main([])
        assert ei.value.code == 2

    def test_bad_command_exits_2(self):
        with pytest.raises(SystemExit) as ei:
            M.main(["bogus"])
        assert ei.value.code == 2
