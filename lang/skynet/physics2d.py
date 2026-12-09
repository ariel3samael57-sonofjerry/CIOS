class Body:
    def __init__(self, x, y, vx, vy, mass=1.0):
        if mass <= 0:
            raise ValueError
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.mass = mass

    def step(self, dt, fx=0.0, fy=0.0):
        if dt < 0:
            raise ValueError
        ax = fx / self.mass
        ay = fy / self.mass
        self.vx += ax * dt
        self.vy += ay * dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        return (self.x, self.y)

def step_bodies(bodies, dt, gravity=(0.0, -9.8)):
    for b in bodies:
        fx = b.mass * gravity[0]
        fy = b.mass * gravity[1]
        b.step(dt, fx, fy)

def momentum(bodies):
    px = sum(b.mass * b.vx for b in bodies)
    py = sum(b.mass * b.vy for b in bodies)
    return (px, py)

def kinetic_energy(bodies):
    return sum(0.5 * b.mass * (b.vx * b.vx + b.vy * b.vy) for b in bodies)

if __name__ == "__main__":
    assert Body(0,0,1,0).step(1.0) == (1.0, 0.0)
    b = Body(0,10,0,0)
    step_bodies([b], 1.0)
    assert abs(b.vy + 9.8) < 1e-9 and abs(b.y - 0.2) < 1e-9
    b = Body(0,10,0,0)
    step_bodies([b], 0.5)
    step_bodies([b], 0.5)
    assert abs(b.y - 2.65) < 1e-9
    assert momentum([Body(0,0,1,0,2.0), Body(0,0,0,3,1.0)]) == (2.0, 3.0)
    assert kinetic_energy([Body(0,0,3,4,2.0)]) == 25.0
    try:
        Body(0,0,0,0,0)
    except ValueError:
        pass
    try:
        Body(0,0,0,0).step(-1)
    except ValueError:
        pass
    print("PASS")
