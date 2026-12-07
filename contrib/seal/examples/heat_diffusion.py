def heat_step(u, alpha, dx, dt):
    r = alpha * dt / dx**2
    if r > 0.5:
        raise ValueError
    n = len(u)
    new_u = u[:]
    for i in range(1, n-1):
        new_u[i] = u[i] + r * (u[i-1] - 2*u[i] + u[i+1])
    return new_u

def simulate(u, alpha, dx, dt, steps):
    for _ in range(steps):
        u = heat_step(u, alpha, dx, dt)
    return u

if __name__ == "__main__":
    assert simulate([5,5,5,5], 1, 1, 0.1, 1) == [5,5,5,5]
    assert simulate([0,10,0], 1, 1, 0.25, 1) == [0, 5.0, 0]
    try:
        simulate([0,10,0], 1, 1, 0.6, 1)
    except ValueError:
        pass
    else:
        assert False
    print("PASS")
