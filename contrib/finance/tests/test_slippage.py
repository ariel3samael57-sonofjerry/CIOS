"""Slippage model simulator for the paper backtest engine (#687)."""

import pytest

from cios_finance.execution.paper import PaperBroker
from cios_finance.execution.slippage import (
    SlippageModel,
    fixed_bps_slippage,
    spread_slippage,
    sqrt_impact_slippage,
)


def test_fixed_bps_slippage():
    assert fixed_bps_slippage(100, 5) == pytest.approx(100.05)
    assert fixed_bps_slippage(100, 5, "sell") == pytest.approx(99.95)
    assert fixed_bps_slippage(100, 0) == pytest.approx(100.0)
    with pytest.raises(ValueError):
        fixed_bps_slippage(100, -1)
    with pytest.raises(ValueError):
        fixed_bps_slippage(0, 5)
    with pytest.raises(ValueError):
        fixed_bps_slippage(100, 5, "hold")


def test_spread_slippage():
    # Half of a 0.2% spread costs 0.1%.
    assert spread_slippage(100, 0.002) == pytest.approx(100.10)
    assert spread_slippage(100, 0.002, side="sell") == pytest.approx(99.90)
    assert spread_slippage(100, 0.002, fraction=1.0) == pytest.approx(100.20)
    with pytest.raises(ValueError):
        spread_slippage(100, 0.002, fraction=1.5)


def test_sqrt_impact_slippage():
    # 1% of ADV at coeff 0.01 costs 0.1% + half the spread.
    assert sqrt_impact_slippage(100, 100, 10_000, spread_frac=0.002) == pytest.approx(100.20)
    # Impact grows with the square root of size: 4x the quantity doubles it.
    small = sqrt_impact_slippage(100, 100, 10_000)
    large = sqrt_impact_slippage(100, 400, 10_000)
    assert large == pytest.approx(100 + (small - 100) * 2)
    # Zero quantity costs only the spread.
    assert sqrt_impact_slippage(100, 0, 10_000, spread_frac=0.002) == pytest.approx(100.10)
    with pytest.raises(ValueError):
        sqrt_impact_slippage(100, 100, 0)


def test_slippage_model_dispatch_and_errors():
    m = SlippageModel(kind="fixed_bps", bps=10)
    assert m.apply(100, "buy") == pytest.approx(100.10)
    assert m.apply(100, "sell") == pytest.approx(99.90)
    assert SlippageModel(kind="spread").apply(100, "buy", spread_frac=0.002) == pytest.approx(100.10)
    assert SlippageModel(kind="sqrt_impact").apply(100, "buy", qty=100, adv=10_000) == pytest.approx(100.10)
    with pytest.raises(ValueError):
        SlippageModel(kind="spread").apply(100, "buy")  # no spread given
    with pytest.raises(ValueError):
        SlippageModel(kind="sqrt_impact").apply(100, "buy")  # no qty/adv
    with pytest.raises(ValueError):
        SlippageModel(kind="voodoo").apply(100, "buy")


def test_paper_broker_applies_slippage_when_set():
    broker = PaperBroker(equity=10_000.0, prices={"XBT/USD": 100.0})
    broker.slippage_model = SlippageModel(kind="fixed_bps", bps=10)
    fill = broker.submit_intent({"pair": "XBT/USD", "side": "buy",
                                 "size_pct": 0.10, "intent_id": "t1"})
    assert fill["price"] == pytest.approx(100.10)
    assert fill["status"] == "filled"
    # Without a model the broker still fills at the quoted price.
    plain = PaperBroker(equity=10_000.0, prices={"XBT/USD": 100.0})
    assert plain.slippage_model is None
    fill2 = plain.submit_intent({"pair": "XBT/USD", "side": "buy",
                                 "size_pct": 0.10, "intent_id": "t2"})
    assert fill2["price"] == pytest.approx(100.0)
