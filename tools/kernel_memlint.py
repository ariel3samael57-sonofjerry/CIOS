#!/usr/bin/env python3
"""Offline memory-safety linter for Skynet/CIOS kernel C code (job #817).

Heuristic, dependency-free static pass. It strips comments and string
literals, resolves simple integer ``#define`` constants across the scanned
tree, tracks function bodies by brace depth, and reports:

* MEM001 (high)   unbounded string call: strcpy, strcat, sprintf, vsprintf, gets
* MEM002 (high)   stack array larger than ``--max-stack`` bytes (default 4096);
                  the CIOS boot stack is only 32 KiB
* MEM003 (medium) variable-length stack array (size not a compile-time constant)
* MEM004 (medium) memcpy/memmove/memset sized with ``sizeof`` of a pointer param

Usage: kernel_memlint.py [--json] [--max-stack N] PATH...
Exit status: 1 if any high finding, else 0 (2 on usage error).
"""

from __future__ import annotations

import argparse
import ast
import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

BANNED = ("strcpy", "strcat", "sprintf", "vsprintf", "gets")
ELEM_SIZE = {
    "char": 1, "int8_t": 1, "uint8_t": 1, "bool": 1, "_Bool": 1,
    "short": 2, "int16_t": 2, "uint16_t": 2,
    "int": 4, "int32_t": 4, "uint32_t": 4, "float": 4, "unsigned": 4,
    "long": 8, "int64_t": 8, "uint64_t": 8, "size_t": 8, "double": 8,
    "uintptr_t": 8, "intptr_t": 8, "ssize_t": 8,
}  # fmt: skip
DEFAULT_ELEM = 8
DEFINE_RE = re.compile(r"^[ \t]*#[ \t]*define[ \t]+([A-Za-z_]\w*)[ \t]+(.+)$", re.MULTILINE)
CALL_RE = re.compile(r"\b(" + "|".join(BANNED) + r")\s*\(")
ARRAY_RE = re.compile(
    r"(?:^|[;{}])\s*((?:static\s+|const\s+|volatile\s+|unsigned\s+|signed\s+)*)"
    r"([A-Za-z_]\w*)\b(?:\s*(\*)\s*|\s+)([A-Za-z_]\w*)\s*\[([^\]\n]+)\]"
)
MEMOP_RE = re.compile(r"\b(memcpy|memmove|memset)\s*\(([^;]*)\)\s*;")
NON_TYPES = {"return", "sizeof", "goto", "case", "else", "if", "while", "for"}


@dataclass
class Finding:
    path: str
    line: int
    rule: str
    severity: str
    message: str


def strip_code(src: str) -> str:
    """Blank out comments and string/char literals, keeping line numbers."""
    out: list[str] = []
    i, n = 0, len(src)
    while i < n:
        c = src[i]
        if src.startswith("//", i):
            j = src.find("\n", i)
            j = n if j < 0 else j
            out.append(" " * (j - i))
            i = j
        elif src.startswith("/*", i):
            j = src.find("*/", i + 2)
            j = n if j < 0 else j + 2
            out.append("".join(ch if ch == "\n" else " " for ch in src[i:j]))
            i = j
        elif c in "\"'":
            j = i + 1
            while j < n and src[j] != c and src[j] != "\n":
                j += 2 if src[j] == "\\" else 1
            j = min(j + 1, n)
            out.append(c + " " * max(0, j - i - 2) + (c if j - i >= 2 else ""))
            i = j
        else:
            out.append(c)
            i += 1
    return "".join(out)


def _eval_int(expr: str, macros: dict[str, int], depth: int = 0) -> int | None:
    expr = re.sub(r"(?<=\d)[uUlL]+\b", "", expr.strip())
    if depth > 8 or not expr:
        return None

    def sub(m: re.Match[str]) -> str:
        name = m.group(0)
        if name in macros:
            return str(macros[name])
        raise KeyError(name)

    try:
        expr = re.sub(r"\b[A-Za-z_]\w*\b", sub, expr)
        tree = ast.parse(expr, mode="eval")
    except (KeyError, SyntaxError):
        return None
    try:
        return _ast_int(tree.body)
    except (ValueError, ZeroDivisionError):
        return None


_BINOPS = {
    ast.Add: lambda a, b: a + b, ast.Sub: lambda a, b: a - b,
    ast.Mult: lambda a, b: a * b, ast.FloorDiv: lambda a, b: a // b,
    ast.Div: lambda a, b: a // b, ast.Mod: lambda a, b: a % b,
    ast.LShift: lambda a, b: a << b, ast.RShift: lambda a, b: a >> b,
}  # fmt: skip


def _ast_int(node: ast.AST) -> int:
    """Evaluate a tiny integer-only arithmetic AST (no names, no calls)."""
    if isinstance(node, ast.Constant) and isinstance(node.value, int):
        return node.value
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
        return -_ast_int(node.operand)
    if isinstance(node, ast.BinOp) and type(node.op) in _BINOPS:
        left, right = _ast_int(node.left), _ast_int(node.right)
        if isinstance(node.op, ast.LShift) and right > 64:
            raise ValueError("shift too large")
        return _BINOPS[type(node.op)](left, right)
    raise ValueError("unsupported expression")


