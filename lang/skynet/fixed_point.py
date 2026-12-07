class FixedPoint:
    def __init__(self, v, s, d=""):
        self.value, self.scale, self.dimension = v, s, d
    def __eq__(self, o):
        return (self.value, self.scale, self.dimension) == (o.value, o.scale, o.dimension)
    def __add__(self, o):
        if self.scale != o.scale or self.dimension != o.dimension: raise ValueError
        return FixedPoint(self.value + o.value, self.scale, self.dimension)
    def __sub__(self, o):
        if self.scale != o.scale or self.dimension != o.dimension: raise ValueError
        return FixedPoint(self.value - o.value, self.scale, self.dimension)
    def __mul__(self, o):
        d = self.dimension + ("^2" if self.dimension == o.dimension else "*" + o.dimension) if self.dimension and o.dimension else (self.dimension or o.dimension)
        return FixedPoint(self.value * o.value, self.scale + o.scale, d)
    def to_float(self):
        return self.value / 10 ** self.scale
def fx(x): return round(x * 65536)
def to_float(v): return v / 65536
def fx_add(a, b): return a + b
def fx_mul(a, b): return (a * b) // 65536
if __name__ == "__main__":
    assert FixedPoint(150,2,"m") + FixedPoint(50,2,"m") == FixedPoint(200,2,"m")
    assert FixedPoint(150,2,"m").to_float() == 1.5
    try: FixedPoint(1,0,"m") + FixedPoint(1,0,"s")
    except ValueError: pass
    assert FixedPoint(200,2) * FixedPoint(300,2) == FixedPoint(60000,4)
    assert fx(1.5) == 98304
    assert fx_mul(fx(2), fx(3)) == fx(6)
    assert fx_mul(fx(0.5), fx(0.5)) == 16384
    assert to_float(98304) == 1.5
    print("PASS")
