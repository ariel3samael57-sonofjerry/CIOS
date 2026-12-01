"""Static checker for Skynet v0.1.

Type-checks a program ahead of time, without running it: the checker
infers types (parameters from call sites and uses, returns from `return`
statements, locals from initializers) and reports inconsistent programs
-- type mismatches, undefined names, wrong arity, bad conditions, and
the like -- with source locations.

The inference core lives here, in `TypeChecker`, and is shared with the
C backend (`skynet.codegen._CodeGenerator` subclasses it): anything the
checker rejects, codegen rejects too, and anything codegen v2 learns to
lower, the checker learns to accept. The checker is the ahead-of-time
face of that core; codegen adds emission on top.

Usage::

    from skynet.checker import check_source
    result = check_source(open("hello.sky").read(), "hello.sky")
    for issue in result.issues:
        print(issue.format())

CLI: `python -m skynet check <file.sky>...` (exit 0 when clean, 1 when
any file has issues). Unlike the interpreter, the checker reports as
many issues as it can find: one per top-level unit, deduplicated.
"""

from __future__ import annotations

import dataclasses
import sys
from dataclasses import dataclass
from pathlib import Path

from skynet.ast import (
    Assign,
    Binary,
    Block,
    BoolLit,
    Break,
    Call,
    Continue,
    ExprStmt,
    FloatLit,
    FnExpr,
    FnStmt,
    For,
    If,
    Import,
    Index,
    IntLit,
    Let,
    ListLit,
    MapLit,
    Member,
    Name,
    Node,
    OkLit,
    ErrLit,
    Program,
    Return,
    StrLit,
    TryOp,
    Unary,
    UnitLit,
    While,
)
from skynet.errors import SkynetError
from skynet.parser import parse_source

__all__ = [
    "CheckError",
    "CheckIssue",
    "CheckResult",
    "TypeChecker",
    "check_file",
    "check_source",
]


class CheckError(SkynetError):
    """A static error: the program is inconsistent or unsupported."""


@dataclass(frozen=True, slots=True)
class CheckIssue:
    """One reported problem, with its source location."""

    message: str
    line: int
    column: int
    filename: str

    @classmethod
    def from_error(cls, err: SkynetError, filename: str) -> "CheckIssue":
        return cls(
            message=err.message,
            line=err.line if err.line is not None else 1,
            column=err.column if err.column is not None else 1,
            filename=err.filename or filename,
        )

    def format(self) -> str:
        return f"error: {self.message} at {self.filename}:{self.line}:{self.column}"


@dataclass(slots=True)
class CheckResult:
    """The outcome of checking one file."""

    issues: list[CheckIssue]

    @property
    def ok(self) -> bool:
        return not self.issues


# Types: "i64", "f64", "bool", "str", "unit", "void" (fn return only).
INT64_MAX = 2**63 - 1

# Builtins the interpreter provides. Only print and range are supported here.
_BUILTINS = {
    "print", "range", "str", "int", "float", "len", "push", "pop",
    "keys", "has", "get", "typeof", "is_ok", "is_err", "unwrap",
    "unwrap_err", "assert",
}


def _iter_nodes(node: Node):
    """Yield a node and all its descendant AST nodes (depth-first)."""
    yield node
    if dataclasses.is_dataclass(node):
        for field in dataclasses.fields(node):
            value = getattr(node, field.name)
            if isinstance(value, Node):
                yield from _iter_nodes(value)
            elif isinstance(value, list):
                for item in value:
                    if isinstance(item, Node):
                        yield from _iter_nodes(item)



def _has_value_return(stmt: FnStmt) -> bool:
    """True if the function body contains a `return <expr>;` anywhere."""
    return any(
        isinstance(node, Return) and node.expr is not None
        for node in _iter_nodes(stmt.body)
    )



