def poly_eval(coeffs, x):
    if not coeffs:
        raise ValueError("coeffs must not be empty")
    result = 0.0
    for c in reversed(coeffs):
        result = result * x + c
    return result

def poly_derivative(coeffs):
    if not coeffs:
        raise ValueError("coeffs must not be empty")
    if len(coeffs) == 1:
        return [0]
    return [i * coeffs[i] for i in range(1, len(coeffs))]

def poly_add(a, b):
    if not a or not b:
        raise ValueError("coeffs must not be empty")
    max_len = max(len(a), len(b))
    result = []
    for i in range(max_len):
        val_a = a[i] if i < len(a) else 0
        val_b = b[i] if i < len(b) else 0
        result.append(val_a + val_b)
    while len(result) > 1 and result[-1] == 0:
        result.pop()
    return result

if __name__ == "__main__":
    assert abs(poly_eval([1, 2, 3], 2) - 17) < 1e-9
    assert abs(poly_eval([5], 99) - 5) < 1e-9
    
    deriv1 = poly_derivative([1, 2, 3])
    assert len(deriv1) == 2
    assert abs(deriv1[0] - 2) < 1e-9
    assert abs(deriv1[1] - 6) < 1e-9
    
    deriv2 = poly_derivative([7])
    assert len(deriv2) == 1
    assert abs(deriv2[0] - 0) < 1e-9
    
    add1 = poly_add([1, 2], [3, 4, 5])
    assert len(add1) == 3
    assert abs(add1[0] - 4) < 1e-9
    assert abs(add1[1] - 6) < 1e-9
    assert abs(add1[2] - 5) < 1e-9
    
    add2 = poly_add([1, 1], [0, -1])
    assert len(add2) == 1
    assert abs(add2[0] - 1) < 1e-9
    
    try:
        poly_eval([], 1)
        assert False, "Expected ValueError"
    except ValueError:
        pass
        
    try:
        poly_derivative([])
        assert False, "Expected ValueError"
    except ValueError:
        pass
        
    try:
        poly_add([], [1])
        assert False, "Expected ValueError"
    except ValueError:
        pass
        
    print("PASS")
