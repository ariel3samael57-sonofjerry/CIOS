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

Type inference lives in ``skynet.checker`` (``TypeChecker``), shared with
`python -m skynet check`: types are inferred (parameters from call sites
and uses, returns from ``return`` statements, locals from initializers);
anything that cannot be given one consistent scalar type is rejected. The
inference follows the interpreter: arithmetic needs matching operand types
(no int/float mixing), ``and``/``or``/``not`` and conditions need bools,
``==`` needs matching types, and assignments keep the variable's type.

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
    FnStmt,
    For,
    If,
    IntLit,
    Let,
    Name,
    Node,
    Program,
    Return,
    StrLit,
    Unary,
    While,
)
from skynet.checker import INT64_MAX, CheckError, TypeChecker, _Scope
from skynet.parser import parse_source

__all__ = ["CodegenError", "generate"]


class CodegenError(CheckError):
    """The program uses something the C backend cannot lower yet."""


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


class _CodeGenerator(TypeChecker):
    """Emits freestanding C11. Type inference comes from TypeChecker."""

    def __init__(self, program: Program, filename: str) -> None:
        super().__init__(program, filename)
        self._str_eq_used = False
        self._str_cmp_used = False
        self._out: list[str] = []
        self._indent = 0
        self._scope = _Scope()
        self._loop_depth = 0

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
            if node.value > INT64_MAX:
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
    try:
        return _CodeGenerator(program, filename).generate()
    except CheckError as err:
        if isinstance(err, CodegenError):
            raise
        raise CodegenError(err.message, err.line, err.column, err.filename) from None
