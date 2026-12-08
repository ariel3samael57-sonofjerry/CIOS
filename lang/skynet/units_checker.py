import re


def parse_unit(expr):
    if not expr:
        return {}
    result = {}
    tokens = re.split(r'([*/])', expr.replace(' ', ''))
    sign = 1
    for tok in tokens:
        if tok == '*':
            sign = 1
        elif tok == '/':
            sign = -1
        elif tok:
            m = re.match(r'([a-z]+)(?:\^(-?\d+))?$', tok)
            if m:
                t = m.group(1)
                e = int(m.group(2)) if m.group(2) else 1
                e *= sign
                result[t] = result.get(t, 0) + e
    result = {k: v for k, v in result.items() if v != 0}
    return result


def _canon(d):
    pos = []
    neg = []
    for k in sorted(d):
        e = d[k]
        if e > 0:
            pos.append(f"{k}" if e == 1 else f"{k}^{e}")
        elif e < 0:
            ee = -e
            neg.append(f"{k}" if ee == 1 else f"{k}^{ee}")
    s = '*'.join(pos) if pos else ''
    if neg:
        s += '/' + '*'.join(neg)
    return s or ''


def multiply_units(a, b):
    da = parse_unit(a)
    db = parse_unit(b)
    res = {k: da.get(k, 0) + db.get(k, 0) for k in set(da) | set(db)}
    res = {k: v for k, v in res.items() if v != 0}
    return _canon(res)


def divide_units(a, b):
    da = parse_unit(a)
    db = parse_unit(b)
    res = {k: da.get(k, 0) - db.get(k, 0) for k in set(da) | set(db)}
    res = {k: v for k, v in res.items() if v != 0}
    return _canon(res)


def dims_equal(a, b):
    return parse_unit(a) == parse_unit(b)


if __name__ == '__main__':
    assert parse_unit("kg*m/s^2") == {"kg": 1, "m": 1, "s": -2}
    assert parse_unit("m*m") == {"m": 2}
    assert parse_unit("") == {}
    assert dims_equal("m/s", "m*s^-1")
    assert multiply_units("m", "m") == "m^2"
    assert divide_units("m^2", "m") == "m"
    print("PASS")
