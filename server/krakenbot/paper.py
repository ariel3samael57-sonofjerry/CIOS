"""Hard paper-mode guard: only read-only private Kraken calls may pass."""

READ_ONLY_PRIVATE = frozenset({
    "Balance", "BalanceEx", "TradeBalance", "OpenOrders", "ClosedOrders",
    "QueryOrders", "TradesHistory", "QueryTrades", "OpenPositions",
})


class PaperModeViolation(RuntimeError):
    pass


class PaperGuard:
    """Wraps the Kraken client. Any non-read-only private call raises."""

    def __init__(self, api):
        self._api = api

    def public(self, m, d=None):
        return self._api.public(m, d)

    def private(self, m, d=None):
        if m not in READ_ONLY_PRIVATE:
            raise PaperModeViolation("blocked private call in paper mode: " + str(m))
        return self._api.private(m, d)
