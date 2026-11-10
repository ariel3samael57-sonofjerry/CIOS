"""Behaviour checks: live gate, journal format, paper cycle, ledger, arb, risk."""

from cios_finance.config import load_config, live_enabled
from cios_finance.connectors.synthetic import SyntheticMarket
from cios_finance.journal import FinanceJournal, format_line
from cios_finance.strategies.base import AlphaBase, AlphaSignal


def test_live_gate_needs_all_three(monkeypatch):
    cfg = load_config()
    cfg.update(mode="live", live_trading=True)
    monkeypatch.delenv("FINANCE_LIVE_TRADING", raising=False)
    assert not live_enabled(cfg)
    monkeypatch.setenv("FINANCE_LIVE_TRADING", "true")
    assert live_enabled(cfg)
    cfg["live_trading"] = False
    assert not live_enabled(cfg)


def test_journal_lines_follow_cios_contract(tmp_path):
    j = FinanceJournal(tmp_path / "f.journal")
    line = j.warn("x" * 200)
    assert line.startswith("WRN fin ") and line.endswith("\n")
    assert len(line) == 4 + 79 + 1
    assert line[3] == " "
    assert format_line(0, "ok") == "INF ok\n"
    assert format_line(3, "d") == "DBG d\n"
    assert (tmp_path / "f.journal").read_text() == line


def _ohlc(pair="XBT/USD"):
    m = SyntheticMarket(seed=3)
    return m, {tf: m.fetch_ohlcv(pair, tf, 200) for tf in ("1m", "5m", "15m")}


def test_reconstructed_alphas_stay_shadow():
    from cios_finance.integration.adapter import AlphaLiveAdapter

    m, ohlc = _ohlc()
    adapter = AlphaLiveAdapter(load_config(), dry_run=True)
    res = adapter.run_pair_cycle("XBT/USD", ohlc, {}, m.fetch_order_book("XBT/USD"))
    assert res["dry_run"] is True
    assert res["submitted_intents"] == []
    assert res["signals_count"] > 0


class _Promoted(AlphaBase):
    alpha_id = "test_promoted"
    family = "trend"
    is_experimental = False
    reconstructed = False

    def compute(self, ohlc, features, orderbook=None, pair=""):
        return AlphaSignal(self.alpha_id, pair, 0.9, 0.9, "5m", 20.0, self.family, False, False)


class _Boom:
    def submit_intent(self, intent):
        raise AssertionError("live order manager must not be called in paper mode")

    def get_open_positions(self):
        return []

    def get_daily_pnl_pct(self):
        return 0.0


def test_promoted_alpha_paper_fills_once_and_journals():
    from cios_finance.integration.adapter import AlphaLiveAdapter

    m, ohlc = _ohlc()
    j = FinanceJournal(None)
    adapter = AlphaLiveAdapter(load_config(), live_order_manager=_Boom(), dry_run=True, journal=j)
    adapter.engine.registry.register(_Promoted())
    adapter.paper.set_price("XBT/USD", float(ohlc["1m"]["close"].iloc[-1]))
    res = adapter.run_pair_cycle("XBT/USD", ohlc, {}, None)
    assert len(res["submitted_intents"]) == 1          # not duplicated
    assert res["submitted_intents"][0]["mode"] == "paper"
    assert res["submitted_intents"][0]["metadata"]["mode"] == "paper"
    assert len(adapter.paper.fills) == 1
    assert any(l.startswith("INF fin paper buy XBT/USD") for l in j.lines)
    # cooldown blocks an immediate second trade on the same pair
    res2 = adapter.run_pair_cycle("XBT/USD", ohlc, {}, None)
    assert res2["submitted_intents"] == []
    assert any(r["reason"] == "cooldown_active" for r in res2["rejected"])


def test_kill_switch_and_kelly():
    from cios_finance.opportunity.candidate import Opportunity
    from cios_finance.risk import RiskGovernor, fractional_kelly, harvest_loss_check

    assert fractional_kelly(0.6, 2.0) == (0.6 - 0.4 / 2.0) * 0.1
    assert fractional_kelly(0.2, 1.0) == 0.0
    assert harvest_loss_check(-0.2) and not harvest_loss_check(-0.1)
    gov = RiskGovernor(load_config())
    opp = Opportunity("XBT/USD", 0.9, 0.9, 20.0, ["a"], "trending", 0.5)
    assert gov.evaluate(opp).allowed
    gov.current_drawdown_pct = 0.06
    assert gov.evaluate(opp).reason == "kill_switch_drawdown"
    gov.current_drawdown_pct = 0.0
    assert gov.evaluate(opp).reason == "halted_kill_switch"   # latched


def test_fifo_ledger(tmp_path):
    from cios_finance.accounting import TaxLedger

    led = TaxLedger(tmp_path / "ledger.csv", tax_rate=0.2)
    led.buy("BTC", 1.0, 100.0)
    led.buy("BTC", 1.0, 200.0)
    row = led.sell("BTC", 1.5, 300.0)
    assert row["capital_gain_usd"] == 1.5 * 300 - (100 + 100)
    assert row["tax_provision"] == round(row["capital_gain_usd"] * 0.2, 8)
    loss = led.sell("BTC", 0.5, 50.0)
    assert loss["capital_gain_usd"] < 0 and loss["tax_provision"] == 0.0
    assert (tmp_path / "ledger.csv").read_text().startswith("timestamp,asset")


def test_arbitrage_is_fee_aware_and_bidirectional():
    from cios_finance.strategies.arbitrage import find_gap

    a = {"bid": 100.0, "ask": 100.1}
    b = {"bid": 100.5, "ask": 100.6}
    assert find_gap("X", a, b, min_spread=0.005) is None       # gross 0.4 % < fees + min
    gap = find_gap("X", {"bid": 102.0, "ask": 102.1}, {"bid": 100.0, "ask": 100.1}, "A", "B")
    assert gap.buy_venue == "B" and gap.sell_venue == "A"
    assert gap.net_spread == gap.gross_spread - 2 * 0.0026


def test_market_maker_and_shield():
    from cios_finance.shield import SentimentShield
    from cios_finance.strategies.market_maker import quote

    q = quote("X", {"bids": [[100.0, 1]], "asks": [[101.0, 1]]}, inside=True)
    assert 100.0 < q.bid < q.ask < 101.0
    s = SentimentShield()
    assert s.is_safe(["ETF approval sparks rally"])
    assert not s.validate_news("Exchange hacked, withdrawals halted, bankrupt") and s.emergency_stop
    assert s.update_blacklist("X", -1.0, now=0) and s.is_blacklisted("X", now=10)
    assert not s.is_blacklisted("X", now=10 + 25 * 3600)


def test_features_and_kraken_signing():
    import base64

    from cios_finance.connectors.kraken_rest import NonceStore, sign
    from cios_finance.features import build_features, hurst_exponent

    _, ohlc = _ohlc()
    f = build_features(ohlc)
    assert 0.0 < f["hurst"] < 1.5 and f["regime"] in {"trending", "mean_reverting", "random"}
    assert hurst_exponent([1.0] * 50) == 0.5
    secret = base64.b64encode(b"not-a-real-secret").decode()
    sig = sign("/0/private/Balance", {"nonce": 1}, secret)
    assert len(base64.b64decode(sig)) == 64


def test_nonce_monotonic(tmp_path):
    from cios_finance.connectors.kraken_rest import NonceStore

    n = NonceStore(tmp_path / "n")
    (tmp_path / "n").write_text(str(10**15))
    assert n.next() == 10**15 + 1 and n.next() == 10**15 + 2
