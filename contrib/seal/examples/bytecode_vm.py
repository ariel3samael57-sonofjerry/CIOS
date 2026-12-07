def run(program):
    stack = []
    outputs = []

    for opcode, value in program:
        if opcode == "PUSH":
            stack.append(value)
        elif opcode == "ADD":
            if len(stack) < 2:
                raise ValueError("Stack underflow")
            stack.append(stack.pop() + stack.pop())
        elif opcode == "SUB":
            if len(stack) < 2:
                raise ValueError("Stack underflow")
            stack.append(-stack.pop() + stack.pop())
        elif opcode == "MUL":
            if len(stack) < 2:
                raise ValueError("Stack underflow")
            stack.append(stack.pop() * stack.pop())
        elif opcode == "PRINT":
            if not stack:
                raise ValueError("Stack underflow")
            outputs.append(stack.pop())
        elif opcode == "HALT":
            break
        else:
            raise ValueError(f"Unknown opcode: {opcode}")

    return outputs

if __name__ == "__main__":
    # Test vectors
    assert run([("PUSH", 3), ("PUSH", 4), ("ADD",), ("PRINT",), ("PUSH", 10), ("PUSH", 2), ("SUB",), ("PRINT",), ("HALT",)]) == [7, 8]
    assert run([("ADD",)]) == ValueError
    assert run([("PUSH", 1), ("BOGUS",)]) == ValueError
    print("PASS")
