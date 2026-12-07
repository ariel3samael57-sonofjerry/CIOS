class CircuitTiming:
    def __init__(self, path_delay_ns):
        self.path_delay = path_delay_ns
    def analyze(self, period_ns):
        slack_ns = period_ns - self.path_delay
        meets_timing = slack_ns >= 0
        fmax_mhz = 1000.0 / self.path_delay
        return slack_ns, meets_timing, fmax_mhz
if __name__ == "__main__":
    t = CircuitTiming(10.0)
    s, m, f = t.analyze(10.0)
    assert abs(s - 0.0) < 1e-9 and m is True
    s, m, f = t.analyze(12.0)
    assert abs(s + 2.0) < 1e-9 and m is False
    assert abs(f - 100.0) < 1e-9
    print("PASS")
