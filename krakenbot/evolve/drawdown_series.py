def drawdown_series(equity):
    if not equity:
        raise ValueError("equity must not be empty")
    series = []
    peak = 0.0
    for e in equity:
        if e > peak:
            peak = e
        if peak == 0:
            series.append(0.0)
        else:
            series.append((e - peak) / peak)
    return series

def max_drawdown(equity):
    if not equity:
        raise ValueError("equity must not be empty")
    series = drawdown_series(equity)
    return min(series)

def drawdown_duration(equity):
    if not equity:
        raise ValueError("equity must not be empty")
    series = drawdown_series(equity)
    max_dur = 0
    cur_dur = 0
    for dd in series:
        if dd < 0:
            cur_dur += 1
            if cur_dur > max_dur:
                max_dur = cur_dur
        else:
            cur_dur = 0
    return max_dur

if __name__ == "__main__":
    import math
    
    def assert_close(a, b, tol=1e-9):
        if not math.isclose(a, b, rel_tol=0, abs_tol=tol):
            raise AssertionError(f"{a} != {b}")

    eq1 = [100, 120, 90, 110]
    s1 = drawdown_series(eq1)
    assert len(s1) == 4
    assert_close(s1[0], 0.0)
    assert_close(s1[1], 0.0)
    assert_close(s1[2], -0.25)
    assert_close(s1[3], -0.08333333333333333)
    
    assert_close(max_drawdown(eq1), -0.25)
    
    eq2 = [100, 120, 90, 110, 130]
    assert drawdown_duration(eq2) == 2
    
    assert_close(max_drawdown([1, 2, 3]), 0.0)
    
    try:
        drawdown_series([])
        raise AssertionError("Expected ValueError")
    except ValueError:
        pass
        
    print("PASS")
