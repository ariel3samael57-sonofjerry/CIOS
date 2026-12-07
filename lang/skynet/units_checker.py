import re

def parse_unit(expr):
    if expr == "":
        return {}
    pattern = r"([a-zA-Z]+)(\^\d+)?"
    matches = re.findall(pattern, expr)
    result = {}
    for match in matches:
        base, exponent = match
        exponent = int(exponent[1:]) if exponent else 1
        if base in result:
            result[base] += exponent
        else:
            result[base] = exponent
    return result

def multiply_units(a, b):
    result = {**parse_unit(a)}
    for key, value in parse_unit(b).items():
        if key in result:
            result[key] += value
        else:
            result[key] = value
    return canonical_string(result)

def divide_units(a, b):
    result = {**parse_unit(a)}
    for key, value in parse_unit(b).items():
        if key in result:
            result[key] -= value
        else:
            result[key] = -value
    return canonical_string(result)

def canonical_string(dict):
    items = list(dict.items())
    items.sort()
    result = []
    for key, value in items:
        if value != 1:
            result.append(f"{key}^{value}")
        elif value < 0:
            result.append(f"/{abs(value)}")
        else:
            result.append(key)
    return "*".join(result)

def dims_equal(a, b):
    return parse_unit(a) == parse_unit(b)

if __name__ == "__main__":
    assert dims_equal("m/s", "m*s^-1"), "Test 1 failed"
    assert multiply_units("m", "m") == "m^2", "Test 2 failed"
    assert divide_units("m^2", "m") == "m", "Test 3 failed"
    print("PASS")
