class Body:
    def __init__(self, x, y, vx, vy, mass=1.0):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.mass = mass

    def step(self, dt, fx=0.0, fy=0.0):
        if self.mass <= 0:
            raise ValueError("Mass must be positive")
        if dt < 0:
            raise ValueError("Time step must be non-negative")

        ax = fx / self.mass
        ay = fy / self.mass
        self.vx += ax * dt
        self.vy += ay * dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        return (self.x, self.y)

def step_bodies(bodies, dt, gravity=(0.0, -9.8)):
    for body in bodies:
        body.step(dt, body.mass * gravity[0], body.mass * gravity[1])

def momentum(bodies):
    px = 0.0
    py = 0.0
    for body in bodies:
        px += body.mass * body.vx
        py += body.mass * body.vy
    return (px, py)

def kinetic_energy(bodies):
    energy = 0.0
    for body in bodies:
        energy += 0.5 * body.mass * (body.vx ** 2 + body.vy ** 2)
    return energy

if __name__ == "__main__":
    assert Body(0, 0, 1, 0).step(1.0) == (1.0, 0.0)
    b = Body(0, 10, 0, 0)
    step_bodies([b], 1.0)
    assert abs(b.vy + 9.8) < 1e-9 and abs(b.y - 0.2) < 1e-9
    b = Body(0, 10, 0, 0)
    step_bodies([b], 0.5, 0.5, 0.5)
    assert abs(b.y - 2.65) < 1e-9
    assert momentum([Body(0, 0, 1, 0, 2.0), Body(0, 0, 0, 3, 1.0)]) == (2.0, 3.0)
    assert kinetic_energy([Body(0, 0, 3, 4, 2.0)]) == 25.0
    print("PASS")