class _Scope:
    """A lexical scope chain (mirrors skynet.env.Env, types instead of values)."""

    def __init__(self) -> None:
        self.frames: list[dict[str, tuple[str | None, bool]]] = [{}]

    def push(self) -> None:
        self.frames.append({})

    def pop(self) -> None:
        self.frames.pop()

    def define(
        self, name: str, ty: str | None, mutable: bool, node: Node, filename: str
    ) -> None:
        frame = self.frames[-1]
        if name in frame:
            raise CheckError(
                f"name '{name}' is already defined in this scope",
                node.line,
                node.column,
                filename,
            )
        frame[name] = (ty, mutable)

    def lookup(self, name: str) -> tuple[str | None, bool] | None:
        for frame in reversed(self.frames):
            if name in frame:
                return frame[name]
        return None

    def set_type(self, name: str, ty: str, node: Node, filename: str) -> bool:
        """Constrain a local binding to a type. True if it changed."""
        for frame in reversed(self.frames):
            if name in frame:
                old_ty, mutable = frame[name]
                if old_ty is None:
                    frame[name] = (ty, mutable)
                    return True
                if old_ty != ty:
                    raise CheckError(
                        f"name '{name}' is used as both {old_ty} and {ty}",
                        node.line,
                        node.column,
                        filename,
                    )
                return False
        return False




