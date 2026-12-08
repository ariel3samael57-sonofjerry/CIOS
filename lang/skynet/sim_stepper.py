import sys


class Stepper:
    def __init__(self, dt):
        if dt <= 0:
            raise ValueError
        self.dt = dt
        self.t = 0.0
        self.step_count = 0

    def advance(self, n=1):
        if n == 0:
            return self.t
        self.t += self.dt * n
        self.step_count += n
        return self.t

    def run_until(self, t_end, fn):
        while self.t < t_end:
            fn(self.t)
            self.advance(1)
        return self.step_count


if __name__ == "__main__":
    s = Stepper(0.5)
    assert s.advance(4) == 2.0
    assert s.step_count == 4
    collected = []
    s2 = Stepper(0.5)
    assert s2.run_until(1.0, collected.append) == 2
    assert collected == [0.0, 0.5]
    try:
        Stepper(0)
    except ValueError:
        pass
    else:
        assert False
    s3 = Stepper(0.5)
    assert s3.advance(0) == 0.0
    print("PASS")
    sys.exit(0)
