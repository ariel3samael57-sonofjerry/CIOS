"""Fixed-timestep scheduler for Skynet simulations (job #3531).

Scheduler(dt) advances simulated time in steps of dt. Callbacks registered with
schedule(at, fn) fire once, at the first step boundary where time >= at, and
receive that boundary time. Callbacks fire in the order they were scheduled
(insertion order; functions are never compared).

Pure stdlib. Self-test: python3 lang/skynet/timestep_scheduler.py
"""


class Scheduler:
    def __init__(self, dt):
        if not dt > 0:
            raise ValueError("dt must be > 0")
        self.dt = dt
        self.t = 0.0
        self._pending = []  # insertion-ordered list of (at, fn)

    def schedule(self, at, fn):
        if at < self.t:
            raise ValueError("cannot schedule in the past")
        self._pending.append((at, fn))

    def pending(self):
        return len(self._pending)

    def run_until(self, t_end):
        if t_end < self.t:
            raise ValueError("t_end is before the current time")
        fired = 0
        while self.t < t_end:
            self.t = min(self.t + self.dt, t_end)
            due = [item for item in self._pending if item[0] <= self.t]
            if due:
                self._pending = [item for item in self._pending if item[0] > self.t]
                for _at, fn in due:
                    fn(self.t)
                    fired += 1
        return fired


def _check(cond):
    if not cond:
        raise AssertionError("self-test failed")


def _raises(exc, fn, *args):
    try:
        fn(*args)
    except exc:
        return True
    return False


if __name__ == "__main__":
    s = Scheduler(0.5)
    fired = []
    s.schedule(1.0, fired.append)
    _check(s.run_until(1.0) == 1)
    _check(fired == [1.0] and s.t == 1.0 and s.pending() == 0)

    s = Scheduler(0.5)
    fired = []
    s.schedule(0.25, fired.append)
    s.run_until(0.5)
    _check(fired == [0.5])

    s = Scheduler(0.5)
    order = []
    s.schedule(0.5, lambda t: order.append("a"))
    s.schedule(0.5, lambda t: order.append("b"))
    _check(s.run_until(0.5) == 2)
    _check(order == ["a", "b"])

    s = Scheduler(0.5)
    fired = []
    s.schedule(0.0, fired.append)
    s.run_until(0.5)
    _check(fired == [0.5])

    # final step is truncated so t lands exactly on t_end
    s = Scheduler(0.5)
    s.run_until(0.75)
    _check(s.t == 0.75)

    # each callback fires at most once
    s = Scheduler(0.5)
    fired = []
    s.schedule(0.5, fired.append)
    s.run_until(1.0)
    s.run_until(2.0)
    _check(fired == [0.5])

    _check(_raises(ValueError, Scheduler, 0))
    _check(_raises(ValueError, Scheduler, -1.0))
    s = Scheduler(0.5)
    s.run_until(1.0)
    _check(_raises(ValueError, s.schedule, 0.5, print))
    _check(_raises(ValueError, s.run_until, 0.5))
    print("PASS")
