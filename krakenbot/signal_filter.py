class SignalFilter:
    def __init__(self, block_momentum_only=False):
        self.block_momentum_only = block_momentum_only

    def is_valid_entry(self, components):
        if not self.block_momentum_only:
            return True
        if components == ["momentum"]:
            return False
        return True


def test_momentum_only_blocked():
    f = SignalFilter(block_momentum_only=True)
    assert not f.is_valid_entry(["momentum"])


def test_momentum_with_other_allowed():
    f = SignalFilter(block_momentum_only=True)
    assert f.is_valid_entry(["momentum", "volume"])


def test_disabled_keeps_old_behaviour():
    f = SignalFilter(block_momentum_only=False)
    assert f.is_valid_entry(["momentum"])