def collect_macros(texts: list[str]) -> dict[str, int]:
    raw: dict[str, str] = {}
    for text in texts:
        for m in DEFINE_RE.finditer(strip_code(text)):
            raw[m.group(1)] = m.group(2).strip()
    macros: dict[str, int] = {}
    for _ in range(8):
        changed = False
        for name, body in raw.items():
            if name in macros:
                continue
            val = _eval_int(body, macros)
            if val is not None:
                macros[name] = val
                changed = True
        if not changed:
            break
    return macros


def _function_spans(code: str) -> list[tuple[int, int, str]]:
    """(start, end, params) offsets of top-level brace blocks opened after ')'."""
    spans: list[tuple[int, int, str]] = []
    depth, start, params = 0, -1, ""
    for i, c in enumerate(code):
        if c == "{":
            if depth == 0:
                k = i - 1
                while k >= 0 and code[k].isspace():
                    k -= 1
                if k >= 0 and code[k] == ")":
                    start = i
                    open_paren = code.rfind("(", 0, k)
                    params = code[open_paren + 1 : k] if open_paren >= 0 else ""
                else:
                    start = -1
            depth += 1
        elif c == "}" and depth > 0:
            depth -= 1
            if depth == 0 and start >= 0:
                spans.append((start, i, params))
                start = -1
    return spans


def lint_source(path: str, src: str, macros: dict[str, int], max_stack: int = 4096) -> list[Finding]:
    code = strip_code(src)
    code = "\n".join("" if ln.lstrip().startswith("#") else ln for ln in code.split("\n"))
    findings: list[Finding] = []

    def line_of(off: int) -> int:
        return code.count("\n", 0, off) + 1

    for m in CALL_RE.finditer(code):
        prev = code[max(0, m.start() - 1) : m.start()]
        if prev in (".", ">") or (prev and (prev.isalnum() or prev == "_")):
            continue
        findings.append(Finding(path, line_of(m.start()), "MEM001", "high",
                                f"unbounded {m.group(1)}(); use a length-bounded copy"))  # fmt: skip

    for start, end, params in _function_spans(code):
        body = code[start + 1 : end]
        for m in ARRAY_RE.finditer(body):
            quals, typ, star, name, size_expr = m.groups()
            if "static" in quals or typ in NON_TYPES or typ in ("struct", "enum"):
                continue
            off = start + 1 + m.start(4)
            count = _eval_int(size_expr, macros)
            if count is None:
                findings.append(Finding(path, line_of(off), "MEM003", "medium",
                                        f"stack array {name}[{size_expr.strip()}] size is not a known constant (VLA or undefined macro)"))  # fmt: skip
                continue
            elem = DEFAULT_ELEM if star else ELEM_SIZE.get(typ, DEFAULT_ELEM)
            nbytes = count * elem
            if nbytes > max_stack:
                findings.append(Finding(path, line_of(off), "MEM002", "high",
                                        f"stack array {name}[{size_expr.strip()}] is {nbytes} bytes "
                                        f"(> {max_stack}); move to static or heap"))  # fmt: skip
        ptr_params = set(re.findall(r"\*\s*([A-Za-z_]\w*)\s*(?:,|$)", params.strip()))
        for m in MEMOP_RE.finditer(body):
            args = m.group(2)
            sm = re.search(r"sizeof\s*\(?\s*([A-Za-z_]\w*)\s*\)?\s*$", args)
            if sm and sm.group(1) in ptr_params:
                findings.append(Finding(path, line_of(start + 1 + m.start()), "MEM004", "medium",
                                        f"{m.group(1)} sized by sizeof({sm.group(1)}), a pointer"))  # fmt: skip
    findings.sort(key=lambda f: (f.path, f.line, f.rule))
    return findings


def iter_sources(paths: list[str]) -> list[Path]:
    files: list[Path] = []
    for p in map(Path, paths):
        if p.is_dir():
            files.extend(sorted(q for q in p.rglob("*") if q.suffix in (".c", ".h")))
        elif p.is_file():
            files.append(p)
        else:
            raise FileNotFoundError(str(p))
    return files


def lint_paths(paths: list[str], max_stack: int = 4096) -> list[Finding]:
    files = iter_sources(paths)
    texts = {f: f.read_text(errors="replace") for f in files}
    macros = collect_macros(list(texts.values()))
    out: list[Finding] = []
    for f in files:
        if f.suffix == ".c":
            out.extend(lint_source(str(f), texts[f], macros, max_stack))
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--max-stack", type=int, default=4096)
    args = ap.parse_args(argv)
    try:
        findings = lint_paths(args.paths, args.max_stack)
    except FileNotFoundError as e:
        print(f"kernel_memlint: no such path: {e}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps([asdict(f) for f in findings], indent=2))
    else:
        for f in findings:
            print(f"{f.path}:{f.line}: {f.rule} {f.severity}: {f.message}")
        print(f"{len(findings)} finding(s)")
    return 1 if any(f.severity == "high" for f in findings) else 0


if __name__ == "__main__":
    sys.exit(main())
