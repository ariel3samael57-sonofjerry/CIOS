class SignalFilter:
    def __init__(self, block_breakout_only=True):
        self.block_breakout_only = block_breakout_only

    def filter_entry(self, entry):
        if not self.block_breakout_only:
            return True
        support = entry.get('support', [])
        if support == ['breakout_volatility']:
            return False
        return True


def test_block_breakout_only():
    f = SignalFilter(block_breakout_only=True)
    assert not f.filter_entry({'support': ['breakout_volatility']})
    assert f.filter_entry({'support': ['breakout_volatility', 'rsi']})


def test_default_disabled():
    f = SignalFilter()
    assert f.filter_entry({'support': ['breakout_volatility']}) is False


def test_disabled_keeps_behaviour():
    f = SignalFilter(block_breakout_only=False)
    assert f.filter_entry({'support': ['breakout_volatility']}) is True
