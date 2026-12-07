class Quantity:
    def __init__(self, value, unit):
        self.value = value
        self.unit = unit
    def __repr__(self):
        return f"Quantity({self.value}, '{self.unit}')"
    def __eq__(self, other):
        return isinstance(other, Quantity) and self.value == other.value and self.unit == other.unit

def _check_unit(a, b):
    if a.unit != b.unit:
        raise ValueError("unit mismatch")

def add_vec(a, b):
    if len(a) != len(b):
        raise ValueError("length mismatch")
    if isinstance(a[0], Quantity):
        _check_unit(a[0], b[0])
        return [Quantity(a[i].value + b[i].value, a[0].unit) for i in range(len(a))]
    return [a[i] + b[i] for i in range(len(a))]

def mul_scalar(v, s):
    if isinstance(v[0], Quantity):
        return [Quantity(s * x.value, x.unit) for x in v]
    return [s * x for x in v]

def dot(a, b):
    if len(a) != len(b):
        raise ValueError("length mismatch")
    if isinstance(a[0], Quantity):
        _check_unit(a[0], b[0])
        return Quantity(sum(x.value * y.value for x, y in zip(a, b)), f"{a[0].unit}^2")
    return sum(x * y for x, y in zip(a, b))

def matvec(m, v):
    if len(m[0]) != len(v):
        raise ValueError("length mismatch")
    return [dot(row, v) for row in m]

def norm2(v):
    return dot(v, v) ** 0.5 if not isinstance(v[0], Quantity) else Quantity(dot(v, v).value ** 0.5, f"{v[0].unit}^2")

if __name__ == "__main__":
    q1 = [Quantity(1,"m"), Quantity(2,"m")]
    q2 = [Quantity(3,"m"), Quantity(4,"m")]
    assert add_vec(q1, q2) == [Quantity(4,"m"), Quantity(6,"m")]
    try:
        add_vec([Quantity(1,"m")], [Quantity(1,"s")])
    except ValueError:
        pass
    assert dot(q1, q2) == Quantity(11, "m^2")
    assert mul_scalar(q1, 2) == [Quantity(2,"m"), Quantity(4,"m")]
    assert dot([1,2,3],[4,5,6]) == 32
    assert matvec([[1,2],[3,4]],[5,6]) == [17,39]
    assert norm2([3,4]) == 5.0
    print("PASS")
