def rk4_step(f, x, y, h):
    k1 = h * f(x, y)
    k2 = h * f(x + h / 2, y + k1 / 2)
    k3 = h * f(x + h / 2, y + k2 / 2)
    k4 = h * f(x + h, y + k3)
    return y + (k1 + 2 * k2 + 2 * k3 + k4) / 6

def solve(f, x0, y0, x_end, h):
    xs = [x0]
    ys = [y0]
    while xs[-1] < x_end:
        y_next = rk4_step(f, xs[-1], ys[-1], h)
        xs.append(xs[-1] + h)
        ys.append(y_next)
    return xs, ys

def solve_adaptive(f, x0, y0, x_end, h0, tol):
    xs = [x0]
    ys = [y0]
    h = h0
    while xs[-1] < x_end:
        y_next = rk4_step(f, xs[-1], ys[-1], h)
        y_next_double = rk4_step(f, xs[-1], ys[-1], h / 2)
        y_next_double = rk4_step(f, xs[-1] + h / 2, y_next_double, h / 2)
        error = abs(y_next - y_next_double)
        if error > tol:
            h /= 2
        else:
            xs.append(xs[-1] + h)
            ys.append(y_next)
            h *= 2
    return xs, ys

if __name__ == "__main__":
    import math
    f1 = lambda x, y: y
    x0, y0, x_end, h = 0, 1, 1.0, 0.1
    xs, ys = solve(f1, x0, y0, x_end, h)
    assert abs(ys[-1] - math.exp(1)) < 1e-3, "Test 1 failed"

    f2 = lambda x, y: 2 * x
    x0, y0, x_end, h = 0, 0, 1.0, 0.1
    xs, ys = solve(f2, x0, y0, x_end, h)
    assert abs(ys[-1] - 1.0) < 1e-9, "Test 2 failed"

    print("PASS")
