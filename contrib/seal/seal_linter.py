#!/usr/bin/env python3
"""AST-based SEAL linter (SEAL 3.5.0).

Uses the real lexer/parser/checker, so braces inside strings and
``//`` comments never confuse it. (The old linter counted delimiters
per line, stripped ``#`` comments — which are not even Seal comments —
and its main() never called lint() at all.)

Checks:
  errors:   parse errors, checker errors (with line numbers when the
            compiler provides them)
  warnings: unused let bindings / match bindings / parameters,
            unused private functions, empty function bodies,
            unreachable code after return/break/continue,
            trailing whitespace, tabs, lines over 80 chars

Usage: ``python3 seal_linter.py <file.seal> [file.seal ...]``
Exit status: 1 if any errors, 0 otherwise (warnings do not fail).
"""
from __future__ import annotations

import dataclasses
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import ast_nodes as ast  # noqa: E402
from ast_nodes import SealError  # noqa: E402
from lexer import Lexer  # noqa: E402
from parser import Parser  # noqa: E402
from interp import check_program  # noqa: E402

MAX_LINE_LENGTH = 80


@dataclasses.dataclass
class Finding:
    line: int  # 1-based; 0 means "whole file"
    kind: str  # "error" or "warning"
    message: str

    def render(self, path: str) -> str:
        return f"{path}:{self.line}: {self.kind}: {self.message}"


def _walk(node):
    """Yield every AST node in a tree (dataclasses + lists)."""
    if node is None:
        return
    if isinstance(node, list):
        for item in node:
            yield from _walk(item)
        return
    if dataclasses.is_dataclass(node):
        yield node
        for field in dataclasses.fields(node):
            yield from _walk(getattr(node, field.name))


def _stmt_lists(node):
    """Yield every statement list in a tree (for unreachable checks)."""
    for n in _walk(node):
        if isinstance(n, ast.Function):
            yield n.body
        elif isinstance(n, ast.If):
            yield n.then_body
            yield n.else_body
        elif isinstance(n, (ast.While, ast.For, ast.Unsafe)):
            yield n.body
        elif isinstance(n, ast.Match):
            for arm in n.arms:
                yield arm.body


def _names_used(node) -> set[str]:
    # Call names count too: `let f = double; f(21);` uses f via the call.
    used = {n.value for n in _walk(node) if isinstance(n, ast.Name)}
    used |= {n.name for n in _walk(node) if isinstance(n, ast.Call)}
    return used


def _calls_made(program) -> set[str]:
    # A function counts as used if it is called, referenced by name
    # (first-class value: `let f = double;`, or thread_spawn(fn), which
    # takes a bare Name), or invoked as a method (`p.dist()` resolves
    # to top-level `fn dist`, receiver as first argument).
    called = set()
    for n in _walk(program):
        if isinstance(n, ast.Call):
            called.add(n.name)
        elif isinstance(n, (ast.FuncRef, ast.Name)):
            called.add(n.value if isinstance(n, ast.Name) else n.name)
        elif isinstance(n, ast.MethodCall):
            called.add(n.method)
        elif isinstance(n, ast.ModuleAccess):
            called.add(n.name)
            called.add(f"{n.module}_{n.name}")
            called.add(f"{n.module}::{n.name}")
    return called


class _LineFinder:
    """Best-effort source lines for AST findings (nodes carry no lines).

    Successive finds for the same pattern return successive matches, so
    two `Err(msg)` bindings on different lines do not both point at the
    first one. Walk order follows source order, so this lines up.
    """

    def __init__(self, lines: list[str]):
        self.lines = lines
        self._next: dict[str, int] = {}

    def find(self, pattern: str, default: int = 0) -> int:
        rx = re.compile(pattern)
        start = self._next.get(pattern, 0)
        for i in range(start, len(self.lines)):
            if rx.search(self.lines[i]):
                self._next[pattern] = i + 1
                return i + 1
        for i, line in enumerate(self.lines, 1):
            if rx.search(line):
                return i
        return default


