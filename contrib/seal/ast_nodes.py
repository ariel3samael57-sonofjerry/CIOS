#!/usr/bin/env python3
"""SEAL 3.5.0 — AST node definitions, the SealError type, and version.

Foundation module: lexer, parser, interp, and cgen all import from here.
The version lives here (not in the CLI) so the C backend can stamp
generated code without importing the CLI module.
"""
from __future__ import annotations

import dataclasses
from typing import Any

SEAL_VERSION = "3.5.0"
VERSION = f"SEAL compiler {SEAL_VERSION}"


class SealError(Exception):
    """Compiler/runtime error with optional source location and call stack."""

    def __init__(
        self,
        message: str,
        line: int | None = None,
        col: int | None = None,
        file: str | None = None,
        stack: list | None = None,
    ):
        self.message = message
        self.line = line
        self.col = col
        self.file = file
        self.stack = list(stack or [])
        super().__init__(self.format())

    def format(self) -> str:
        loc = ""
        if self.file and self.line is not None:
            loc = f"{self.file}:{self.line}:{self.col or 1}: "
        elif self.line is not None:
            loc = f"{self.line}:{self.col or 1}: "
        msg = self.message or ""
        lines = [f"{loc}error: {msg}" if loc else f"error: {msg}"]
        if "undefined function" in msg:
            lines.append("  hint: check spelling or mark the function pub if cross-file")
        elif "cannot call private function" in msg:
            lines.append("  hint: add 'pub' to the function definition")
        elif "expected {" in msg:
            lines.append("  hint: SEAL requires braces for if/while/for bodies")
        for frame in self.stack:
            lines.append(f"  in {frame}")
        return "\n".join(lines)

    def with_stack(self, stack: list) -> "SealError":
        return SealError(self.message, self.line, self.col, self.file, stack)


@dataclasses.dataclass
class Expr: pass
@dataclasses.dataclass
class Literal(Expr): value: Any
@dataclasses.dataclass
class Name(Expr): value: str
@dataclasses.dataclass
class Unary(Expr): op: str; right: Expr  # !, -, ~, *, &
@dataclasses.dataclass
class Binary(Expr): left: Expr; op: str; right: Expr
@dataclasses.dataclass
class Call(Expr): name: str; args: list[Expr]
@dataclasses.dataclass
class MethodCall(Expr): object: Expr; method: str; args: list[Expr]
@dataclasses.dataclass
class ArrayLit(Expr): elements: list[Expr]
@dataclasses.dataclass
class Index(Expr): array: Expr; index: Expr
@dataclasses.dataclass
class Field(Expr): object: Expr; name: str
@dataclasses.dataclass
class StructLit(Expr): name: str; fields: list[tuple[str, Expr]]
@dataclasses.dataclass
class Range(Expr): start: Expr; end: Expr   # start..end (exclusive)
@dataclasses.dataclass
class FuncRef(Expr): name: str  # first-class function reference
@dataclasses.dataclass
class TupleLit(Expr): elements: list[Expr]
@dataclasses.dataclass
class EnumLit(Expr): enum_name: str; variant: str
@dataclasses.dataclass
class ModuleAccess(Expr): module: str; name: str  # mod::name

@dataclasses.dataclass
class Stmt: pass
@dataclasses.dataclass
class Let(Stmt): name: str; mutable: bool; expr: Expr
@dataclasses.dataclass
class Assign(Stmt): name: str; expr: Expr
@dataclasses.dataclass
class IndexAssign(Stmt): array: Expr; index: Expr; value: Expr
@dataclasses.dataclass
class FieldAssign(Stmt): object: Expr; name: str; value: Expr
@dataclasses.dataclass
class Print(Stmt): expr: Expr
@dataclasses.dataclass
class Return(Stmt): expr: Expr | None
@dataclasses.dataclass
class If(Stmt): condition: Expr; then_body: list[Stmt]; else_body: list[Stmt]
@dataclasses.dataclass
class While(Stmt): condition: Expr; body: list[Stmt]
@dataclasses.dataclass
class For(Stmt): var: str; iterable: Expr; body: list[Stmt]
@dataclasses.dataclass
class Break(Stmt): pass
@dataclasses.dataclass
class Continue(Stmt): pass
@dataclasses.dataclass
class ExprStmt(Stmt): expr: Expr
@dataclasses.dataclass
class FnDecl(Stmt): function: Any  # nested Function
@dataclasses.dataclass
class Unsafe(Stmt): body: list
@dataclasses.dataclass
class MatchArm:
    variant: str
    binding: str | None  # payload binding name, if any
    body: list
@dataclasses.dataclass
class Match(Stmt):
    expr: "Expr"
    arms: list  # list[MatchArm]

@dataclasses.dataclass
class Param: name: str; type_name: str
@dataclasses.dataclass
class FieldDecl: name: str; type_name: str
@dataclasses.dataclass
class StructDef:
    name: str
    fields: list[FieldDecl]
@dataclasses.dataclass
class EnumDef:
    name: str
    variants: list  # list[tuple[str, str|None]] (variant name, payload type or None)
@dataclasses.dataclass
class Function:
    name: str
    params: list[Param]
    return_type: str
    body: list[Stmt]
    exported: bool = False
    public: bool = False  # pub fn — visible outside module
    origin: str = ""  # defining file path
@dataclasses.dataclass
class ModuleDef:
    name: str
    functions: list[Function]
@dataclasses.dataclass
class ExternFn:
    name: str
    params: list[Param]
    return_type: str
@dataclasses.dataclass
class UseDecl:
    path: str

@dataclasses.dataclass
class Program:
    structs: list[StructDef]
    enums: list[EnumDef]
    modules: list[ModuleDef]
    functions: list[Function]
    externs: list[ExternFn]
    uses: list[UseDecl]