class TypeChecker:
    """Infers types and rejects inconsistent programs.

    Shared by `skynet check` (collect mode: record issues instead of
    raising) and the C backend (raise mode: first error aborts). The
    inference follows the interpreter: arithmetic needs matching operand
    types (no int/float mixing), `and`/`or`/`not` and conditions need
    bools, `==` needs matching types, and assignments keep the
    variable's type.
    """

    def __init__(
        self, program: Program, filename: str, collect: bool = False
    ) -> None:
        self.program = program
        self.filename = filename
        self._collect = collect
        self.fns: dict[str, FnStmt] = {}
        self.fn_order: list[str] = []
        self.top_lets: list[Let] = []
        self.top_types: dict[str, str | None] = {}
        self.top_mutable: dict[str, bool] = {}
        self.param_types: dict[tuple[str, str], str | None] = {}
        self.ret_types: dict[str, str | None] = {}
        self._changed = False
        # Top-level lets visible to the current walk (all of them inside
        # function bodies; only the ones defined so far at the top level).
        self._top_defined: set[str] = set()
        self._current_fn: str | None = None
        # Collect mode (`skynet check`): errors are recorded here instead
        # of raising, one per top-level unit; poisoned functions are
        # skipped in later fixpoint iterations.
        self._issues: list[CheckIssue] = []
        self._seen_issues: set[tuple[str, int, int]] = set()
        self._poisoned: set[str] = set()
        self._collect_top_level()

    @property
    def issues(self) -> list[CheckIssue]:
        """Issues recorded so far (collect mode only)."""
        return list(self._issues)

    def check(self) -> list[CheckIssue]:
        """Run inference and return the recorded issues (collect mode)."""
        self._infer()
        return self.issues

    def _record(self, err: CheckError) -> None:
        key = (err.message, err.line or 1, err.column or 1)
        if key in self._seen_issues:
            return
        self._seen_issues.add(key)
        self._issues.append(CheckIssue.from_error(err, self.filename))

    # ---------- collection ----------

    def _collect_top_level(self) -> None:
        for stmt in self.program.statements:
            if isinstance(stmt, FnStmt):
                if stmt.name in self.fns:
                    raise CheckError(
                        f"function '{stmt.name}' is already defined",
                        stmt.line,
                        stmt.column,
                        self.filename,
                    )
                if stmt.name in self.top_types:
                    raise CheckError(
                        f"name '{stmt.name}' is both a variable and a function",
                        stmt.line,
                        stmt.column,
                        self.filename,
                    )
                self.fns[stmt.name] = stmt
                self.fn_order.append(stmt.name)
                self.ret_types[stmt.name] = None
                for param in stmt.params:
                    self.param_types[(stmt.name, param)] = None
            elif isinstance(stmt, Let):
                if stmt.name in self.top_types:
                    raise CheckError(
                        f"name '{stmt.name}' is already defined in this scope",
                        stmt.line,
                        stmt.column,
                        self.filename,
                    )
                if stmt.name in self.fns:
                    raise CheckError(
                        f"name '{stmt.name}' is both a variable and a function",
                        stmt.line,
                        stmt.column,
                        self.filename,
                    )
                self.top_lets.append(stmt)
                self.top_types[stmt.name] = None
                self.top_mutable[stmt.name] = stmt.mutable

    # ---------- type inference (fixpoint) ----------

    def _infer(self) -> None:
        self._fixpoint()
        if self._issues:
            # Collect mode: errors are already recorded; defaulting unknown
            # types now would only add cascading errors.
            return
        # Anything still unknown defaults to i64 (a parameter never used in
        # a typed context); re-run once so dependent types resolve, and so
        # the checks below fire with concrete types.
        for key in self.param_types:
            if self.param_types[key] is None:
                self.param_types[key] = "i64"
        for name in self.fn_order:
            if self.ret_types[name] is None:
                self.ret_types[name] = (
                    "void" if not _has_value_return(self.fns[name]) else "i64"
                )
        for name in self.top_types:
            if self.top_types[name] is None:
                self.top_types[name] = "i64"
        self._fixpoint()

    def _fixpoint(self) -> None:
        for _ in range(10):
            self._changed = False
            for name in self.fn_order:
                if name in self._poisoned:
                    continue
                if self._collect:
                    try:
                        self._infer_fn(name)
                    except CheckError as err:
                        self._record(err)
                        self._poisoned.add(name)
                        # Don't let a half-inferred signature cascade into
                        # callers: unknown types produce no further errors.
                        self.ret_types[name] = None
                        for param in self.fns[name].params:
                            self.param_types[(name, param)] = None
                else:
                    self._infer_fn(name)
            self._infer_top_level()
            if not self._changed:
                return

    def _infer_fn(self, name: str) -> None:
        stmt = self.fns[name]
        self._current_fn = name
        self._top_defined = set(self.top_types)
        scope = _Scope()
        for param in stmt.params:
            scope.define(
                param, self.param_types[(name, param)], False, stmt, self.filename
            )
        self._infer_block(stmt.body, scope, name)

    def _infer_top_level(self) -> None:
        self._current_fn = None
        self._top_defined = set()
        scope = _Scope()
        for stmt in self.program.statements:
            if isinstance(stmt, FnStmt):
                continue
            if self._collect:
                try:
                    self._infer_top_level_stmt(stmt, scope)
                except CheckError as err:
                    self._record(err)
                    if isinstance(stmt, Let):
                        # Keep the name visible (unknown type) so later
                        # statements don't cascade "undefined name".
                        self._top_defined.add(stmt.name)
            else:
                self._infer_top_level_stmt(stmt, scope)

    def _infer_top_level_stmt(self, stmt: Node, scope: _Scope) -> None:
        if isinstance(stmt, Let):
            ty = self._infer_expr(stmt.expr, scope)
            if ty in ("void", "unit"):
                raise CheckError(
                    f"{ty} value used as an initializer",
                    stmt.line,
                    stmt.column,
                    self.filename,
                )
            self._set_top_type(stmt.name, ty, stmt)
            self._top_defined.add(stmt.name)
        else:
            self._infer_stmt(stmt, scope, None)

    def _infer_block(self, block: Block, scope: _Scope, fn: str | None) -> None:
        scope.push()
        try:
            for stmt in block.statements:
                self._infer_stmt(stmt, scope, fn)
        finally:
            scope.pop()

    def _infer_stmt(self, stmt: Node, scope: _Scope, fn: str | None) -> None:
        if isinstance(stmt, ExprStmt):
            self._infer_expr(stmt.expr, scope)
        elif isinstance(stmt, Let):
            ty = self._infer_expr(stmt.expr, scope)
            if ty in ("void", "unit"):
                raise CheckError(
                    f"{ty} value used as an initializer",
                    stmt.line,
                    stmt.column,
                    self.filename,
                )
            scope.define(stmt.name, ty, stmt.mutable, stmt, self.filename)
        elif isinstance(stmt, Assign):
            if not isinstance(stmt.target, Name):
                raise CheckError(
                    "assignment target must be a plain name",
                    stmt.line,
                    stmt.column,
                    self.filename,
                )
            found = self._lookup(stmt.target.name, scope)
            if found is None:
                raise CheckError(
                    f"undefined name '{stmt.target.name}'",
                    stmt.line,
                    stmt.column,
                    self.filename,
                )
            _ty, mutable = found
            if not mutable:
                raise CheckError(
                    f"cannot assign to immutable binding '{stmt.target.name}'",
                    stmt.line,
                    stmt.column,
                    self.filename,
                )
            value_ty = self._infer_expr(stmt.expr, scope)
            if value_ty in ("void", "unit"):
                raise CheckError(
                    f"{value_ty} value used in an assignment",
                    stmt.line,
                    stmt.column,
                    self.filename,
                )
            if _ty is not None and value_ty is not None and _ty != value_ty:
                raise CheckError(
                    f"cannot assign {value_ty} to '{stmt.target.name}' of type {_ty}",
                    stmt.line,
                    stmt.column,
                    self.filename,
                )
        elif isinstance(stmt, Return):
            if fn is None:
                raise CheckError(
                    "return outside of a function",
                    stmt.line,
                    stmt.column,
                    self.filename,
                )
            if stmt.expr is not None:
                ty = self._infer_expr(stmt.expr, scope)
                if ty in ("void", "unit"):
                    raise CheckError(
                        f"{ty} value used as a return value",
                        stmt.line,
                        stmt.column,
                        self.filename,
                    )
                if ty is not None:
                    self._unify_ret(fn, ty, stmt)
        elif isinstance(stmt, If):
            self._infer_condition(stmt.cond, scope)
            self._infer_block(stmt.then_branch, scope, fn)
            if isinstance(stmt.else_branch, If):
                self._infer_stmt(stmt.else_branch, scope, fn)
            elif isinstance(stmt.else_branch, Block):
                self._infer_block(stmt.else_branch, scope, fn)
        elif isinstance(stmt, While):
            self._infer_condition(stmt.cond, scope)
            self._infer_block(stmt.body, scope, fn)
        elif isinstance(stmt, For):
            self._infer_for(stmt, scope, fn)
        elif isinstance(stmt, (Break, Continue)):
            pass
        elif isinstance(stmt, Block):
            self._infer_block(stmt, scope, fn)
        elif isinstance(stmt, FnStmt):
            raise CheckError(
                "nested functions are not supported; define functions at the top level",
                stmt.line,
                stmt.column,
                self.filename,
            )
        elif isinstance(stmt, Import):
            raise CheckError(
                "imports are not supported by the C backend yet",
                stmt.line,
                stmt.column,
                self.filename,
            )
        else:
            raise CheckError(
                f"unsupported statement {type(stmt).__name__}",
                stmt.line,
                stmt.column,
                self.filename,
            )

    def _infer_condition(self, cond: Node, scope: _Scope) -> None:
        ty = self._infer_expr(cond, scope)
        if ty is None:
            return
        if ty != "bool":
            raise CheckError(
                f"condition must be bool, got {ty}",
                cond.line,
                cond.column,
                self.filename,
            )

    def _infer_for(self, stmt: For, scope: _Scope, fn: str | None) -> None:
        iterable = stmt.iterable
        if not (
            isinstance(iterable, Call)
            and isinstance(iterable.callee, Name)
            and iterable.callee.name == "range"
            and self._lookup("range", scope) is None
        ):
            raise CheckError(
                "for loops only support range() in v1",
                stmt.line,
                stmt.column,
                self.filename,
            )
        if len(iterable.args) not in (1, 2):
            raise CheckError(
                f"range() expected 1 or 2 arguments, got {len(iterable.args)}",
                stmt.line,
                stmt.column,
                self.filename,
            )
        for arg in iterable.args:
            ty = self._infer_expr(arg, scope)
            if ty is not None and ty != "i64":
                raise CheckError(
                    f"range() arguments must be int, got {ty}",
                    arg.line,
                    arg.column,
                    self.filename,
                )
        scope.push()
        try:
            scope.define(stmt.name, "i64", False, stmt, self.filename)
            self._infer_block(stmt.body, scope, fn)
        finally:
            scope.pop()

    def _lookup(
        self, name: str, scope: _Scope
    ) -> tuple[str | None, bool] | None:
        found = scope.lookup(name)
        if found is not None:
            return found
        if name in self.top_types and name in self._top_defined:
            return (self.top_types[name], self.top_mutable[name])
        return None

    def _constrain_name(
        self, node: Node, ty: str, scope: _Scope
    ) -> None:
        """Constrain an unknown Name binding to a type (no-op if known)."""
        if not isinstance(node, Name):
            return
        if self._current_fn is not None and node.name in self.fns[self._current_fn].params:
            key = (self._current_fn, node.name)
            old = self.param_types[key]
            if old is None:
                self.param_types[key] = ty
                self._changed = True
            elif old != ty:
                raise CheckError(
                    f"name '{node.name}' is used as both {old} and {ty}",
                    node.line,
                    node.column,
                    self.filename,
                )
            return
        if scope.lookup(node.name) is not None:
            scope.set_type(node.name, ty, node, self.filename)
            return
        if node.name in self.top_types and node.name in self._top_defined:
            old = self.top_types[node.name]
            if old is None:
                self.top_types[node.name] = ty
                self._changed = True
            elif old != ty:
                raise CheckError(
                    f"name '{node.name}' is used as both {old} and {ty}",
                    node.line,
                    node.column,
                    self.filename,
                )

    def _set_top_type(self, name: str, ty: str | None, node: Node) -> None:
        if ty is None:
            return
        old = self.top_types[name]
        if old is None:
            self.top_types[name] = ty
            self._changed = True
        elif old != ty:
            raise CheckError(
                f"name '{name}' is used as both {old} and {ty}",
                node.line,
                node.column,
                self.filename,
            )

    def _unify_ret(self, fn: str, ty: str, node: Node) -> None:
        old = self.ret_types[fn]
        if old is None:
            self.ret_types[fn] = ty
            self._changed = True
        elif old != ty:
            raise CheckError(
                f"function '{fn}' returns both {old} and {ty}",
                node.line,
                node.column,
                self.filename,
            )

    def _infer_expr(self, node: Node, scope: _Scope) -> str | None:
        if isinstance(node, IntLit):
            if node.value > INT64_MAX:
                raise CheckError(
                    f"integer literal {node.value} is out of int64 range",
                    node.line,
                    node.column,
                    self.filename,
                )
            return "i64"
        if isinstance(node, FloatLit):
            return "f64"
        if isinstance(node, StrLit):
            return "str"
        if isinstance(node, BoolLit):
            return "bool"
        if isinstance(node, UnitLit):
            raise CheckError(
                "unit values are not supported",
                node.line,
                node.column,
                self.filename,
            )
        if isinstance(node, Name):
            if node.name in self.fns and self._lookup(node.name, scope) is None:
                raise CheckError(
                    f"function '{node.name}' used as a value",
                    node.line,
                    node.column,
                    self.filename,
                )
            found = self._lookup(node.name, scope)
            if found is None:
                raise CheckError(
                    f"undefined name '{node.name}'",
                    node.line,
                    node.column,
                    self.filename,
                )
            return found[0]
        if isinstance(node, Unary):
            if node.op == "-":
                if isinstance(node.expr, IntLit):
                    if node.expr.value > 2**63:
                        raise CheckError(
                            f"integer literal -{node.expr.value} is out of int64 range",
                            node.line,
                            node.column,
                            self.filename,
                        )
                    return "i64"
                ty = self._infer_expr(node.expr, scope)
                if ty is None:
                    return None
                if ty not in ("i64", "f64"):
                    raise CheckError(
                        f"unary '-' expects int or float, got {ty}",
                        node.line,
                        node.column,
                        self.filename,
                    )
                return ty
            if node.op == "not":
                self._constrain_name(node.expr, "bool", scope)
                ty = self._infer_expr(node.expr, scope)
                if ty is None:
                    return "bool"
                if ty != "bool":
                    raise CheckError(
                        f"'not' expects bool, got {ty}",
                        node.line,
                        node.column,
                        self.filename,
                    )
                return "bool"
            raise CheckError(
                f"unsupported unary operator '{node.op}'",
                node.line,
                node.column,
                self.filename,
            )
        if isinstance(node, Binary):
            return self._infer_binary(node, scope)
        if isinstance(node, Call):
            return self._infer_call(node, scope)
        if isinstance(node, (ListLit, MapLit, FnExpr, OkLit, ErrLit, TryOp, Index, Member)):
            raise CheckError(
                f"{type(node).__name__} is not supported by the C backend yet",
                node.line,
                node.column,
                self.filename,
            )
        raise CheckError(
            f"unsupported expression {type(node).__name__}",
            node.line,
            node.column,
            self.filename,
        )

    def _infer_binary(self, node: Binary, scope: _Scope) -> str | None:
        if node.op in ("and", "or"):
            self._constrain_name(node.left, "bool", scope)
            self._constrain_name(node.right, "bool", scope)
            left = self._infer_expr(node.left, scope)
            right = self._infer_expr(node.right, scope)
            for ty, side in ((left, node.left), (right, node.right)):
                if ty is not None and ty != "bool":
                    raise CheckError(
                        f"'{node.op}' expects bool, got {ty}",
                        side.line,
                        side.column,
                        self.filename,
                    )
            return "bool"
        left = self._infer_expr(node.left, scope)
        right = self._infer_expr(node.right, scope)
        if left == "void" or right == "void":
            raise CheckError(
                "void value used in an expression",
                node.line,
                node.column,
                self.filename,
            )
        if left is None and right is not None:
            self._constrain_name(node.left, right, scope)
            left = right
        elif right is None and left is not None:
            self._constrain_name(node.right, left, scope)
            right = left
        if left is None or right is None:
            return None
        if left != right:
            raise CheckError(
                f"cannot apply '{node.op}' to {left} and {right}",
                node.line,
                node.column,
                self.filename,
            )
        if node.op in ("==", "!="):
            if left == "unit":
                raise CheckError(
                    "cannot compare unit values",
                    node.line,
                    node.column,
                    self.filename,
                )
            return "bool"
        if node.op in ("<", "<=", ">", ">="):
            if left == "str":
                raise CheckError(
                    "string ordering comparisons are not supported",
                    node.line,
                    node.column,
                    self.filename,
                )
            if left not in ("i64", "f64"):
                raise CheckError(
                    f"cannot apply '{node.op}' to {left}",
                    node.line,
                    node.column,
                    self.filename,
                )
            return "bool"
        if node.op == "+":
            if left == "str":
                raise CheckError(
                    "string concatenation is not supported (no allocator)",
                    node.line,
                    node.column,
                    self.filename,
                )
            if left not in ("i64", "f64"):
                raise CheckError(
                    f"cannot apply '+' to {left}",
                    node.line,
                    node.column,
                    self.filename,
                )
            return left
        if node.op in ("-", "*"):
            if left not in ("i64", "f64"):
                raise CheckError(
                    f"cannot apply '{node.op}' to {left}",
                    node.line,
                    node.column,
                    self.filename,
                )
            return left
        if node.op == "/":
            if left not in ("i64", "f64"):
                raise CheckError(
                    f"cannot apply '/' to {left}",
                    node.line,
                    node.column,
                    self.filename,
                )
            return left
        if node.op == "%":
            if left == "f64":
                raise CheckError(
                    "float '%' is not supported (no libm in freestanding C)",
                    node.line,
                    node.column,
                    self.filename,
                )
            if left != "i64":
                raise CheckError(
                    f"cannot apply '%' to {left}",
                    node.line,
                    node.column,
                    self.filename,
                )
            return "i64"
        raise CheckError(
            f"unsupported operator '{node.op}'",
            node.line,
            node.column,
            self.filename,
        )

    def _infer_call(self, node: Call, scope: _Scope) -> str | None:
        if not isinstance(node.callee, Name):
            raise CheckError(
                "calling a value is not supported; call a named function",
                node.line,
                node.column,
                self.filename,
            )
        name = node.callee.name
        if self._lookup(name, scope) is not None:
            raise CheckError(
                f"calling a value ('{name}') is not supported",
                node.line,
                node.column,
                self.filename,
            )
        if name == "print":
            for arg in node.args:
                ty = self._infer_expr(arg, scope)
                if ty is not None and ty not in ("i64", "f64", "bool", "str"):
                    raise CheckError(
                        f"print argument must be a scalar, got {ty}",
                        arg.line,
                        arg.column,
                        self.filename,
                    )
            return "unit"
        if name == "range":
            raise CheckError(
                "range() is only supported as a for-loop iterable",
                node.line,
                node.column,
                self.filename,
            )
        if name in _BUILTINS:
            raise CheckError(
                f"builtin '{name}' is not supported by the C backend yet",
                node.line,
                node.column,
                self.filename,
            )
        if name not in self.fns:
            raise CheckError(
                f"undefined function '{name}'",
                node.line,
                node.column,
                self.filename,
            )
        stmt = self.fns[name]
        if len(node.args) != len(stmt.params):
            raise CheckError(
                f"'{name}' takes {len(stmt.params)} argument(s), got {len(node.args)}",
                node.line,
                node.column,
                self.filename,
            )
        for arg, param in zip(node.args, stmt.params):
            ty = self._infer_expr(arg, scope)
            if ty is None:
                continue
            if ty in ("void", "unit"):
                raise CheckError(
                    f"{ty} value used as an argument",
                    arg.line,
                    arg.column,
                    self.filename,
                )
            key = (name, param)
            old = self.param_types[key]
            if old is None:
                self.param_types[key] = ty
                self._changed = True
            elif old != ty:
                raise CheckError(
                    f"parameter '{param}' of '{name}' is used as both {old} and {ty}",
                    arg.line,
                    arg.column,
                    self.filename,
                )
        return self.ret_types[name]



