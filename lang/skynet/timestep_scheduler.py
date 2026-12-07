class Scheduler:
    def __init__(self, dt):
        if dt <= 0:
            raise ValueError("dt must be greater than 0")
        self.dt = dt
        self.t = 0.0
        self.callbacks = []

    def schedule(self, at, fn):
        if at < self.t:
            raise ValueError("Cannot schedule at a time less than current time")
        self.callbacks.append((at, fn))
        self.callbacks.sort()

    def run_until(self, t_end):
        if t_end < self.t:
            raise ValueError("Cannot run until a time less than current time")
        num_fired = 0
        while self.t < t_end:
            next_time, _ = self.callbacks[0]
            if next_time > t_end:
                break
            self.t += self.dt
            while self.callbacks and self.callbacks[0][0] <= self.t:
                _, fn = self.callbacks.pop(0)
                fn(self.t)
                num_fired += 1
        if self.t != t_end:
            self.t = t_end
        return num_fired

    def pending(self):
        return len([cb for cb in self.callbacks if cb[0] > self.t])

if __name__ == "__main__":
    s = Scheduler(0.5)
    fired = []
    s.schedule(1.0, fired.append)
    assert s.run_until(1.0) == 1 and fired == [1.0] and s.t == 1.0 and s.pending() == 0

    s = Scheduler(0.5)
    fired = []
    s.schedule(0.25, fired.append)
    s.schedule(0.5, lambda t: fired.append('b'))
    s.schedule(0.5, lambda t: fired.append('a'))
    assert s.run_until(0.5) == 2 and fired == ['a', 'b']

    s = Scheduler(0.5)
    s.schedule(0.0, lambda t: fired.append('first'))
    assert s.run_until(0.5) == 1 and fired == ['first']

    print("PASS")