def _lint_function(fn: ast.Function, finder: _LineFinder,
                   findings: list[Finding]) -> None:
    used = _names_used(fn.body)
    fn_line = finder.find(rf"\bfn\s+{re.escape(fn.name)}\s*\(")
    if not fn.body:
        findings.append(Finding(fn_line, "warning",
                                f"function '{fn.name}' has an empty body"))
    for param in fn.params:
        if param.name not in used:
            findings.append(Finding(
                fn_line, "warning",
                f"function '{fn.name}': unused parameter '{param.name}'"))
    for node in _walk(fn.body):
        if isinstance(node, ast.Let):
            if node.name not in used:
                line = finder.find(
                    rf"\blet\s+(mut\s+)?{re.escape(node.name)}\b", fn_line)
                findings.append(Finding(
                    line, "warning",
                    f"function '{fn.name}': unused variable '{node.name}'"))
        elif isinstance(node, ast.MatchArm) and node.binding:
            if node.binding not in _names_used(node.body):
                line = finder.find(rf"\b{re.escape(node.binding)}\b", fn_line)
                findings.append(Finding(
                    line, "warning",
                    f"function '{fn.name}': unused match binding "
                    f"'{node.binding}'"))
    for stmts in _stmt_lists(fn):
        for i, stmt in enumerate(stmts):
            if isinstance(stmt, (ast.Return, ast.Break, ast.Continue)) \
                    and i + 1 < len(stmts):
                findings.append(Finding(
                    fn_line, "warning",
                    f"function '{fn.name}': unreachable code after "
                    f"{type(stmt).__name__.lower()}"))
                break


def _lint_program(program, finder: _LineFinder,
                  origin: str | None, findings: list[Finding]) -> None:
    """AST checks, restricted to functions from `origin` when given."""
    called = _calls_made(program)

    def mine(fn):
        return origin is None or not fn.origin or fn.origin == origin

    for fn in program.functions:
        if mine(fn):
            _lint_function(fn, finder, findings)
    for mod in program.modules:
        for fn in mod.functions:
            if mine(fn):
                _lint_function(fn, finder, findings)

    # Unused private functions (top-level and module fns).
    for fn in program.functions:
        if not mine(fn) or fn.name == "main" or fn.exported or fn.public:
            continue
        if fn.name not in called:
            findings.append(Finding(
                finder.find(rf"\bfn\s+{re.escape(fn.name)}\s*\("),
                "warning", f"unused function '{fn.name}'"))
    for mod in program.modules:
        for fn in mod.functions:
            if not mine(fn) or fn.public:
                continue
            names = {fn.name, f"{mod.name}_{fn.name}",
                     f"{mod.name}::{fn.name}"}
            if not names & called:
                findings.append(Finding(
                    finder.find(rf"\bfn\s+{re.escape(fn.name)}\s*\("),
                    "warning",
                    f"unused function '{mod.name}::{fn.name}'"))


def _lint_style(lines: list[str], findings: list[Finding]) -> None:
    for i, line in enumerate(lines, 1):
        if line != line.rstrip():
            findings.append(Finding(i, "warning", "trailing whitespace"))
        if "\t" in line:
            findings.append(Finding(i, "warning", "tab character"))
        if len(line) > MAX_LINE_LENGTH:
            findings.append(Finding(
                i, "warning",
                f"line too long ({len(line)} > {MAX_LINE_LENGTH})"))


def lint_source(source: str, path: str | None = None) -> list[Finding]:
    """Lint source text. With `path`, `use` imports resolve from disk."""
    lines = source.splitlines()
    finder = _LineFinder(lines)
    findings: list[Finding] = []
    try:
        if path is not None:
            # Lazy import: loading sealc pulls in the whole compiler.
            import sealc

            program = sealc.load_program_for_file(Path(path))
            check_program(program)
            _lint_program(program, finder, str(Path(path).resolve()), findings)
        else:
            program = Parser(Lexer(source).tokenize()).parse()
            check_program(program)
            _lint_program(program, finder, None, findings)
    except SealError as err:
        findings.append(Finding(err.line or 0, "error", err.message or str(err)))
        return sorted(findings, key=lambda f: (f.line, f.kind))
    _lint_style(lines, findings)
    return sorted(findings, key=lambda f: (f.line, f.kind))


def lint_file(path: str) -> list[Finding]:
    try:
        source = Path(path).read_text(encoding="utf-8")
    except OSError as exc:
        return [Finding(0, "error", str(exc))]
    return lint_source(source, path)


class SEALLinter:
    """Backwards-compatible wrapper: lint() -> (errors, warnings)."""

    def __init__(self, source: str, path: str | None = None):
        self.source = source
        self.path = path

    def lint(self):
        findings = lint_source(self.source, self.path)
        errors = [f"{f.line}: {f.message}" for f in findings if f.kind == "error"]
        warnings = [f"{f.line}: {f.message}" for f in findings if f.kind == "warning"]
        return errors, warnings


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print("usage: seal_linter <file.seal> [file.seal ...]", file=sys.stderr)
        return 2
    had_error = False
    for path in argv[1:]:
        for finding in lint_file(path):
            print(finding.render(path))
            if finding.kind == "error":
                had_error = True
    return 1 if had_error else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
