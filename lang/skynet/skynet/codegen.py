"""Freestanding C backend for Skynet v0.1 (codegen v1).

Compiles the scalar core of Skynet to freestanding C11 for the CIOS kernel:
the planned path from SPEC.md is bytecode VM (done, ``vm.c``), then this C
codegen, then a self-hosted compiler.

Usage::

    from skynet.codegen import generate
    c_source = generate(open("hello.sky").read())

The emitted C includes only the freestanding headers <stdint.h>, <stddef.h>
and <stdbool.h>, and calls no libc function. Printing goes through runtime
hooks the host provides (``sky_print_i64``, ``sky_print_f64``,
``sky_print_str``, ``sky_print_bool``, ``sky_print_space``,
``sky_print_newline``); the CIOS kernel wires them to serial output, and the
tests define them with printf. The entry point is ``void sky_main(void)``;
user functions become ``static`` ``sky_fn_*`` functions. Top-level ``let``
bindings become file-scope statics so functions can read them, with their
initializers emitted as assignments in ``sky_main`` in source order.

Types are inferred (parameters from call sites and uses, returns from
``return`` statements, locals from initializers); anything that cannot be
given one consistent scalar type is rejected. The inference follows the
interpreter: arithmetic needs matching operand types (no int/float mixing),
``and``/``or``/``not`` and conditions need bools, ``==`` needs matching
types, and assignments keep the variable's type.

Supported in v1 (anything else raises CodegenError with the location):

- scalar values: int (int64_t), float (double), bool, string literals
  (``const char *``, print and ``==``/``!=`` only)
- ``let`` / ``let mut``, assignment (same type only), ``return``
- ``if`` / ``else if`` / ``else``, ``while``, ``for`` over ``range()``
  (1 or 2 int args)
- ``break`` / ``continue``, top-level functions (including recursion)
- arithmetic ``+ - * / %`` on matching types, comparisons, ``and`` / ``or``
  / ``not`` on bools
- ``print(...)`` as a statement (any number of scalar args)

Known v1 differences from the interpreter (all documented here):

- lists, maps, closures, ``Result`` (``Ok``/``Err``/``?``), indexing,
  member access and imports are unsupported and raise CodegenError
- string concatenation, float ``%``, string ordering comparisons, and the
  ``str``/``int``/``float``/``len``/... builtins are unsupported
- functions must be defined at the top level; a function whose returns
  disagree in type, or a parameter used at two types, is rejected
- division or modulo by zero traps on the host (SIGFPE) instead of
  raising a Skynet error, and float overflow produces inf/nan instead of
  raising; signed overflow is unchecked (portable programs stay inside
  int64 range, per SPEC.md)
- a top-level binding read by a function before its initializer has run
  reads zero instead of raising (C static zero-initialization)
- forward references to functions compile (C allows them); the
  interpreter would fail only if the call executed before the definition
"""

from __future__ import annotations

import dataclasses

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

__all__ = ["CodegenError", "generate"]


class CodegenError(SkynetError):
    """The program uses something the C backend cannot lower yet."""


# Types: "i64", "f64", "bool", "str", "unit", "void" (fn return only).
_C_TYPE = {"i64": "int64_t", "f64": "double", "bool": "bool", "str": "const char *"}

_C_KEYWORDS = {
    "auto", "break", "case", "char", "const", "continue", "default", "do",
    "double", "else", "enum", "extern", "float", "for", "goto", "if",
    "inline", "int", "long", "register", "restrict", "return", "short",
    "signed", "sizeof", "static", "struct", "switch", "typedef", "union",
    "unsigned", "void", "volatile", "while", "_Alignas", "_Alignof",
    "_Atomic", "_Bool", "_Generic", "_Noreturn", "_Static_assert",
    "_Thread_local",
}

_INT64_MIN = -(2**63)
_INT64_MAX = 2**63 - 1