def check_source(source: str, filename: str = "<input>") -> CheckResult:
    """Check Skynet source. Never raises for bad input: parse errors and
    inference errors are returned as issues."""
    try:
        program = parse_source(source, filename)
    except SkynetError as err:
        return CheckResult([CheckIssue.from_error(err, filename)])
    try:
        checker = TypeChecker(program, filename, collect=True)
    except CheckError as err:
        # A broken top-level table (duplicate definitions) is fatal to
        # the check itself; report it as the single issue.
        return CheckResult([CheckIssue.from_error(err, filename)])
    return CheckResult(checker.check())


def check_file(path: str | Path) -> CheckResult:
    """Check a file on disk. Raises OSError when it cannot be read."""
    path = Path(path)
    return check_source(path.read_text(encoding="utf-8"), str(path))


def main(argv: list[str] | None = None) -> int:
    """`python -m skynet check <file.sky>...`.

    Prints one `error: <message> at <file>:<line>:<column>` line per
    issue (to stderr) and exits 1 when any file has issues, 0 when all
    are clean. Silent on success.
    """
    if argv is None:
        args = sys.argv[1:]
    else:
        args = list(argv)
    files = [a for a in args if not a.startswith("-")]
    if not files or len(files) != len(args):
        sys.stderr.write("usage: python -m skynet check <file.sky>...\n")
        return 2
    found = 0
    for f in files:
        path = Path(f)
        if not path.is_file():
            sys.stderr.write(f"error: file not found: {f}\n")
            return 2
        try:
            result = check_file(path)
        except OSError as err:
            sys.stderr.write(f"error: cannot read {f}: {err}\n")
            return 2
        for issue in result.issues:
            sys.stderr.write(issue.format() + "\n")
        found += len(result.issues)
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
