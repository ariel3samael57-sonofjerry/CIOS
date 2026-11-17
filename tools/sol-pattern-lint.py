#!/usr/bin/env python3
"""Tiny Solidity pattern linter (offline, no network)."""
import re
import sys

CALL_RE = re.compile(r"\.(call|send|transfer|delegatecall)\s*\(")
ASSIGN_RE = re.compile(r"(?<![=!<>])=(?!=)")
LOCAL_DECL_RE = re.compile(r"\b(uint|int|bool|address|string|bytes|var)\b[^;=]*=")

def lint(code):
    issues = []
    lines = code.splitlines()
    for i, line in enumerate(lines, 1):
        stripped = line.strip()
        if not stripped or stripped.startswith("//"):
            continue
        if "tx.origin" in stripped:
            issues.append(f"{i}: tx.origin use; prefer msg.sender")
        if "delegatecall" in stripped:
            issues.append(f"{i}: delegatecall use; verify target and storage layout")
        m = CALL_RE.search(stripped)
        if m:
            window = " ".join(lines[i-1:i+2])
            if not re.search(r"\b(require|assert|try)\b", window):
                issues.append(f"{i}: unchecked external call ({m.group(1)}); check return value or use try/catch")
    # Simple function-level reentrancy heuristic.
    in_func = False
    func_name = ""
    func_line = 0
    depth = 0
    has_call = False
    has_write = False
    for i, line in enumerate(lines, 1):
        stripped = line.strip()
        if not in_func:
            fm = re.search(r"\bfunction\s+([A-Za-z_]\w*)\s*\(", stripped)
            if fm:
                in_func = True
                func_name = fm.group(1)
                func_line = i
                depth = 0
                has_call = False
                has_write = False
        if in_func:
            if CALL_RE.search(stripped):
                has_call = True
            if ASSIGN_RE.search(stripped) and not LOCAL_DECL_RE.search(stripped):
                has_write = True
            depth += stripped.count("{") - stripped.count("}")
            if depth <= 0 and "}" in stripped:
                if has_call and has_write:
                    issues.append(f"{func_line}: function {func_name} may be reentrant; use checks-effects-interactions")
                in_func = False
    return issues

def main(argv):
    if len(argv) != 2:
        print("usage: sol-pattern-lint.py <file.sol>", file=sys.stderr)
        return 2
    try:
        with open(argv[1], "r", encoding="utf-8") as f:
            code = f.read()
    except OSError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    issues = lint(code)
    for issue in issues:
        print(issue)
    return 1 if issues else 0

if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
