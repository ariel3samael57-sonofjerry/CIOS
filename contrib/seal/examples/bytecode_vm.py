def run(program):
def run(program):
    stack = []
    outputs = []
    i = 0
    while i < len(program):
        instr = program[i]
        op = instr[0]
        arg = instr[1] if len(instr) > 1 else None
        if op == "PUSH":
            stack.append(arg)
        elif op == "ADD":
            if len(stack) < 2: raise ValueError("underflow")
            b = stack.pop()
            a = stack.pop()
            stack.append(a + b)
        elif op == "SUB":
            if len(stack) < 2: raise ValueError("underflow")
            b = stack.pop()
            a = stack.pop()
            stack.append(a - b)
        elif op == "MUL":
            if len(stack) < 2: raise ValueError("underflow")
            b = stack.pop()
            a = stack.pop()
            stack.append(a * b)
        elif op == "PRINT":
            if len(stack) < 1: raise ValueError("underflow")
            outputs.append(stack.pop())
        elif op == "HALT":
            break
        else:
            raise ValueError("unknown")
        i += 1
    return outputs

if __name__ == "__main__":
    p = [("PUSH",3),("PUSH",4),("ADD",),("PRINT",),("PUSH",10),("PUSH",2),("SUB",),("PRINT",),("HALT",)]
    assert run(p) == [7,8]
    try: run([("ADD",)]); assert False
    except ValueError: pass
    try: run([("PUSH",1),("BOGUS",)]); assert False
    except ValueError: pass
    print("PASS")

    stack = []
    outputs = []
    i = 0
    while i < len(program):
        instr = program[i]
        op = instr[0]
        arg = instr[1] if len(instr) > 1 else None
        if op == "PUSH":
            stack.append(arg)
        elif op == "ADD":
            if len(stack) < 2: raise ValueError("underflow")
            b = stack.pop()
            a = stack.pop()
            stack.append(a + b)
        elif op == "SUB":
            if len(stack) < 2: raise ValueError("underflow")
            b = stack.pop()
            a = stack.pop()
            stack.append(a - b)
        elif op == "MUL":
            if len(stack) < 2: raise ValueError("underflow")
            b = stack.pop()
            a = stack.pop()
            stack.append(a * b)
        elif op == "PRINT":
            if len(stack) < 1: raise ValueError("underflow")
            outputs.append(stack.pop())
        elif op == "HALT":
            break
        else:
            raise ValueError("unknown")
        i += 1
    return outputs

if __name__ == "__main__":
    p = [("PUSH",3),("PUSH",4),("ADD",),("PRINT",),("PUSH",10),("PUSH",2),("SUB",),("PRINT",),("HALT",)]
    assert run(p) == [7,8]
    try: run([("ADD",)]); assert False
    except ValueError: pass
    try: run([("PUSH",1),("BOGUS",)]); assert False
    except ValueError: pass
    print("PASS")
