"""Basic static timing analyzer for the AI-lang EDA kit (part A), job #3475.

period_ns(f_hz) = 1e9 / f_hz; slack_ns(delay_ns, f_hz) = period - delay;
meets_timing(delay_ns, f_hz) = slack >= 0; fmax_mhz(delay_ns) = 1000 / delay.
path_delay(gates) is the critical-path delay of a gate netlist given as
(name, delay, [input names]) tuples: max over gates of delay + the longest
path into its inputs (0 for primary inputs). Pure stdlib, paper only.
"""


def period_ns(f_hz):
    if f_hz <= 0:
        raise ValueError("frequency must be > 0")
    return 1e9 / f_hz


def slack_ns(delay_ns, f_hz):
    return period_ns(f_hz) - delay_ns


def meets_timing(delay_ns, f_hz):
    return slack_ns(delay_ns, f_hz) >= 0


def fmax_mhz(delay_ns):
    if delay_ns <= 0:
        raise ValueError("delay must be > 0")
    return 1000.0 / delay_ns


def path_delay(gates):
    """Critical-path delay. Unknown input names and cycles raise ValueError."""
    table = {}
    for name, delay, inputs in gates:
        if name in table:
            raise ValueError(f"duplicate gate {name!r}")
        table[name] = (delay, list(inputs))
    memo = {}

    def arrive(name, seen):
        if name not in table:
            raise ValueError(f"unknown input {name!r}")
        if name in memo:
            return memo[name]
        if name in seen:
            raise ValueError(f"combinational loop at {name!r}")
        delay, inputs = table[name]
        seen = seen | {name}
        memo[name] = delay + max((arrive(i, seen) for i in inputs), default=0)
        return memo[name]

    return max((arrive(n, frozenset()) for n in table), default=0)


class CircuitTiming:
    """One path: analyze(period_ns) -> (slack_ns, meets_timing, fmax_mhz)."""

    def __init__(self, path_delay_ns):
        self.path_delay = path_delay_ns

    def analyze(self, period):
        slack = period - self.path_delay
        return slack, slack >= 0, fmax_mhz(self.path_delay)


def _raises(fn, *args):
    try:
        fn(*args)
    except ValueError:
        return True
    return False


def _check(cond, what="self-test"):
    if not cond:
        raise AssertionError(what)


if __name__ == "__main__":
    tol = 1e-9
    _check(abs(period_ns(100e6) - 10.0) < tol)
    _check(abs(slack_ns(10.0, 100e6) - 0.0) < tol and meets_timing(10.0, 100e6) is True)
    _check(abs(slack_ns(12.0, 100e6) + 2.0) < tol and meets_timing(12.0, 100e6) is False)
    _check(abs(period_ns(200e6) - 5.0) < tol and abs(slack_ns(5.0, 200e6)) < tol)
    _check(abs(fmax_mhz(10.0) - 100.0) < tol)
    _check(path_delay([("a", 1, []), ("b", 2, ["a"]), ("c", 1, ["a", "b"])]) == 4)
    _check(path_delay([("x", 5, [])]) == 5)
    _check(_raises(path_delay, [("y", 1, ["nope"])]))
    # the class view of the same 10 ns path
    s, m, f = CircuitTiming(10.0).analyze(10.0)
    _check(abs(s) < tol and m is True and abs(f - 100.0) < tol)
    s, m, f = CircuitTiming(12.0).analyze(10.0)
    _check(abs(s + 2.0) < tol and m is False)
    print("PASS")
