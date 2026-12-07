def heat_step(u, alpha, dx, dt):
    r = alpha * dt / dx ** 2
    if r > 0.5:
        raise ValueError("Stability condition violated")
    n = len(u)
    u_new = u.copy()
    for i in range(1, n - 1):
        u_new[i] = u[i] + r * (u[i + 1] - 2 * u[i] + u[i - 1])
    return u_new

def simulate(u, alpha, dx, dt, steps):
    for _ in range(steps):
        u = heat_step(u, alpha, dx, dt)
    return u

if __name__ == "__main__":
    # Test case 1: Unchanged vector
    u1 = [5, 5, 5, 5]
    assert simulate(u1, 1, 1, 1, 1) == u1
    print("Test case 1 passed")

    # Test case 2: Alpha=1, dx=1, dt=0.25
    u2 = [0, 10, 0]
    assert simulate(u2, 1, 1, 0.25, 1) == [0, 5.0, 0]
    print("Test case 2 passed")

    # Test case 3: dt=0.6 raises ValueError
    try:
        simulate([0, 10, 0], 1, 1, 0.6, 1)
    except ValueError as e:
        assert str(e) == "Stability condition violated"
        print("Test case 3 passed")