# Builtins the interpreter provides. Only print and range are supported here.
_BUILTINS = {
    "print", "range", "str", "int", "float", "len", "push", "pop",
    "keys", "has", "get", "typeof", "is_ok", "is_err", "unwrap",
    "unwrap_err", "assert",
}

_STR_EQ = [
    "/* strcmp is libc, so string equality is a small local helper. */",
    "static bool sky_str_eq(const char *a, const char *b) {",
    "    while (*a != '\\0' && *a == *b) {",
    "        a++;",
    "        b++;",
    "    }",
    "    return *a == *b;",
    "}",
]

_STR_CMP = [
    "/* Lexicographic string comparison (see sky_str_eq). */",
    "static int sky_str_cmp(const char *a, const char *b) {",
    "    while (*a != '\\0' && *a == *b) {",
    "        a++;",
    "        b++;",
    "    }",
    "    return (int)(unsigned char)*a - (int)(unsigned char)*b;",
    "}",
]


def _c_name(name: str) -> str:
    """A Skynet name as a C identifier (C keywords get a prefix)."""
    return f"sky_{name}" if name in _C_KEYWORDS else name


def _c_str(value: str) -> str:
    """A Skynet string as a C string literal."""
    out = ['"']
    for ch in value:
        if ch == '"':
            out.append('\\"')
        elif ch == "\\":
            out.append("\\\\")
        elif ch == "\n":
            out.append("\\n")
        elif ch == "\r":
            out.append("\\r")
        elif ch == "\t":
            out.append("\\t")
        elif ord(ch) < 0x20:
            out.append(f"\\{ord(ch):03o}")
        else:
            out.append(ch)
    out.append('"')
    return "".join(out)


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
            raise CodegenError(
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
                    raise CodegenError(
                        f"name '{name}' is used as both {old_ty} and {ty}",
                        node.line,
                        node.column,
                        filename,
                    )
                return False
        return False


class _CodeGenerator:
    def __init__(self, program: Program, filename: str) -> None:
        self.program = program
        self.filename = filename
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
        self._str_eq_used = False
        self._str_cmp_used = False
        self._out: list[str] = []
        self._indent = 0
        self._scope = _Scope()
        self._loop_depth = 0
        self._current_fn: str | None = None
        self._collect_top_level()

    # ---------- collection ----------

    def _collect_top_level(self) -> None:
        for stmt in self.program.statements:
            if isinstance(stmt, FnStmt):
                if stmt.name in self.fns:
                    raise CodegenError(
                        f"function '{stmt.name}' is already defined",
                        stmt.line,
                        stmt.column,
                        self.filename,
                    )
                if stmt.name in self.top_types:
                    raise CodegenError(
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
                    raise CodegenError(
                        f"name '{stmt.name}' is already defined in this scope",
                        stmt.line,
                        stmt.column,
                        self.filename,
                    )
                if stmt.name in self.fns:
                    raise CodegenError(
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
            if isinstance(stmt, Let):
                ty = self._infer_expr(stmt.expr, scope)
                if ty in ("void", "unit"):
                    raise CodegenError(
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
                raise CodegenError(
                    f"{ty} value used as an initializer",
                    stmt.line,
                    stmt.column,
                    self.filename,
                )
            scope.define(stmt.name, ty, stmt.mutable, stmt, self.filename)
        elif isinstance(stmt, Assign):
            if not isinstance(stmt.target, Name):
                raise CodegenError(
                    "assignment target must be a plain name",
                    stmt.line,
                    stmt.column,
                    self.filename,
                )
            found = self._lookup(stmt.target.name, scope)
            if found is None:
                raise CodegenError(
                    f"undefined name '{stmt.target.name}'",
                    stmt.line,
                    stmt.column,
                    self.filename,
                )
            _ty, mutable = found
            if not mutable:
                raise CodegenError(
                    f"cannot assign to immutable binding '{stmt.target.name}'",
                    stmt.line,
                    stmt.column,
                    self.filename,
                )
            value_ty = self._infer_expr(stmt.expr, scope)
            if value_ty in ("void", "unit"):
                raise CodegenError(
                    f"{value_ty} value used in an assignment",
                    stmt.line,
                    stmt.column,
                    self.filename,
                )
            if _ty is not None and value_ty is not None and _ty != value_ty:
                raise CodegenError(
                    f"cannot assign {value_ty} to '{stmt.target.name}' of type {_ty}",
                    stmt.line,
                    stmt.column,
                    self.filename,
                )
        elif isinstance(stmt, Return):
            if fn is None:
                raise CodegenError(
                    "return outside of a function",
                    stmt.line,
                    stmt.column,
                    self.filename,
                )
            if stmt.expr is not None:
                ty = self._infer_expr(stmt.expr, scope)
                if ty in ("void", "unit"):
                    raise CodegenError(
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
            raise CodegenError(
                "nested functions are not supported; define functions at the top level",
                stmt.line,
                stmt.column,
                self.filename,
            )
        elif isinstance(stmt, Import):
            raise CodegenError(
                "imports are not supported by the C backend yet",
                stmt.line,
                stmt.column,
                self.filename,
            )
        else:
            raise CodegenError(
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
            raise CodegenError(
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
            raise CodegenError(
                "for loops only support range() in v1",
                stmt.line,
                stmt.column,
                self.filename,
            )
        if len(iterable.args) not in (1, 2):
            raise CodegenError(
                f"range() expected 1 or 2 arguments, got {len(iterable.args)}",
                stmt.line,
                stmt.column,
                self.filename,
            )
        for arg in iterable.args:
            ty = self._infer_expr(arg, scope)
            if ty is not None and ty != "i64":
                raise CodegenError(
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
                raise CodegenError(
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
                raise CodegenError(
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
            raise CodegenError(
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
            raise CodegenError(
                f"function '{fn}' returns both {old} and {ty}",
                node.line,
                node.column,
                self.filename,
            )

    def _infer_expr(self, node: Node, scope: _Scope) -> str | None:
        if isinstance(node, IntLit):
            if node.value > _INT64_MAX:
                raise CodegenError(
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
            raise CodegenError(
                "unit values are not supported",
                node.line,
                node.column,
                self.filename,
            )
        if isinstance(node, Name):
            if node.name in self.fns and self._lookup(node.name, scope) is None:
                raise CodegenError(
                    f"function '{node.name}' used as a value",
                    node.line,
                    node.column,
                    self.filename,
                )
            found = self._lookup(node.name, scope)
            if found is None:
                raise CodegenError(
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
                        raise CodegenError(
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
                    raise CodegenError(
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
                    raise CodegenError(
                        f"'not' expects bool, got {ty}",
                        node.line,
                        node.column,
                        self.filename,
                    )
                return "bool"
            raise CodegenError(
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
            raise CodegenError(
                f"{type(node).__name__} is not supported by the C backend yet",
                node.line,
                node.column,
                self.filename,
            )
        raise CodegenError(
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
                    raise CodegenError(
                        f"'{node.op}' expects bool, got {ty}",
                        side.line,
                        side.column,
                        self.filename,
                    )
            return "bool"
        left = self._infer_expr(node.left, scope)
        right = self._infer_expr(node.right, scope)
        if left == "void" or right == "void":
            raise CodegenError(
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
            raise CodegenError(
                f"cannot apply '{node.op}' to {left} and {right}",
                node.line,
                node.column,
                self.filename,
            )
        if node.op in ("==", "!="):
            if left == "unit":
                raise CodegenError(
                    "cannot compare unit values",
                    node.line,
                    node.column,
                    self.filename,
                )
            return "bool"
        if node.op in ("<", "<=", ">", ">="):
            if left == "str":
                raise CodegenError(
                    "string ordering comparisons are not supported",
                    node.line,
                    node.column,
                    self.filename,
                )
            if left not in ("i64", "f64"):
                raise CodegenError(
                    f"cannot apply '{node.op}' to {left}",
                    node.line,
                    node.column,
                    self.filename,
                )
            return "bool"
        if node.op == "+":
            if left == "str":
                raise CodegenError(
                    "string concatenation is not supported (no allocator)",
                    node.line,
                    node.column,
                    self.filename,
                )
            if left not in ("i64", "f64"):
                raise CodegenError(
                    f"cannot apply '+' to {left}",
                    node.line,
                    node.column,
                    self.filename,
                )
            return left
        if node.op in ("-", "*"):
            if left not in ("i64", "f64"):
                raise CodegenError(
                    f"cannot apply '{node.op}' to {left}",
                    node.line,
                    node.column,
                    self.filename,
                )
            return left
        if node.op == "/":
            if left not in ("i64", "f64"):
                raise CodegenError(
                    f"cannot apply '/' to {left}",
                    node.line,
                    node.column,
                    self.filename,
                )
            return left
        if node.op == "%":
            if left == "f64":
                raise CodegenError(
                    "float '%' is not supported (no libm in freestanding C)",
                    node.line,
                    node.column,
                    self.filename,
                )
            if left != "i64":
                raise CodegenError(
                    f"cannot apply '%' to {left}",
                    node.line,
                    node.column,
                    self.filename,
                )
            return "i64"
        raise CodegenError(
            f"unsupported operator '{node.op}'",
            node.line,
            node.column,
            self.filename,
        )

    def _infer_call(self, node: Call, scope: _Scope) -> str | None:
        if not isinstance(node.callee, Name):
            raise CodegenError(
                "calling a value is not supported; call a named function",
                node.line,
                node.column,
                self.filename,
            )
        name = node.callee.name
        if self._lookup(name, scope) is not None:
            raise CodegenError(
                f"calling a value ('{name}') is not supported",
                node.line,
                node.column,
                self.filename,
            )
        if name == "print":
            for arg in node.args:
                ty = self._infer_expr(arg, scope)
                if ty is not None and ty not in ("i64", "f64", "bool", "str"):
                    raise CodegenError(
                        f"print argument must be a scalar, got {ty}",
                        arg.line,
                        arg.column,
                        self.filename,
                    )
            return "unit"
        if name == "range":
            raise CodegenError(
                "range() is only supported as a for-loop iterable",
                node.line,
                node.column,
                self.filename,
            )
        if name in _BUILTINS:
            raise CodegenError(
                f"builtin '{name}' is not supported by the C backend yet",
                node.line,
                node.column,
                self.filename,
            )
        if name not in self.fns:
            raise CodegenError(
                f"undefined function '{name}'",
                node.line,
                node.column,
                self.filename,
            )
        stmt = self.fns[name]
        if len(node.args) != len(stmt.params):
            raise CodegenError(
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
                raise CodegenError(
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
                raise CodegenError(
                    f"parameter '{param}' of '{name}' is used as both {old} and {ty}",
                    arg.line,
                    arg.column,
                    self.filename,
                )
        return self.ret_types[name]

    # ---------- emission ----------

    def generate(self) -> str:
        self._infer()
        self._top_defined = set(self.top_types)
        fn_chunks: list[list[str]] = []
        for name in self.fn_order:
            fn_chunks.append(self._emit_fn(name))
        main_lines = self._emit_top_level()
        out: list[str] = [
            "/* Generated by the Skynet C backend (lang/skynet/skynet/codegen.py).",
            " * Freestanding C11: only <stdint.h>, <stddef.h>, <stdbool.h>. No libc.",
            " * Runtime hooks (provided by the host): sky_print_i64, sky_print_f64,",
            " * sky_print_str, sky_print_bool, sky_print_space, sky_print_newline.",
            " * Entry point: void sky_main(void). */",
            "#include <stdint.h>",
            "#include <stddef.h>",
            "#include <stdbool.h>",
            "",
            "extern void sky_print_i64(int64_t value);",
            "extern void sky_print_f64(double value);",
            "extern void sky_print_str(const char *value);",
            "extern void sky_print_bool(bool value);",
            "extern void sky_print_space(void);",
            "extern void sky_print_newline(void);",
        ]
        if self._str_eq_used:
            out.append("")
            out.extend(_STR_EQ)
        if self._str_cmp_used:
            out.append("")
            out.extend(_STR_CMP)
        if self.top_lets:
            out.append("")
            for let in self.top_lets:
                ty = self.top_types[let.name]
                assert ty is not None
                out.append(f"static {_C_TYPE[ty]} {_c_name(let.name)};")
        if self.fn_order:
            out.append("")
            for name in self.fn_order:
                out.append(self._fn_prototype(name) + ";")
        for chunk in fn_chunks:
            out.append("")
            out.extend(chunk)
        out.append("")
        out.append("void sky_main(void) {")
        out.extend(main_lines)
        out.append("}")
        out.append("")
        return "\n".join(out)

    def _fn_prototype(self, name: str) -> str:
        stmt = self.fns[name]
        ret = self.ret_types[name]
        assert ret is not None
        ret_c = "void" if ret == "void" else _C_TYPE[ret]
        params = []
        for param in stmt.params:
            ty = self.param_types[(name, param)]
            assert ty is not None
            params.append(f"{_C_TYPE[ty]} {_c_name(param)}")
        params_c = ", ".join(params) if params else "void"
        return f"static {ret_c} sky_fn_{_c_name(name)}({params_c})"

    def _line(self, text: str) -> None:
        self._out.append("    " * self._indent + text)

    def _emit_fn(self, name: str) -> list[str]:
        stmt = self.fns[name]
        saved = (self._out, self._indent, self._scope, self._loop_depth, self._current_fn)
        self._out = []
        self._indent = 0
        self._scope = _Scope()
        self._loop_depth = 0
        self._current_fn = name
        for param in stmt.params:
            ty = self.param_types[(name, param)]
            assert ty is not None
            self._scope.define(param, ty, False, stmt, self.filename)
        try:
            self._line(self._fn_prototype(name) + " {")
            self._indent += 1
            for sub in stmt.body.statements:
                self._emit_stmt(sub)
            self._indent -= 1
            self._line("}")
            return self._out
        finally:
            (self._out, self._indent, self._scope, self._loop_depth, self._current_fn) = saved

    def _emit_top_level(self) -> list[str]:
        saved = (self._out, self._indent, self._scope, self._loop_depth, self._current_fn)
        self._out = []
        self._indent = 1
        self._scope = _Scope()
        self._loop_depth = 0
        self._current_fn = None
        try:
            for stmt in self.program.statements:
                if isinstance(stmt, FnStmt):
                    continue
                if isinstance(stmt, Let):
                    ty = self.top_types[stmt.name]
                    assert ty is not None
                    expr = self._emit_expr(stmt.expr)
                    self._line(f"{_c_name(stmt.name)} = {expr};")
                else:
                    self._emit_stmt(stmt)
            return self._out
        finally:
            (self._out, self._indent, self._scope, self._loop_depth, self._current_fn) = saved

    def _emit_block(self, block: Block) -> None:
        self._scope.push()
        try:
            for stmt in block.statements:
                self._emit_stmt(stmt)
        finally:
            self._scope.pop()

    def _emit_stmt(self, stmt: Node) -> None:
        if isinstance(stmt, ExprStmt):
            expr = stmt.expr
            if (
                isinstance(expr, Call)
                and isinstance(expr.callee, Name)
                and expr.callee.name == "print"
                and self._lookup("print", self._scope) is None
            ):
                self._emit_print(expr)
                return
            self._line(f"{self._emit_expr(expr)};")
        elif isinstance(stmt, Let):
            ty = self._infer_expr(stmt.expr, self._scope)
            assert ty is not None and ty != "void"
            self._scope.define(stmt.name, ty, stmt.mutable, stmt, self.filename)
            expr = self._emit_expr(stmt.expr)
            self._line(f"{_C_TYPE[ty]} {_c_name(stmt.name)} = {expr};")
        elif isinstance(stmt, Assign):
            assert isinstance(stmt.target, Name)
            expr = self._emit_expr(stmt.expr)
            self._line(f"{_c_name(stmt.target.name)} = {expr};")
        elif isinstance(stmt, Return):
            if stmt.expr is None:
                self._line("return;")
            else:
                self._line(f"return {self._emit_expr(stmt.expr)};")
        elif isinstance(stmt, If):
            self._emit_if(stmt)
        elif isinstance(stmt, While):
            cond = self._emit_expr(stmt.cond)
            self._line(f"while ({cond}) {{")
            self._indent += 1
            self._loop_depth += 1
            try:
                self._emit_block(stmt.body)
            finally:
                self._loop_depth -= 1
            self._indent -= 1
            self._line("}")
        elif isinstance(stmt, For):
            self._emit_for(stmt)
        elif isinstance(stmt, Break):
            if self._loop_depth == 0:
                raise CodegenError(
                    "break outside of a loop",
                    stmt.line,
                    stmt.column,
                    self.filename,
                )
            self._line("break;")
        elif isinstance(stmt, Continue):
            if self._loop_depth == 0:
                raise CodegenError(
                    "continue outside of a loop",
                    stmt.line,
                    stmt.column,
                    self.filename,
                )
            self._line("continue;")
        elif isinstance(stmt, Block):
            self._line("{")
            self._indent += 1
            self._emit_block(stmt)
            self._indent -= 1
            self._line("}")
        else:
            raise CodegenError(
                f"unsupported statement {type(stmt).__name__}",
                stmt.line,
                stmt.column,
                self.filename,
            )

    def _emit_if(self, stmt: If) -> None:
        cond = self._emit_expr(stmt.cond)
        self._line(f"if ({cond}) {{")
        self._indent += 1
        self._emit_block(stmt.then_branch)
        self._indent -= 1
        if stmt.else_branch is None:
            self._line("}")
        elif isinstance(stmt.else_branch, If):
            other = stmt.else_branch
            cond2 = self._emit_expr(other.cond)
            self._line(f"}} else if ({cond2}) {{")
            self._indent += 1
            self._emit_block(other.then_branch)
            self._indent -= 1
            self._emit_else_tail(other.else_branch)
        else:
            self._line("} else {")
            self._indent += 1
            self._emit_block(stmt.else_branch)
            self._indent -= 1
            self._line("}")

    def _emit_else_tail(self, node: Node | None) -> None:
        if node is None:
            self._line("}")
        elif isinstance(node, If):
            cond = self._emit_expr(node.cond)
            self._line(f"}} else if ({cond}) {{")
            self._indent += 1
            self._emit_block(node.then_branch)
            self._indent -= 1
            self._emit_else_tail(node.else_branch)
        elif isinstance(node, Block):
            self._line("} else {")
            self._indent += 1
            self._emit_block(node)
            self._indent -= 1
            self._line("}")
        else:
            raise CodegenError(
                f"unsupported else branch {type(node).__name__}",
                node.line,
                node.column,
                self.filename,
            )

    def _emit_for(self, stmt: For) -> None:
        iterable = stmt.iterable
        assert isinstance(iterable, Call) and isinstance(iterable.callee, Name)
        args = [self._emit_expr(arg) for arg in iterable.args]
        start = args[0] if len(args) == 2 else "0"
        stop = args[1] if len(args) == 2 else args[0]
        var = _c_name(stmt.name)
        self._line(f"for (int64_t {var} = {start}; {var} < {stop}; {var}++) {{")
        self._indent += 1
        self._loop_depth += 1
        self._scope.push()
        try:
            self._scope.define(stmt.name, "i64", False, stmt, self.filename)
            self._emit_block(stmt.body)
        finally:
            self._scope.pop()
            self._loop_depth -= 1
        self._indent -= 1
        self._line("}")

    def _emit_print(self, node: Call) -> None:
        for i, arg in enumerate(node.args):
            if i > 0:
                self._line("sky_print_space();")
            ty = self._infer_expr(arg, self._scope)
            assert ty in ("i64", "f64", "bool", "str")
            expr = self._emit_expr(arg)
            hook = {
                "i64": "sky_print_i64",
                "f64": "sky_print_f64",
                "bool": "sky_print_bool",
                "str": "sky_print_str",
            }[ty]
            self._line(f"{hook}({expr});")
        self._line("sky_print_newline();")

    def _emit_expr(self, node: Node) -> str:
        if isinstance(node, IntLit):
            if node.value > _INT64_MAX:
                raise CodegenError(
                    f"integer literal {node.value} is out of int64 range",
                    node.line,
                    node.column,
                    self.filename,
                )
            return f"{node.value}LL"
        if isinstance(node, FloatLit):
            return repr(node.value)
        if isinstance(node, StrLit):
            return _c_str(node.value)
        if isinstance(node, BoolLit):
            return "true" if node.value else "false"
        if isinstance(node, Name):
            return _c_name(node.name)
        if isinstance(node, Unary):
            if node.op == "-" and isinstance(node.expr, IntLit):
                if node.expr.value == 2**63:
                    return "(-9223372036854775807LL - 1LL)"
                return f"(-{self._emit_expr(node.expr)})"
            if node.op == "-":
                return f"(-{self._emit_expr(node.expr)})"
            if node.op == "not":
                return f"(!{self._emit_expr(node.expr)})"
            raise CodegenError(
                f"unsupported unary operator '{node.op}'",
                node.line,
                node.column,
                self.filename,
            )
        if isinstance(node, Binary):
            return self._emit_binary(node)
        if isinstance(node, Call):
            return self._emit_call(node)
        raise CodegenError(
            f"unsupported expression {type(node).__name__}",
            node.line,
            node.column,
            self.filename,
        )

    def _emit_binary(self, node: Binary) -> str:
        left_ty = self._infer_expr(node.left, self._scope)
        right_ty = self._infer_expr(node.right, self._scope)
        left = self._emit_expr(node.left)
        right = self._emit_expr(node.right)
        if node.op in ("and", "or"):
            op = "&&" if node.op == "and" else "||"
            return f"({left} {op} {right})"
        if node.op in ("==", "!=") and left_ty == "str":
            self._str_eq_used = True
            eq = f"sky_str_eq({left}, {right})"
            return eq if node.op == "==" else f"(!{eq})"
        if node.op in ("<", "<=", ">", ">=") and left_ty == "str":
            self._str_cmp_used = True
            return f"(sky_str_cmp({left}, {right}) {node.op} 0)"
        return f"({left} {node.op} {right})"

    def _emit_call(self, node: Call) -> str:
        assert isinstance(node.callee, Name)
        name = node.callee.name
        if name == "print":
            raise CodegenError(
                "print() is only supported as a statement",
                node.line,
                node.column,
                self.filename,
            )
        args = ", ".join(self._emit_expr(arg) for arg in node.args)
        return f"sky_fn_{_c_name(name)}({args})"


def generate(source: str, filename: str = "<input>") -> str:
    """Compile Skynet source to freestanding C11.

    Raises CodegenError (a SkynetError, with the source location) when the
    program uses something the v1 backend cannot lower.
    """
    program = parse_source(source, filename)
    return _CodeGenerator(program, filename).generate()
