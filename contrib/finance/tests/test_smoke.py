"""Import every cios_finance module with the network disabled."""

import importlib
import pkgutil
import socket

import pytest


@pytest.fixture
def no_network(monkeypatch):
    def guard(*a, **k):
        raise AssertionError("network access during import")

    monkeypatch.setattr(socket, "socket", guard)
    monkeypatch.setattr(socket, "create_connection", guard)


def test_import_all_modules(no_network):
    import cios_finance

    names = [m.name for m in pkgutil.walk_packages(cios_finance.__path__, "cios_finance.")]
    assert len(names) > 20
    for name in names:
        importlib.import_module(name)


def test_heavy_deps_not_imported_eagerly(no_network):
    import sys

    import cios_finance.brain  # noqa: F401
    import cios_finance.connectors  # noqa: F401
    import cios_finance.shield  # noqa: F401

    for mod in ("torch", "transformers", "ccxt", "MetaTrader5", "sklearn", "pandas_ta"):
        assert mod not in sys.modules, mod


def test_defaults_are_paper(monkeypatch):
    from cios_finance.config import load_config, live_enabled

    monkeypatch.delenv("FINANCE_LIVE_TRADING", raising=False)
    cfg = load_config()
    assert cfg["mode"] == "paper" and cfg["live_trading"] is False
    assert not live_enabled(cfg)
