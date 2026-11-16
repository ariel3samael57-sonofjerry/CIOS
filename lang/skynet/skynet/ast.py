"""Abstract syntax for Skynet v0.1. Every node records a source start."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class Node:
    line: int
    column: int


@dataclass(slots=True)
class Program(Node):
    statements: list


@dataclass(slots=True)
class Import(Node):
    path: str
    alias: str | None


@dataclass(slots=True)
class Let(Node):
    name: str
    mutable: bool
    expr: Node


@dataclass(slots=True)
class FnStmt(Node):
    name: str
    params: list[str]
    body: Block


@dataclass(slots=True)
class Return(Node):
    expr: Node | None


@dataclass(slots=True)
class If(Node):
    cond: Node
    then_branch: Block
    else_branch: Node | None


@dataclass(slots=True)
class While(Node):
    cond: Node
    body: Block


@dataclass(slots=True)
class For(Node):
    name: str
    iterable: Node
    body: Block


@dataclass(slots=True)
class Break(Node):
    pass


@dataclass(slots=True)
class Continue(Node):
    pass


@dataclass(slots=True)
class Block(Node):
    statements: list


@dataclass(slots=True)
class Assign(Node):
    target: Node
    expr: Node


@dataclass(slots=True)
class ExprStmt(Node):
    expr: Node


@dataclass(slots=True)
class Binary(Node):
    op: str
    left: Node
    right: Node


@dataclass(slots=True)
class Unary(Node):
    op: str
    expr: Node


@dataclass(slots=True)
class TryOp(Node):
    expr: Node


@dataclass(slots=True)
class Call(Node):
    callee: Node
    args: list


@dataclass(slots=True)
class Index(Node):
    object: Node
    index: Node


@dataclass(slots=True)
class Member(Node):
    object: Node
    name: str


@dataclass(slots=True)
class Name(Node):
    name: str


@dataclass(slots=True)
class IntLit(Node):
    value: int


@dataclass(slots=True)
class FloatLit(Node):
    value: float


@dataclass(slots=True)
class StrLit(Node):
    value: str


@dataclass(slots=True)
class BoolLit(Node):
    value: bool


@dataclass(slots=True)
class UnitLit(Node):
    pass


@dataclass(slots=True)
class ListLit(Node):
    elements: list


@dataclass(slots=True)
class MapLit(Node):
    entries: list


@dataclass(slots=True)
class FnExpr(Node):
    params: list[str]
    body: Block


@dataclass(slots=True)
class OkLit(Node):
    expr: Node


@dataclass(slots=True)
class ErrLit(Node):
    expr: Node
