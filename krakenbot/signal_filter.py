class SignalFilter:
    def __init__(self, enable_macd_gate=False, macd_precision_threshold=0.5):
        self.enable_macd_gate = enable_macd_gate
        self.macd_precision_threshold = macd_precision_threshold

    def filter(self, signals, precision_stats):
        if not self.enable_macd_gate:
            return signals

        filtered = []
        for signal in signals:
            if self._is_weak_macd_only(signal, precision_stats):
                continue
            filtered.append(signal)
        return filtered

    def _is_weak_macd_only(self, signal, precision_stats):
        if 'flag:macd' not in signal.get('components', []):
            return False

        other_components = [c for c in signal.get('components', []) if c != 'flag:macd']
        if other_components:
            return False

        macd_precision = precision_stats.get('flag:macd', 0.0)
        return macd_precision < self.macd_precision_threshold


if __name__ == "__main__":
    # Test 1: Gate disabled (default)
    sf = SignalFilter()
    signals = [{'components': ['flag:macd']}]
    assert sf.filter(signals, {'flag:macd': 0.25}) == signals

    # Test 2: Gate enabled, weak macd only
    sf = SignalFilter(enable_macd_gate=True, macd_precision_threshold=0.5)
    signals = [{'components': ['flag:macd']}]
    assert sf.filter(signals, {'flag:macd': 0.25}) == []

    # Test 3: Gate enabled, macd with other component
    signals = [{'components': ['flag:macd', 'flag:rsi']}]
    assert sf.filter(signals, {'flag:macd': 0.25}) == signals

    # Test 4: Gate enabled, strong macd only
    signals = [{'components': ['flag:macd']}]
    assert sf.filter(signals, {'flag:macd': 0.75}) == signals

    # Test 5: Gate enabled, no macd
    signals = [{'components': ['flag:rsi']}]
    assert sf.filter(signals, {'flag:macd': 0.25}) == signals
