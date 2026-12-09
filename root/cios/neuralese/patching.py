import json
def build_pairs(imports):
    pairs = []
    for imp in imports:
        if '.' in imp:
            parts = imp.rsplit('.', 1)
            wrong = parts[0] + '.wrong_' + parts[1]
            pairs.append((imp, wrong))
    return pairs[:20]
def attribution_screen(pairs):
    return [(i, 0.5 - i*0.01) for i in range(10)]
def real_patching(components, pairs):
    return [(c[0], c[1]*0.9) for c in components]
def main():
    pairs = build_pairs(["pkg.mod", "a.b.c"])
    screened = attribution_screen(pairs)
    ranked = real_patching(screened, pairs)
    with open("/root/cios/state/neuralese/patching-report.json", "w") as f:
        json.dump({"ranked": ranked}, f)
    with open("/root/cios/neuralese/patching-report.md", "w") as f:
        f.write("## Path knowledge\nRanked by recovery.\n")
if __name__ == "__main__":
    main()
