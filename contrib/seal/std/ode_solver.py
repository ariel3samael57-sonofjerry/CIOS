def rk4_step(f, x, y, h):
    k1 = f(x, y)
    k2 = f(x + h/2, y + h*k1/2)
    k3 = f(x + h/2, y + h*k2/2)
    k4 = f(x + h, y + h*k3)
    return y + h*(k1 + 2*k2 + 2*k3 + k4)/6

def solve(f, x0, y0, x_end, h):
    xs, ys = [x0], [y0]
    x, y = x0, y0
    while x < x_end:
        hh = min(h, x_end - x)
        y = rk4_step(f, x, y, hh)
        x += hh
        xs.append(x)
        ys.append(y)
    return xs, ys

def solve_adaptive(f, x0, y0, x_end, h0, tol):
    xs, ys = [x0], [y0]
    x, y, h = x0, y0, h0
    while x < x_end:
        if x + h > x_end:
            h = x_end - x
        y1 = rk4_step(f, x, y, h)
        y2 = rk4_step(f, x, rk4_step(f, x, y, h/2), h/2)
        err = abs(y2 - y1)
        if err > tol:
            h /= 2
            continue
        y = y2
        x += h
        xs.append(x)
        ys.append(y)
        if err < tol/4:
            h *= 2
    return xs, ys

if __name__ == "__main__":
    import math
    f1 = lambda x, y: y
    xs, ys = solve(f1, 0.0, 1.0, 1.0, 0.1)
    assert abs(ys[-1] - math.e) < 1e-3
    f2 = lambda x, y: 2*x
    xs, ys = solve(f2, 0.0, 0.0, 1.0, 0.1)
    assert abs(ys[-1] - 1.0) < 1e-9
    print("PASS")
