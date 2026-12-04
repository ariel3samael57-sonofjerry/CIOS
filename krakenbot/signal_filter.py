class SignalFilter:
    def __init__(self, block_only_mtt=False):
        self.block_only_mtt = block_only_mtt

    def filter_entry(self, components):
        if not self.block_only_mtt:
            return True
        if components == ["multi_timeframe_trend"]:
            return False
        return True


def test_default_allows():
    f = SignalFilter()
    assert f.filter_entry(["multi_timeframe_trend"])


def test_gate_blocks_only_mtt():
    f = SignalFilter(block_only_mtt=True)
    assert not f.filter_entry(["multi_timeframe_trend"])
    assert f.filter_entry(["multi_timeframe_trend", "rsi"])
