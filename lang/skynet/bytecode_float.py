import math

def run_float(code):
    stack = []
    for op, *args in code:
        if op == "PUSH":
            stack.append(float(args[0]))
        elif op in ["ADD", "SUB", "MUL", "DIV"]:
            if len(stack) < 2:
                raise ValueError("Stack underflow")
            b = stack.pop()
            a = stack.pop()
            if op == "ADD":
                stack.append(a + b)
            elif op == "SUB":
                stack.append(a - b)
            elif op == "MUL":
                stack.append(a * b)
            elif op == "DIV":
                if b == 0:
                    raise ZeroDivisionError("Division by zero")
                stack.append(a / b)
        elif op == "NEG":
            if len(stack) < 1:
                raise ValueError("Stack underflow")
            stack.append(-stack.pop())
        elif op == "SQRT":
            if len(stack) < 1:
                raise ValueError("Stack underflow")
            value = stack.pop()
            if value < 0:
                raise ValueError("Square root of negative number")
            stack.append(math.sqrt(value))
        else:
            raise ValueError(f"Unknown operation: {op}")
    if len(stack) != 1:
        raise ValueError("Empty code or multiple results on stack")
    return stack[0]

# Self-contained module test
if __name__ == "__main__":
    assert run_float([("PUSH", 3), ("PUSH", 4), ("ADD",)]) == 7.0
    assert run_float([("PUSH", 1), ("PUSH", 2), ("SUB",)]) == -1.0
    assert run_float([("PUSH", 9), ("SQRT",)]) == 3.0
    try:
        run_float([("PUSH", 1), ("PUSH", 0), ("DIV",)])
    except ZeroDivisionError:
        pass
    else:
        raise AssertionError("ZeroDivisionError expected")
    try:
        run_float([("PUSH", -1), ("SQRT",)])
    except ValueError:
        pass
    else:
        raise AssertionError("ValueError expected")
    print("PASS")
