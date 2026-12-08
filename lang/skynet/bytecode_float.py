def run_float(code):
    stack = []
    for op in code:
        if op[0] == "PUSH":
            stack.append(float(op[1]))
        elif op[0] == "ADD":
            b = stack.pop()
            a = stack.pop()
            stack.append(a + b)
        elif op[0] == "SUB":
            b = stack.pop()
            a = stack.pop()
            stack.append(a - b)
        elif op[0] == "MUL":
            b = stack.pop()
            a = stack.pop()
            stack.append(a * b)
        elif op[0] == "DIV":
            b = stack.pop()
            a = stack.pop()
            stack.append(a / b)
        elif op[0] == "NEG":
            a = stack.pop()
            stack.append(-a)
        elif op[0] == "SQRT":
            import math
            a = stack.pop()
            stack.append(math.sqrt(a))
    return stack[-1]
import math


def run_float(ops):
    stack = []
    for op in ops:
        if not op:
            raise ValueError("empty")
        name = op[0]
        if name == "PUSH":
            stack.append(float(op[1]))
        elif name == "ADD":
            b = stack.pop()
            a = stack.pop()
            stack.append(a + b)
        elif name == "SUB":
            b = stack.pop()
            a = stack.pop()
            stack.append(a - b)
        elif name == "MUL":
            b = stack.pop()
            a = stack.pop()
            stack.append(a * b)
        elif name == "DIV":
            b = stack.pop()
            a = stack.pop()
            if b == 0.0:
                raise ZeroDivisionError
            stack.append(a / b)
        elif name == "NEG":
            a = stack.pop()
            stack.append(-a)
        elif name == "SQRT":
            a = stack.pop()
            if a < 0.0:
                raise ValueError
            stack.append(math.sqrt(a))
        else:
            raise ValueError("unknown op")
    if len(stack) != 1:
        raise ValueError("underflow or empty")
    return stack[0]


if __name__ == "__main__":
    assert run_float([("PUSH", 3), ("PUSH", 4), ("ADD")]) == 7.0
    assert run_float([("PUSH", 1), ("PUSH", 2), ("SUB")]) == -1.0
    assert run_float([("PUSH", 9), ("SQRT")]) == 3.0
    try:
        run_float([("PUSH", 1), ("PUSH", 0), ("DIV")])
    except ZeroDivisionError:
        pass
    try:
        run_float([("PUSH", -1), ("SQRT")])
    except ValueError:
        pass
    print("PASS")
