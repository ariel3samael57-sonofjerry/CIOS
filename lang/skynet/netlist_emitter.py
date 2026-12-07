class Gate:
    def __init__(self, kind, output, inputs):
        self.kind = kind
        self.output = output
        self.inputs = inputs

def emit_netlist(gates, module_name):
    kinds = {"and","or","not","xor","nand","nor"}
    seen = set()
    lines = [f"module {module_name};"]
    for i, g in enumerate(gates):
        if g.kind not in kinds: raise ValueError
        if g.output in seen: raise ValueError
        seen.add(g.output)
        n = i + 1
        if g.kind == "not":
            lines.append(f"not g{n}({g.output}, {g.inputs[0]});")
        else:
            lines.append(f"{g.kind} g{n}({g.output}, {g.inputs[0]}, {g.inputs[1]});")
    lines.append("endmodule")
    return "\n".join(lines)

if __name__ == "__main__":
    gs = [Gate("and","y",["a","b"]),Gate("not","z",["y"])]
    t = emit_netlist(gs, "m")
    assert t.startswith("module")
    assert t.endswith("endmodule")
    assert "and g1(y, a, b);" in t
    assert "not g2(z, y);" in t
    print("PASS")
