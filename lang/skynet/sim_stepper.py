import math

class Stepper:
    def __init__(self, dt):
        if dt <= 0:
            raise ValueError("dt must be greater than 0")
        self.dt = dt
        self.t = 0.0
        self.step_count = 0

    def advance(self, n=1):
        if n < 0:
            raise ValueError("n must be non-negative")
        self.t += self.dt * n
        self.step_count += n
        return self.t

    def run_until(self, t_end, fn):
        if t_end <= self.t:
            raise ValueError("t_end must be greater than current time")
        steps = int((t_end - self.t) // self.dt)
        for _ in range(steps):
            fn(self.t)
            self.advance(1)
        return self.step_count

def collect(t):
    print(f"Collecting at time {t}")

if __name__ == "__main__":
    stepper = Stepper(0.5)
    assert stepper.advance(4) == 2.0, "VECTORS: Stepper(0.5).advance(4) should be 2.0"
    assert stepper.step_count == 4, "VECTORS: Stepper(0.5).advance(4) should increment step_count by 4"
    stepper.run_until(1.0, collect)
    assert stepper.collects == [0.0, 0.5], "VECTORS: run_until(1.0, collect) should collect [0.0, 0.5]"
    try:
        Stepper(-0.1)
    except ValueError as e:
        assert str(e) == "dt must be greater than 0", "VECTORS: Stepper(-0.1) should raise ValueError"
    try:
        stepper.advance(-1)
    except ValueError as e:
        assert str(e) == "n must be non-negative", "VECTORS: stepper.advance(-1) should raise ValueError"
    try:
        stepper.run_until(0.0, collect)
    except ValueError as e:
        assert str(e) == "t_end must be greater than current time", "VECTORS: stepper.run_until(0.0, collect) should raise ValueError"
    print("PASS")
