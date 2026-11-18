#!/usr/bin/env python3
"""Minimal SEAL linter (paper/testnet only)."""
import sys

class SEALLinter:
    def __init__(self, source):
        self.lines = source.splitlines()
        self.errors = []
        self.warnings = []

    def lint(self):
        for i, line in enumerate(self.lines, 1):
            code = line.split("#", 1)[0]
            for left, right, name in (("(", ")", "parentheses"), ("[", "]", "brackets"), ("{", "}", "braces")):
                if code.count(left) != code.count(right):
                    self.errors.append(f"Line {i}: unbalanced {name}")
            if line != line.rstrip():
                self.warnings.append(f"Line {i}: trailing whitespace")
            if "\t" in line:
                self.warnings.append(f"Line {i}: tab character")
            if len(line) > 80:
                self.warnings.append(f"Line {i}: line too long")
        return self.errors, self.warnings

def main(argv):
    if len(argv) != 2:
        print("usage: seal_linter <file>", file=sys.stderr)
        return 2
    try:
        with open(argv[1], "r", encoding="utf-8") as f:
            source = f.read()
    except OSError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

