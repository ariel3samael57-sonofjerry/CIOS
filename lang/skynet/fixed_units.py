class Fx:
    def __init__(self, v, unit):
        self.value = v
        self.unit = unit

    def __add__(self, other):
        if self.unit != other.unit:
            raise ValueError
        return Fx(self.value + other.value, self.unit)

    def __sub__(self, other):
        if self.unit != other.unit:
            raise ValueError
        return Fx(self.value - other.value, self.unit)

    def __mul__(self, other):
        a, b = self.value, other.value
        sign = 1 if (a >= 0) == (b >= 0) else -1
        val = sign * (abs(a * b) // 65536)
        return Fx(val, self.unit + "*" + other.unit)

    def __eq__(self, other):
        return self.value == other.value and self.unit == other.unit

    def to_float(self):
        return self.value / 65536
