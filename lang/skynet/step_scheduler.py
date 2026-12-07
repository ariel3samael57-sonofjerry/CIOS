class StepScheduler:
    def __init__(self, dt):
        if dt <= 0:
            raise ValueError("dt must be greater than 0")
        self.dt = dt
        self.time = 0.0
        self.step_count = 0
        self.callbacks = []

    def schedule(self, callback, every_n_steps):
        if every_n_steps < 1:
            raise ValueError("every_n_steps must be at least 1")
        self.callbacks.append((callback, every_n_steps))

    def run(self, n_steps):
        while self.step_count < n_steps:
            self.step()

    def step(self):
        self.time += self.dt
        self.step_count += 1
        for callback, every_n_steps in self.callbacks:
            if self.step_count % every_n_steps == 0:
                callback()

if __name__ == "__main__":
    def counter():
        print(f"Counter fired at time {scheduler.time}, step {scheduler.step_count}")

    scheduler = StepScheduler(dt=0.5)
    scheduler.schedule(counter, every_n_steps=2)
    scheduler.run(5)
    assert scheduler.time == 2.5
    assert scheduler.step_count == 5
    print("PASS")
