#!/usr/bin/env python3
"""SEAL 3.5.0 — 3.5 tip: Phase H maturity freeze."""
from __future__ import annotations
import argparse
import dataclasses
import pathlib
import shutil
import subprocess
import sys
import tempfile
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
class Token:
    kind: str
    value: str
    line: int
    col: int
    def __repr__(self):
        return f"{self.kind}({self.value!r})@{self.line}:{self.col}"

class Lexer:
    KEYWORDS = {
        "fn", "let", "mut", "return", "print", "if", "else", "while",
        "true", "false", "struct", "for", "in", "break", "continue",
        "enum", "mod", "match", "extern", "export", "unsafe", "use", "pub",
    }
    TWO = {"->", "=>", "==", "!=", "<=", ">=", "&&", "||", "..", "::", "<<", ">>"}
    SINGLE = set("{}():;,+-*/%<>![]=.&|^~")
    def __init__(self, source: str):
        self.source, self.i, self.line, self.col = source, 0, 1, 1
    def _advance(self):
        ch = self.source[self.i]
        self.i += 1
        if ch == "\n":
            self.line += 1
            self.col = 1
        else:
            self.col += 1
        return ch
    def tokenize(self):
        out = []
        while self.i < len(self.source):
            ch = self.source[self.i]
            if ch.isspace():
                self._advance()
                continue
            if self.source.startswith("//", self.i):
                while self.i < len(self.source) and self.source[self.i] != "\n":
                    self._advance()
                continue
            line, col = self.line, self.col
            if ch.isalpha() or ch == "_":
                s = ""
                while self.i < len(self.source) and (self.source[self.i].isalnum() or self.source[self.i] == "_"):
                    s += self._advance()
                kind = s.upper() if s in self.KEYWORDS else "IDENT"
                out.append(Token(kind, s, line, col))
                continue
            if ch.isdigit():
                s = ""
                while self.i < len(self.source) and self.source[self.i].isdigit():
                    s += self._advance()
                out.append(Token("INT", s, line, col))
                continue
            if ch == '"':
                self._advance()
                s = ""
                while self.i < len(self.source) and self.source[self.i] != '"':
                    c = self._advance()
                    if c == "\\":
                        if self.i >= len(self.source):
                            raise SealError("unterminated escape", line=line, col=col)
                        esc = self._advance()
                        table = {"n": "\n", "t": "\t", '"': '"', "\\": "\\"}
                        if esc not in table:
                            raise SealError(f"unsupported escape \\{esc}", line=self.line, col=self.col)
                        s += table[esc]
                    else:
                        s += c
                if self.i >= len(self.source):
                    raise SealError("unterminated string", line=line, col=col)
                self._advance()
                out.append(Token("STRING", s, line, col))
                continue
            pair = self.source[self.i:self.i+2]
            if pair in self.TWO:
                self._advance()
                self._advance()
                out.append(Token(pair, pair, line, col))
                continue
            if ch in self.SINGLE:
                self._advance()
                out.append(Token(ch, ch, line, col))
                continue
            raise SealError(f"unexpected character {ch!r}", line=line, col=col)
        out.append(Token("EOF", "", self.line, self.col))
        return out

# ---------- AST ----------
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

# ---------- Parser ----------
class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.i = 0
    def peek(self): return self.tokens[self.i]
    def at(self, *kinds): return self.peek().kind in kinds
    def take(self):
        t = self.peek()
        self.i += 1
        return t
    def expect(self, kind):
        t = self.peek()
        if t.kind != kind:
            raise SealError(
                f"expected {kind}, got {t.kind} ({t.value!r})",
                line=t.line,
                col=t.col,
            )
        return self.take()

    def parse(self) -> Program:
        structs = []
        enums = []
        modules = []
        functions = []
        externs = []
        uses = []
        while not self.at("EOF"):
            if self.at("STRUCT"):
                structs.append(self.struct_def())
            elif self.at("ENUM"):
                enums.append(self.enum_def())
            elif self.at("MOD"):
                modules.append(self.mod_def())
            elif self.at("EXTERN"):
                externs.append(self.extern_fn())
            elif self.at("USE"):
                self.take()
                path = self.expect("STRING").value
                self.expect(";")
                uses.append(UseDecl(path))
            elif self.at("EXPORT"):
                self.take()
                f = self.function()
                f.exported = True
                f.public = True
                functions.append(f)
            elif self.at("PUB"):
                self.take()
                f = self.function()
                f.public = True
                # pub fn also exports to C when building libraries
                f.exported = True
                functions.append(f)
            else:
                functions.append(self.function())
        if not functions and not modules and not externs and not structs and not enums:
            raise SealError("source must declare at least one function, extern, or type")
        names = [f.name for f in functions]
        if len(names) != len(set(names)):
            raise SealError("duplicate function declaration")
        snames = [s.name for s in structs]
        if len(snames) != len(set(snames)):
            raise SealError("duplicate struct declaration")
        return Program(structs, enums, modules, functions, externs, uses)

    def parse_type(self) -> str:
        """Parse IDENT or *TYPE (pointer types)."""
        stars = 0
        while self.at("*"):
            self.take()
            stars += 1
        base = self.expect("IDENT").value
        return ("*" * stars) + base

    def extern_fn(self) -> ExternFn:
        self.expect("EXTERN")
        self.expect("FN")
        name = self.expect("IDENT").value
        self.expect("(")
        params = []
        if not self.at(")"):
            while True:
                pn = self.expect("IDENT").value
                self.expect(":")
                typ = self.parse_type()
                params.append(Param(pn, typ))
                if not self.at(","):
                    break
                self.take()
        self.expect(")")
        ret = "Unit"
        if self.at("->"):
            self.take()
            ret = self.parse_type()
        self.expect(";")
        return ExternFn(name, params, ret)

    def enum_def(self) -> EnumDef:
        self.expect("ENUM")
        name = self.expect("IDENT").value
        self.expect("{")
        variants = []
        while not self.at("}"):
            vname = self.expect("IDENT").value
            payload = None
            if self.at("("):
                self.take()
                payload = self.parse_type()
                self.expect(")")
            variants.append((vname, payload))
            if self.at(","):
                self.take()
        self.expect("}")
        if not variants:
            raise SealError(f"enum {name} must have at least one variant")
        return EnumDef(name, variants)

    def mod_def(self) -> ModuleDef:
        self.expect("MOD")
        name = self.expect("IDENT").value
        self.expect("{")
        fns = []
        while not self.at("}"):
            is_pub = False
            if self.at("PUB"):
                self.take()
                is_pub = True
            f = self.function()
            f.public = is_pub
            if is_pub:
                f.exported = True
            fns.append(f)
        self.expect("}")
        return ModuleDef(name, fns)

    def struct_def(self) -> StructDef:
        self.expect("STRUCT")
        name = self.expect("IDENT").value
        self.expect("{")
        fields = []
        while not self.at("}"):
            fname = self.expect("IDENT").value
            self.expect(":")
            ftype = self.parse_type()
            fields.append(FieldDecl(fname, ftype))
            if self.at(","):
                self.take()
        self.expect("}")
        if not fields:
            raise SealError(f"struct {name} must have at least one field")
        return StructDef(name, fields)

    def function(self) -> Function:
        self.expect("FN")
        name = self.expect("IDENT").value
        self.expect("(")
        params = []
        if not self.at(")"):
            while True:
                pn = self.expect("IDENT").value
                self.expect(":")
                typ = self.parse_type()
                params.append(Param(pn, typ))
                if not self.at(","):
                    break
                self.take()
        self.expect(")")
        ret = "Unit"
        if self.at("->"):
            self.take()
            ret = self.parse_type()
        body = self.block()
        return Function(name, params, ret, body)

    def block(self) -> list[Stmt]:
        self.expect("{")
        body = []
        while not self.at("}"):
            if self.at("EOF"):
                raise SealError("unterminated block; expected '}'")
            body.append(self.statement())
        self.expect("}")
        return body

    def statement(self) -> Stmt:
        if self.at("LET"):
            self.take()
            mut = False
            if self.at("MUT"):
                self.take()
                mut = True
            name = self.expect("IDENT").value
            self.expect("=")
            e = self.expression()
            self.expect(";")
            return Let(name, mut, e)
        if self.at("PRINT"):
            self.take()
            self.expect("(")
            e = self.expression()
            self.expect(")")
            self.expect(";")
            return Print(e)
        if self.at("RETURN"):
            self.take()
            e = None if self.at(";") else self.expression()
            self.expect(";")
            return Return(e)
        if self.at("IF"):
            self.take()
            cond = self.expression()
            then = self.block()
            els = []
            if self.at("ELSE"):
                self.take()
                els = self.block()
            return If(cond, then, els)
        if self.at("WHILE"):
            self.take()
            cond = self.expression()
            body = self.block()
            return While(cond, body)
        if self.at("FOR"):
            self.take()
            var = self.expect("IDENT").value
            self.expect("IN")
            iterable = self.expression()
            body = self.block()
            return For(var, iterable, body)
        if self.at("BREAK"):
            self.take()
            self.expect(";")
            return Break()
        if self.at("CONTINUE"):
            self.take()
            self.expect(";")
            return Continue()
        if self.at("FN"):
            return FnDecl(self.function())
        if self.at("UNSAFE"):
            self.take()
            return Unsafe(self.block())
        if self.at("MATCH"):
            self.take()
            expr = self.expression()
            self.expect("{")
            arms = []
            while not self.at("}"):
                vname = self.expect("IDENT").value
                binding = None
                if self.at("("):
                    self.take()
                    binding = self.expect("IDENT").value
                    self.expect(")")
                if self.at("=>"):
                    self.take()
                body = self.block()
                arms.append(MatchArm(vname, binding, body))
                if self.at(","):
                    self.take()
            self.expect("}")
            return Match(expr, arms)

        start = self.i
        try:
            left = self.expression()
            if self.at("="):
                self.take()
                value = self.expression()
                self.expect(";")
                if isinstance(left, Name):
                    return Assign(left.value, value)
                if isinstance(left, Index):
                    return IndexAssign(left.array, left.index, value)
                if isinstance(left, Field):
                    return FieldAssign(left.object, left.name, value)
                raise SealError("invalid assignment target")
            self.expect(";")
            return ExprStmt(left)
        except SealError:
            self.i = start
            raise

    def expression(self) -> Expr:
        return self._binary(0)

    PRECEDENCE = {
        "||": 1, "&&": 2,
        "|": 3, "^": 4, "&": 5,
        "==": 6, "!=": 6,
        "<": 7, "<=": 7, ">": 7, ">=": 7,
        "<<": 8, ">>": 8,
        "+": 9, "-": 9,
        "*": 10, "/": 10, "%": 10,
    }

    def _binary(self, minp: int) -> Expr:
        left = self._unary()
        # range operator has low precedence and is not left-associative in the same way
        if self.at("..") and minp <= 0:
            self.take()
            right = self._binary(0)
            return Range(left, right)
        while self.peek().kind in self.PRECEDENCE and self.PRECEDENCE[self.peek().kind] >= minp:
            op = self.take().kind
            p = self.PRECEDENCE[op]
            right = self._binary(p + 1)
            left = Binary(left, op, right)
        return left

    def _unary(self) -> Expr:
        if self.at("!", "-", "~", "*", "&"):
            op = self.take().kind
            return Unary(op, self._unary())
        return self._postfix()

    def _postfix(self) -> Expr:
        expr = self._primary()
        while True:
            if self.at("["):
                self.take()
                idx = self.expression()
                self.expect("]")
                expr = Index(expr, idx)
            elif self.at("."):
                self.take()
                if self.at("INT"):
                    # tuple index: t.0
                    idx = int(self.take().value)
                    expr = Field(expr, str(idx))
                else:
                    name = self.expect("IDENT").value
                    if self.at("("):
                        self.take()
                        args = []
                        if not self.at(")"):
                            while True:
                                args.append(self.expression())
                                if not self.at(","):
                                    break
                                self.take()
                        self.expect(")")
                        expr = MethodCall(expr, name, args)
                    else:
                        expr = Field(expr, name)
            else:
                break
        return expr

    def _primary(self) -> Expr:
        t = self.peek()
        if self.at("INT"):
            self.take()
            return Literal(int(t.value))
        if self.at("STRING"):
            self.take()
            return Literal(t.value)
        if self.at("true", "false"):
            self.take()
            return Literal(t.value == "true")
        if self.at("["):
            self.take()
            elems = []
            if not self.at("]"):
                while True:
                    elems.append(self.expression())
                    if not self.at(","):
                        break
                    self.take()
            self.expect("]")
            return ArrayLit(elems)
        if self.at("("):
            self.take()
            if self.at(")"):
                self.take()
                return Literal(None)  # unit
            e = self.expression()
            if self.at(","):
                # tuple literal
                elems = [e]
                while self.at(","):
                    self.take()
                    if self.at(")"):
                        break
                    elems.append(self.expression())
                self.expect(")")
                return TupleLit(elems)
            self.expect(")")
            return e
        if self.at("IDENT"):
            name = self.take().value
            if self.at("::"):
                self.take()
                member = self.expect("IDENT").value
                if self.at("("):
                    self.take()
                    args = []
                    if not self.at(")"):
                        while True:
                            args.append(self.expression())
                            if not self.at(","):
                                break
                            self.take()
                    self.expect(")")
                    # mod::fn(args) → call mangled name
                    return Call(f"{name}_{member}", args)
                return ModuleAccess(name, member)
            if self.at("."):
                # could be Enum.Variant (if name is enum) — handled as Field for now;
                # EnumLit resolved at check/eval time when object is enum type name
                pass
            if self.at("("):
                self.take()
                args = []
                if not self.at(")"):
                    while True:
                        args.append(self.expression())
                        if not self.at(","):
                            break
                        self.take()
                self.expect(")")
                return Call(name, args)
            if self.at("{"):
                # Only treat as struct literal if the body looks like field: value
                # (avoids confusing `for x in xs { ... }` with a struct literal)
                if (self.i + 1 < len(self.tokens)
                        and self.tokens[self.i + 1].kind == "IDENT"
                        and self.i + 2 < len(self.tokens)
                        and self.tokens[self.i + 2].kind == ":"):
                    self.take()
                    fields = []
                    while not self.at("}"):
                        fname = self.expect("IDENT").value
                        self.expect(":")
                        fexpr = self.expression()
                        fields.append((fname, fexpr))
                        if self.at(","):
                            self.take()
                    self.expect("}")
                    return StructLit(name, fields)
            return Name(name)
        raise SealError(f"expected expression, got {t.kind} ({t.value!r})", line=t.line, col=t.col)

# ---------- Checker ----------
INT_TYPES = {
    "Int", "i8", "i16", "i32", "i64", "isize",
    "u8", "u16", "u32", "u64", "usize",
}
TYPES = INT_TYPES | {"Bool", "String", "Unit", "Any", "Array", "Tuple", "Ptr"}

def type_of_value(v):
    if v is None: return "Unit"
    if isinstance(v, bool): return "Bool"
    if isinstance(v, int): return "Int"
    if isinstance(v, str): return "String"
    if isinstance(v, list): return "Array"
    if isinstance(v, dict) and "__slice__" in v: return "Slice"
    if isinstance(v, dict) and "__struct__" in v: return v["__struct__"]
    return "Any"

# Byte sizes used by interpreter size_of / align_of and as defaults for C
_SIZE_OF = {
    "i8": 1, "u8": 1, "Bool": 1,
    "i16": 2, "u16": 2,
    "i32": 4, "u32": 4,
    "i64": 8, "u64": 8, "Int": 8, "isize": 8, "usize": 8,
    "Ptr": 8, "String": 8, "Unit": 0, "Any": 8, "Array": 8, "Slice": 16, "Tuple": 8,
}
_ALIGN_OF = {k: (1 if v <= 1 else (2 if v <= 2 else (4 if v <= 4 else 8))) for k, v in _SIZE_OF.items()}

def _size_of_value(v) -> int:
    if isinstance(v, str) and v in _SIZE_OF:
        return _SIZE_OF[v]
    if isinstance(v, bool): return 1
    if isinstance(v, int): return 8
    if isinstance(v, str): return len(v)  # byte length of string data
    if isinstance(v, list): return 8 * len(v)
    if isinstance(v, dict) and v.get("__slice__"): return 16
    if isinstance(v, dict) and v.get("__struct__"):
        return sum(_SIZE_OF.get("Int", 8) for k in v if k != "__struct__")
    return 8

def _align_of_value(v) -> int:
    if isinstance(v, str) and v in _ALIGN_OF:
        return _ALIGN_OF[v]
    return 8

def check_program(program: Program, current_file: str | None = None):
    structs = {s.name: s for s in program.structs}
    enums = {e.name: e for e in program.enums}
    funcs = {f.name: f for f in program.functions}
    # flatten modules: mod foo { fn bar } → foo_bar
    # private fns only under mangled name; pub also under short name if free
    for m in program.modules:
        for mf in m.functions:
            mangled = f"{m.name}_{mf.name}"
            if mangled in funcs:
                raise SealError(f"duplicate function from module: {mangled}")
            funcs[mangled] = mf
            if getattr(mf, "public", False) and mf.name not in funcs:
                funcs[mf.name] = mf
    # extern declarations participate in call resolution
    for ex in program.externs:
        funcs[ex.name] = Function(ex.name, ex.params, ex.return_type, [])

    def is_known_type(t: str) -> bool:
            base = t.lstrip("*")
            return (
                t in TYPES or base in TYPES or t in structs or base in structs
                or t in enums or base in enums or t == "Tuple" or t == "Ptr" or t == "File" or t == "IoResult" or t == "NetResult" or t == "Socket" or t == "Mutex" or t == "Thread"
                or base == "Ptr" or t.startswith("*")
            )

    for s in program.structs:
        for f in s.fields:
            if not is_known_type(f.type_name):
                raise SealError(f"struct {s.name}: unknown field type {f.type_name}")

    for f in program.functions:
        if not is_known_type(f.return_type):
            raise SealError(f"function {f.name}: unknown return type {f.return_type}")
        for p in f.params:
            if not is_known_type(p.type_name):
                raise SealError(f"function {f.name}: unknown parameter type {p.type_name}")

        scopes: list[dict[str, bool]] = [{p.name: False for p in f.params}]
        local_funcs: dict[str, Function] = {}
        loop_depth = 0
        BUILTINS = {
            "len": 1, "abs": 1, "min": 2, "max": 2,
            "size_of": 1, "align_of": 1, "memcpy": 3,
            "slice": 2,
            "buf_new": 1, "buf_len": 1, "buf_cap": 1,
            "buf_push": 2, "buf_get": 2, "buf_set": 3, "buf_free": 1,
            "mem_stats": 0, "mem_leaks": 0, "mem_track": 1,
            "str_len": 1, "str_ptr": 1,
            "file_open": 2, "file_read": 2, "file_write": 2, "file_close": 1,
            "file_exists": 1,
            "map_new": 0, "map_set": 3, "map_get": 2, "map_get_str": 2, "map_has": 2, "map_len": 1, "map_keys": 1, "map_clear": 1,
            "set_new": 0, "set_add": 2, "set_has": 2, "set_len": 1, "set_items": 1,
            "vec_new": 1, "vec_push": 2, "vec_get": 2, "vec_len": 1,
            "assert": 1, "assert_eq": 2,
            "try_file_open": 2, "try_read_to_string": 1, "try_write_string": 2,
            "tcp_connect": 2, "tcp_listen": 1, "tcp_accept": 1,
            "tcp_send": 2, "tcp_recv": 2, "tcp_close": 1,
            "http_get": 1, "time_now": 0, "time_now_ms": 0, "env_get": 1,
            "process_spawn": 1, "process_wait": 1, "path_exists": 1, "dir_create": 1, "file_remove": 1, "env_set": 2,
            "json_get": 2, "json_has": 2, "regex_match": 2, "regex_find": 2, "hash_fnv": 1, "args_count": 0, "args_get": 1, "path_join": 2, "dir_list": 1,
            "try_process_spawn": 1, "try_process_wait": 1, "map_get_or": 3,
            "mutex_new": 0, "mutex_lock": 1, "mutex_unlock": 1,
            "thread_spawn": 1, "thread_join": 1, "thread_sleep_ms": 1,
            "str_slice": 3, "str_split": 2, "str_join": 2,
            "str_contains": 2, "str_starts_with": 2, "str_ends_with": 2,
            "str_byte": 2, "str_replace": 3, "str_format": 2,
            "str_upper": 1, "str_lower": 1, "str_trim": 1,
        }

        def check_expr(e: Expr) -> str:
            if isinstance(e, Literal): return type_of_value(e.value)
            if isinstance(e, Name):
                for sc in reversed(scopes):
                    if e.value in sc: return "Any"
                # function reference as value
                if e.value in funcs or e.value in local_funcs:
                    return "Func"
                raise SealError(f"function {f.name}: undefined variable {e.value!r}")
            if isinstance(e, Call):
                if e.name in BUILTINS:
                    n = BUILTINS[e.name]
                    if len(e.args) != n:
                        raise SealError(f"function {f.name}: {e.name} expects {n} argument(s), got {len(e.args)}")
                    if e.name in ("size_of", "align_of"):
                        for a in e.args:
                            if isinstance(a, Name) and is_known_type(a.value):
                                continue
                            check_expr(a)
                    else:
                        for a in e.args:
                            check_expr(a)
                    if e.name == "slice":
                        return "Slice"
                    if e.name == "buf_new":
                        return "Buf"
                    if e.name == "buf_free":
                        return "Unit"
                    if e.name == "str_ptr":
                        return "*u8"
                    if e.name == "file_open":
                        return "File"
                    if e.name == "file_read":
                        return "String"
                    if e.name == "file_close":
                        return "Unit"
                    if e.name == "file_exists":
                        return "Bool"
                    if e.name == "map_new":
                        return "Map"
                    if e.name == "map_get_str":
                        return "String"
                    if e.name == "set_new":
                        return "Set"
                    if e.name in ("map_has", "set_has"):
                        return "Bool"
                    if e.name in ("map_keys", "set_items"):
                        return "Array"
                    if e.name == "vec_new":
                        return "Buf"
                    if e.name in ("assert", "assert_eq", "mutex_lock", "mutex_unlock", "thread_sleep_ms"):
                        return "Unit"
                    if e.name in ("try_file_open", "try_read_to_string", "try_write_string"):
                        return "IoResult"
                    if e.name in ("tcp_connect", "tcp_listen", "tcp_accept"):
                        return "NetResult"
                    if e.name == "tcp_send":
                        return "Int"
                    if e.name == "tcp_recv":
                        return "String"
                    if e.name == "tcp_close":
                        return "Unit"
                    if e.name == "http_get":
                        return "NetResult"
                    if e.name in ("time_now", "time_now_ms"):
                        return "Int"
                    if e.name == "env_get":
                        return "String"
                    if e.name == "mutex_new":
                        return "Mutex"
                    if e.name == "thread_spawn":
                        return "Thread"
                    if e.name == "thread_join":
                        return "Int"
                    if e.name in ("str_slice", "str_join", "str_replace", "str_format",
                                  "str_upper", "str_lower", "str_trim"):
                        return "String"
                    if e.name == "str_split":
                        return "Array"
                    if e.name in ("str_contains", "str_starts_with", "str_ends_with"):
                        return "Bool"
                    return "Int"
                target = local_funcs.get(e.name) or funcs.get(e.name)
                if target is None:
                    # maybe variable holding a function ref — allow any arity loosely
                    for sc in reversed(scopes):
                        if e.name in sc:
                            for a in e.args: check_expr(a)
                            return "Any"
                    raise SealError(f"function {f.name}: undefined function {e.name!r}")
                # modules v3: non-pub functions are private to their origin file
                if isinstance(target, Function):
                    t_origin = getattr(target, "origin", "") or ""
                    f_origin = getattr(f, "origin", "") or ""
                    if t_origin and f_origin and t_origin != f_origin and not getattr(target, "public", False):
                        if target.name != "main":
                            raise SealError(
                                f"function {f.name}: cannot call private function {e.name!r} "
                                f"(defined in another file; mark it pub)"
                            )
                if len(e.args) != len(target.params):
                    raise SealError(f"function {f.name}: {e.name} expects {len(target.params)} arg(s), got {len(e.args)}")
                for a in e.args: check_expr(a)
                return target.return_type
            if isinstance(e, MethodCall):
                # Enum.Variant(payload) construction
                if isinstance(e.object, Name) and e.object.value in enums:
                    variants = enums[e.object.value].variants
                    vmap = {v[0] if isinstance(v, tuple) else v: (v[1] if isinstance(v, tuple) else None) for v in variants}
                    if e.method not in vmap:
                        raise SealError(f"function {f.name}: unknown variant {e.object.value}.{e.method}")
                    for a in e.args:
                        check_expr(a)
                    return e.object.value
                check_expr(e.object)
                for a in e.args: check_expr(a)
                target = local_funcs.get(e.method) or funcs.get(e.method)
                if target is not None:
                    if len(e.args) + 1 != len(target.params):
                        raise SealError(
                            f"function {f.name}: method {e.method} expects {len(target.params)-1} arg(s), got {len(e.args)}"
                        )
                    return target.return_type
                return "Any"
            if isinstance(e, Unary):
                t = check_expr(e.right)
                if e.op == "!" and t not in ("Bool", "Any"):
                    raise SealError(f"function {f.name}: ! requires Bool")
                if e.op in ("-", "~") and t not in INT_TYPES and t != "Any":
                    raise SealError(f"function {f.name}: unary {e.op} requires integer")
                if e.op == "*" and t not in ("Ptr", "Any", "Array"):
                    # soft: allow Any
                    pass
                if e.op == "&":
                    return "Ptr"
                if e.op == "*":
                    return "Any"
                return "Bool" if e.op == "!" else "Int"
            if isinstance(e, Binary):
                lt = check_expr(e.left)
                rt = check_expr(e.right)
                intish = lambda t: t in INT_TYPES or t == "Any"
                if e.op == "+":
                    if lt in ("String", "Any") and rt in ("String", "Any"):
                        return "String"
                    if intish(lt) and intish(rt):
                        return "Int"
                    raise SealError(f"function {f.name}: + requires Int or String operands")
                if e.op in ("-", "*", "/", "%", "&", "|", "^", "<<", ">>") and not (intish(lt) and intish(rt)):
                    raise SealError(f"function {f.name}: operator {e.op} requires integer operands")
                if e.op in ("&&", "||") and (lt not in ("Bool", "Any") or rt not in ("Bool", "Any")):
                    raise SealError(f"function {f.name}: {e.op} requires Bool")
                if e.op in ("==", "!=", "<", "<=", ">", ">=", "&&", "||"):
                    return "Bool"
                return "Int"
            if isinstance(e, ArrayLit):
                for el in e.elements: check_expr(el)
                return "Array"
            if isinstance(e, Index):
                check_expr(e.array)
                it = check_expr(e.index)
                if it not in ("Int", "Any"):
                    raise SealError(f"function {f.name}: array index must be Int")
                return "Any"
            if isinstance(e, Field):
                # Enum.Variant form: object is Name of enum
                if isinstance(e.object, Name) and e.object.value in enums:
                    vnames = {v[0] if isinstance(v, tuple) else v for v in enums[e.object.value].variants}
                    if e.name not in vnames:
                        raise SealError(f"function {f.name}: unknown variant {e.object.value}.{e.name}")
                    return e.object.value
                check_expr(e.object)
                return "Any"
            if isinstance(e, TupleLit):
                for el in e.elements:
                    check_expr(el)
                return "Tuple"
            if isinstance(e, ModuleAccess):
                return "Any"
            if isinstance(e, EnumLit):
                return e.enum_name
            if isinstance(e, StructLit):
                if e.name not in structs:
                    raise SealError(f"function {f.name}: unknown struct {e.name}")
                sdef = structs[e.name]
                declared = {fd.name for fd in sdef.fields}
                given = {n for n, _ in e.fields}
                if given != declared:
                    missing = declared - given
                    extra = given - declared
                    msg = []
                    if missing: msg.append(f"missing {sorted(missing)}")
                    if extra: msg.append(f"unknown {sorted(extra)}")
                    raise SealError(f"function {f.name}: struct {e.name}: {'; '.join(msg)}")
                for _, fe in e.fields: check_expr(fe)
                return e.name
            if isinstance(e, Range):
                st = check_expr(e.start)
                en = check_expr(e.end)
                if st not in ("Int", "Any") or en not in ("Int", "Any"):
                    raise SealError(f"function {f.name}: range bounds must be Int")
                return "Range"
            raise SealError("internal checker error")

        def check_body(body: list[Stmt]):
            nonlocal loop_depth
            scopes.append({})
            for s in body:
                if isinstance(s, Let):
                    if s.name in scopes[-1]:
                        raise SealError(f"function {f.name}: duplicate binding {s.name!r}")
                    check_expr(s.expr)
                    scopes[-1][s.name] = s.mutable
                elif isinstance(s, Assign):
                    found = mutable = False
                    for sc in reversed(scopes):
                        if s.name in sc:
                            found = True
                            mutable = sc[s.name]
                            break
                    if not found:
                        raise SealError(f"function {f.name}: assignment to undefined {s.name!r}")
                    if not mutable:
                        raise SealError(f"function {f.name}: cannot assign to immutable {s.name!r}")
                    check_expr(s.expr)
                elif isinstance(s, IndexAssign):
                    check_expr(s.array)
                    it = check_expr(s.index)
                    if it not in ("Int", "Any"):
                        raise SealError(f"function {f.name}: array index must be Int")
                    check_expr(s.value)
                elif isinstance(s, FieldAssign):
                    check_expr(s.object)
                    check_expr(s.value)
                elif isinstance(s, Print):
                    check_expr(s.expr)
                elif isinstance(s, Return):
                    if s.expr: check_expr(s.expr)
                elif isinstance(s, If):
                    ct = check_expr(s.condition)
                    if ct not in ("Bool", "Any"):
                        raise SealError(f"function {f.name}: if condition must be Bool")
                    check_body(s.then_body)
                    if s.else_body: check_body(s.else_body)
                elif isinstance(s, While):
                    ct = check_expr(s.condition)
                    if ct not in ("Bool", "Any"):
                        raise SealError(f"function {f.name}: while condition must be Bool")
                    loop_depth += 1
                    check_body(s.body)
                    loop_depth -= 1
                elif isinstance(s, For):
                    check_expr(s.iterable)
                    loop_depth += 1
                    scopes.append({s.var: False})  # loop variable is immutable
                    check_body(s.body)
                    scopes.pop()
                    loop_depth -= 1
                elif isinstance(s, Break) or isinstance(s, Continue):
                    if loop_depth == 0:
                        raise SealError(f"function {f.name}: {type(s).__name__.lower()} outside of loop")
                elif isinstance(s, FnDecl):
                    nf = s.function
                    if nf.name in local_funcs or nf.name in funcs:
                        raise SealError(f"function {f.name}: duplicate nested function {nf.name!r}")
                    local_funcs[nf.name] = nf
                    for p in nf.params:
                        if not is_known_type(p.type_name):
                            raise SealError(f"nested {nf.name}: unknown param type {p.type_name}")
                elif isinstance(s, Unsafe):
                    check_body(s.body)
                elif isinstance(s, Match):
                    check_expr(s.expr)
                    for arm in s.arms:
                        if arm.binding:
                            scopes.append({arm.binding: False})
                            check_body(arm.body)
                            scopes.pop()
                        else:
                            check_body(arm.body)
                elif isinstance(s, ExprStmt):
                    check_expr(s.expr)
            scopes.pop()

        check_body(f.body)

    has_export = any(getattr(f, "exported", False) for f in program.functions)
    if "main" not in funcs and not has_export:
        raise SealError("program must define fn main(...) or at least one export fn")
    if "main" in funcs and funcs["main"].params:
        raise SealError("fn main must not take parameters")
    return funcs, structs

# ---------- Interpreter ----------
class ReturnSignal(Exception):
    def __init__(self, value): self.value = value

class BreakSignal(Exception): pass
class ContinueSignal(Exception): pass

class FuncRefValue:
    """Runtime representation of a first-class function."""
    def __init__(self, name: str):
        self.name = name
    def __repr__(self):
        return f"<fn {self.name}>"

class Interpreter:
    def __init__(self, program: Program, source_file: str | None = None):
        self.program = {f.name: f for f in program.functions}
        for m in program.modules:
            for mf in m.functions:
                self.program[f"{m.name}_{mf.name}"] = mf
                if mf.name not in self.program:
                    self.program[mf.name] = mf
        self.structs = {s.name: s for s in program.structs}
        self.enums = {e.name: e for e in program.enums}
        self.local_funcs: dict[str, Function] = {}
        self.steps = 0
        self.source_file = source_file
        self.call_stack: list[str] = []
        self.trace = False
        # Memory tracking (interpreter): buffer live set + counters
        self.mem_track_enabled = True
        self.mem_next_id = 1
        self.mem_live: dict[int, dict] = {}  # id -> {kind, cap, stack}
        self.mem_allocs = 0
        self.mem_frees = 0
        self.mem_double_frees = 0
        self.mem_use_after_free = 0

    def run(self):
        result = self.call("main", [])
        if self.mem_track_enabled and self.mem_live:
            n = len(self.mem_live)
            print(f"sealc: warning: {n} buffer leak(s) at exit (use mem_leaks() / mem_stats())", flush=True)
        return result

    def resolve_fn(self, name: str) -> Function | None:
        return self.local_funcs.get(name) or self.program.get(name)

    def call(self, name, args, extra_locals: dict | None = None):
        if self.trace:
            print(f"trace: enter {name}", flush=True)
        f = self.resolve_fn(name)
        if f is None:
            raise SealError(
                f"runtime: unknown function {name}",
                file=self.source_file,
                stack=list(self.call_stack),
            )
        if len(args) != len(f.params):
            raise SealError(
                f"runtime: {name} expects {len(f.params)} arguments, got {len(args)}",
                file=self.source_file,
                stack=list(self.call_stack) + [name],
            )
        env = {p.name: v for p, v in zip(f.params, args)}
        if extra_locals:
            env.update(extra_locals)
        saved_locals = self.local_funcs
        self.local_funcs = dict(saved_locals)
        self.call_stack.append(name)
        try:
            self.exec_body(f.body, env)
        except ReturnSignal as r:
            return r.value
        except SealError as e:
            if not e.stack:
                raise SealError(e.message, e.line, e.col, e.file or self.source_file, list(self.call_stack))
            raise
        finally:
            self.call_stack.pop()
            self.local_funcs = saved_locals
        return None

    def eval(self, e: Expr, env: dict):
        if isinstance(e, Literal): return e.value
        if isinstance(e, Name):
            if e.value in env:
                return env[e.value]
            # bare function name → function reference
            if self.resolve_fn(e.value) is not None:
                return FuncRefValue(e.value)
            raise SealError(f"runtime: undefined variable {e.value}")
        if isinstance(e, Call):
            # size_of/align_of may take a type name that is not a variable
            if e.name in ("size_of", "align_of") and e.args and isinstance(e.args[0], Name):
                tn = e.args[0].value
                if e.name == "size_of" and tn in _SIZE_OF:
                    return _SIZE_OF[tn]
                if e.name == "align_of" and tn in _ALIGN_OF:
                    return _ALIGN_OF[tn]
            # thread_spawn(fn_name) — pass Name as function name string without looking up variable
            if e.name == "thread_spawn" and e.args and isinstance(e.args[0], Name):
                import threading
                fname = e.args[0].value
                interp = self
                result_box = {"value": None, "error": None}
                def runner(fn=fname, box=result_box):
                    try:
                        box["value"] = interp.call(fn, [])
                    except Exception as ex:
                        box["error"] = ex
                th = threading.Thread(target=runner, daemon=True)
                th.start()
                return {"__thread__": True, "thread": th, "result": result_box, "name": fname}
            args = [self.eval(a, env) for a in e.args]
            # builtins
            if e.name == "len":
                arr = args[0]
                if isinstance(arr, dict) and arr.get("__slice__"):
                    return arr["len"]
                if not isinstance(arr, list):
                    raise SealError("runtime: len() requires an array or slice")
                return len(arr)
            if e.name == "abs":
                return abs(args[0])
            if e.name == "min":
                return min(args[0], args[1])
            if e.name == "max":
                return max(args[0], args[1])
            if e.name == "size_of":
                # Allow size_of(i32) where arg is type name Name not evaluated
                if isinstance(e.args[0], Name) and e.args[0].value in _SIZE_OF:
                    return _SIZE_OF[e.args[0].value]
                return _size_of_value(args[0])
            if e.name == "align_of":
                if isinstance(e.args[0], Name) and e.args[0].value in _ALIGN_OF:
                    return _ALIGN_OF[e.args[0].value]
                return _align_of_value(args[0])
            if e.name == "slice":
                base, n = args[0], int(args[1])
                if isinstance(base, list):
                    return {"__slice__": True, "data": base, "len": min(n, len(base)), "off": 0}
                if isinstance(base, dict) and base.get("__ptr__"):
                    return {"__slice__": True, "ptr": base, "len": n, "off": 0}
                return {"__slice__": True, "data": [base], "len": 1, "off": 0}
            if e.name == "buf_new":
                cap = max(0, int(args[0]))
                bid = self.mem_next_id
                self.mem_next_id += 1
                self.mem_allocs += 1
                buf = {"__buf__": True, "data": [], "cap": cap, "__id__": bid, "__freed__": False}
                if self.mem_track_enabled:
                    self.mem_live[bid] = {"kind": "buf", "cap": cap, "stack": list(self.call_stack)}
                return buf
            if e.name == "buf_len":
                b = args[0]
                if not (isinstance(b, dict) and b.get("__buf__")):
                    raise SealError("runtime: buf_len expects a buffer")
                if b.get("__freed__"):
                    self.mem_use_after_free += 1
                    raise SealError("runtime: use after free (buf_len)", file=self.source_file, stack=list(self.call_stack))
                return len(b["data"])
            if e.name == "buf_cap":
                b = args[0]
                if not (isinstance(b, dict) and b.get("__buf__")):
                    raise SealError("runtime: buf_cap expects a buffer")
                if b.get("__freed__"):
                    self.mem_use_after_free += 1
                    raise SealError("runtime: use after free (buf_cap)", file=self.source_file, stack=list(self.call_stack))
                return b["cap"]
            if e.name == "buf_push":
                b, v = args[0], args[1]
                if not (isinstance(b, dict) and b.get("__buf__")):
                    raise SealError("runtime: buf_push expects a buffer")
                if b.get("__freed__"):
                    self.mem_use_after_free += 1
                    raise SealError("runtime: use after free (buf_push)", file=self.source_file, stack=list(self.call_stack))
                if len(b["data"]) >= b["cap"]:
                    b["cap"] = max(4, b["cap"] * 2)
                b["data"].append(v)
                return len(b["data"])
            if e.name == "buf_get":
                b, i = args[0], int(args[1])
                if not (isinstance(b, dict) and b.get("__buf__")):
                    raise SealError("runtime: buf_get expects a buffer")
                if b.get("__freed__"):
                    self.mem_use_after_free += 1
                    raise SealError("runtime: use after free (buf_get)", file=self.source_file, stack=list(self.call_stack))
                if i < 0 or i >= len(b["data"]):
                    raise SealError(f"runtime: buf index {i} out of bounds")
                return b["data"][i]
            if e.name == "buf_set":
                b, i, v = args[0], int(args[1]), args[2]
                if not (isinstance(b, dict) and b.get("__buf__")):
                    raise SealError("runtime: buf_set expects a buffer")
                if b.get("__freed__"):
                    self.mem_use_after_free += 1
                    raise SealError("runtime: use after free (buf_set)", file=self.source_file, stack=list(self.call_stack))
                if i < 0 or i >= len(b["data"]):
                    raise SealError(f"runtime: buf index {i} out of bounds")
                b["data"][i] = v
                return v
            if e.name == "buf_free":
                b = args[0]
                if isinstance(b, dict) and b.get("__buf__"):
                    if b.get("__freed__"):
                        self.mem_double_frees += 1
                        raise SealError(
                            "runtime: double free of buffer",
                            file=self.source_file,
                            stack=list(self.call_stack),
                        )
                    b["__freed__"] = True
                    b["data"].clear()
                    b["cap"] = 0
                    self.mem_frees += 1
                    bid = b.get("__id__")
                    if bid is not None:
                        self.mem_live.pop(bid, None)
                return None
            if e.name == "mem_track":
                self.mem_track_enabled = bool(args[0])
                return None
            if e.name == "mem_stats":
                # live buffers currently tracked
                return len(self.mem_live)
            if e.name == "mem_leaks":
                return len(self.mem_live)
            if e.name == "str_len":
                s = args[0]
                if not isinstance(s, str):
                    raise SealError("runtime: str_len expects a string")
                return len(s.encode("utf-8"))
            if e.name == "str_ptr":
                s = args[0]
                if not isinstance(s, str):
                    raise SealError("runtime: str_ptr expects a string")
                return {"__ptr__": True, "bytes": list(s.encode("utf-8")), "cell": [s]}
            if e.name == "file_open":
                path, mode = args[0], args[1]
                if not isinstance(path, str) or not isinstance(mode, str):
                    raise SealError("runtime: file_open(path, mode) expects strings")
                try:
                    fh = open(path, mode, encoding="utf-8" if "b" not in mode else None)
                except OSError as ex:
                    raise SealError(f"runtime: file_open failed: {ex}")
                return {"__file__": True, "fh": fh, "path": path, "mode": mode}
            if e.name == "file_read":
                fobj, n = args[0], int(args[1])
                if not (isinstance(fobj, dict) and fobj.get("__file__")):
                    raise SealError("runtime: file_read expects a file handle")
                data = fobj["fh"].read(n)
                if isinstance(data, bytes):
                    return data.decode("utf-8", errors="replace")
                return data
            if e.name == "file_write":
                fobj, s = args[0], args[1]
                if not (isinstance(fobj, dict) and fobj.get("__file__")):
                    raise SealError("runtime: file_write expects a file handle")
                if not isinstance(s, str):
                    raise SealError("runtime: file_write expects a string")
                n = fobj["fh"].write(s)
                fobj["fh"].flush()
                return n if isinstance(n, int) else len(s)
            if e.name == "file_close":
                fobj = args[0]
                if isinstance(fobj, dict) and fobj.get("__file__"):
                    fobj["fh"].close()
                    fobj["__file__"] = False
                return None
            if e.name == "file_exists":
                path = args[0]
                if not isinstance(path, str):
                    raise SealError("runtime: file_exists expects a string path")
                return pathlib.Path(path).exists()
            if e.name == "map_new":
                return {"__map__": True, "data": {}}
            if e.name == "map_set":
                m, k, v = args[0], args[1], args[2]
                if not (isinstance(m, dict) and m.get("__map__")):
                    raise SealError("runtime: map_set expects a map")
                m["data"][k] = v
                return v
            if e.name == "map_get":
                m, k = args[0], args[1]
                if not (isinstance(m, dict) and m.get("__map__")):
                    raise SealError("runtime: map_get expects a map")
                if k not in m["data"]:
                    raise SealError(f"runtime: map key not found: {k!r}")
                return m["data"][k]
            if e.name == "map_get_str":
                m, k = args[0], args[1]
                if not (isinstance(m, dict) and m.get("__map__")):
                    raise SealError("runtime: map_get_str expects a map")
                if k not in m["data"]:
                    raise SealError(f"runtime: map key not found: {k!r}")
                return str(m["data"][k])
            if e.name == "map_has":
                m, k = args[0], args[1]
                if not (isinstance(m, dict) and m.get("__map__")):
                    raise SealError("runtime: map_has expects a map")
                return k in m["data"]
            if e.name == "map_len":
                m = args[0]
                if not (isinstance(m, dict) and m.get("__map__")):
                    raise SealError("runtime: map_len expects a map")
                return len(m["data"])
            if e.name == "map_keys":
                m = args[0]
                if not (isinstance(m, dict) and m.get("__map__")):
                    raise SealError("runtime: map_keys expects a map")
                return list(m["data"].keys())
            if e.name == "map_clear":
                m = args[0]
                if not (isinstance(m, dict) and m.get("__map__")):
                    raise SealError("runtime: map_clear expects a map")
                m["data"].clear()
                return None
            if e.name == "set_new":
                return {"__set__": True, "data": set()}
            if e.name == "set_add":
                s, v = args[0], args[1]
                if not (isinstance(s, dict) and s.get("__set__")):
                    raise SealError("runtime: set_add expects a set")
                s["data"].add(v)
                return len(s["data"])
            if e.name == "set_has":
                s, v = args[0], args[1]
                if not (isinstance(s, dict) and s.get("__set__")):
                    raise SealError("runtime: set_has expects a set")
                return v in s["data"]
            if e.name == "set_len":
                s = args[0]
                if not (isinstance(s, dict) and s.get("__set__")):
                    raise SealError("runtime: set_len expects a set")
                return len(s["data"])
            if e.name == "set_items":
                s = args[0]
                if not (isinstance(s, dict) and s.get("__set__")):
                    raise SealError("runtime: set_items expects a set")
                return list(s["data"])
            if e.name == "vec_new":
                return {"__buf__": True, "data": [], "cap": max(0, int(args[0]))}
            if e.name == "vec_push":
                # alias of buf_push
                b, v = args[0], args[1]
                if not (isinstance(b, dict) and b.get("__buf__")):
                    raise SealError("runtime: vec_push expects a vector")
                if len(b["data"]) >= b["cap"]:
                    b["cap"] = max(4, b["cap"] * 2)
                b["data"].append(v)
                return len(b["data"])
            if e.name == "vec_get":
                b, i = args[0], int(args[1])
                if not (isinstance(b, dict) and b.get("__buf__")):
                    raise SealError("runtime: vec_get expects a vector")
                return b["data"][i]
            if e.name == "vec_len":
                b = args[0]
                if not (isinstance(b, dict) and b.get("__buf__")):
                    raise SealError("runtime: vec_len expects a vector")
                return len(b["data"])
            if e.name == "assert":
                if not args[0]:
                    raise SealError("runtime: assert failed")
                return None
            if e.name == "assert_eq":
                if args[0] != args[1]:
                    raise SealError(f"runtime: assert_eq failed: {args[0]!r} != {args[1]!r}")
                return None
            if e.name == "mutex_new":
                import threading
                return {"__mutex__": True, "lock": threading.Lock()}
            if e.name == "mutex_lock":
                m = args[0]
                if not (isinstance(m, dict) and m.get("__mutex__")):
                    raise SealError("runtime: mutex_lock expects a mutex")
                m["lock"].acquire()
                return None
            if e.name == "mutex_unlock":
                m = args[0]
                if not (isinstance(m, dict) and m.get("__mutex__")):
                    raise SealError("runtime: mutex_unlock expects a mutex")
                m["lock"].release()
                return None
            if e.name == "thread_join":
                th = args[0]
                if not (isinstance(th, dict) and th.get("__thread__")):
                    raise SealError("runtime: thread_join expects a thread")
                th["thread"].join()
                if th["result"]["error"]:
                    raise SealError(f"runtime: thread error: {th['result']['error']}")
                v = th["result"]["value"]
                return 0 if v is None else v
            if e.name == "thread_sleep_ms":
                import time
                time.sleep(max(0, int(args[0])) / 1000.0)
                return None
            if e.name == "try_file_open":
                path, mode = args[0], args[1]
                if not isinstance(path, str) or not isinstance(mode, str):
                    return {"__enum__": "IoResult", "variant": "Err", "payload": "try_file_open: bad args"}
                try:
                    fh = open(path, mode, encoding="utf-8" if "b" not in mode else None)
                    handle = {"__file__": True, "fh": fh, "path": path, "mode": mode}
                    return {"__enum__": "IoResult", "variant": "Ok", "payload": handle}
                except OSError as ex:
                    return {"__enum__": "IoResult", "variant": "Err", "payload": str(ex)}
            if e.name == "try_read_to_string":
                path = args[0]
                if not isinstance(path, str):
                    return {"__enum__": "IoResult", "variant": "Err", "payload": "try_read_to_string: bad path"}
                try:
                    data = pathlib.Path(path).read_text(encoding="utf-8")
                    return {"__enum__": "IoResult", "variant": "Ok", "payload": data}
                except OSError as ex:
                    return {"__enum__": "IoResult", "variant": "Err", "payload": str(ex)}
            if e.name == "try_write_string":
                path, data = args[0], args[1]
                if not isinstance(path, str) or not isinstance(data, str):
                    return {"__enum__": "IoResult", "variant": "Err", "payload": "try_write_string: bad args"}
                try:
                    pathlib.Path(path).write_text(data, encoding="utf-8")
                    return {"__enum__": "IoResult", "variant": "Ok", "payload": len(data)}
                except OSError as ex:
                    return {"__enum__": "IoResult", "variant": "Err", "payload": str(ex)}
            if e.name == "tcp_connect":
                import socket as _socket
                host, port = args[0], int(args[1])
                if not isinstance(host, str):
                    return {"__enum__": "NetResult", "variant": "Err", "payload": "tcp_connect: host must be string"}
                try:
                    s = _socket.create_connection((host, port), timeout=10)
                    return {"__enum__": "NetResult", "variant": "Ok", "payload": {"__sock__": True, "s": s}}
                except OSError as ex:
                    return {"__enum__": "NetResult", "variant": "Err", "payload": str(ex)}
            if e.name == "tcp_listen":
                import socket as _socket
                port = int(args[0])
                try:
                    s = _socket.socket(_socket.AF_INET, _socket.SOCK_STREAM)
                    s.setsockopt(_socket.SOL_SOCKET, _socket.SO_REUSEADDR, 1)
                    s.bind(("0.0.0.0", port))
                    s.listen(8)
                    return {"__enum__": "NetResult", "variant": "Ok", "payload": {"__sock__": True, "s": s, "listen": True}}
                except OSError as ex:
                    return {"__enum__": "NetResult", "variant": "Err", "payload": str(ex)}
            if e.name == "tcp_accept":
                sock = args[0]
                if isinstance(sock, dict) and sock.get("__enum__") == "NetResult" and sock.get("variant") == "Ok":
                    sock = sock["payload"]
                if not (isinstance(sock, dict) and sock.get("__sock__")):
                    return {"__enum__": "NetResult", "variant": "Err", "payload": "tcp_accept: not a socket"}
                try:
                    conn, addr = sock["s"].accept()
                    return {"__enum__": "NetResult", "variant": "Ok", "payload": {"__sock__": True, "s": conn, "addr": list(addr)}}
                except OSError as ex:
                    return {"__enum__": "NetResult", "variant": "Err", "payload": str(ex)}
            if e.name == "tcp_send":
                sock, data = args[0], args[1]
                if isinstance(sock, dict) and sock.get("__enum__") == "NetResult" and sock.get("variant") == "Ok":
                    sock = sock["payload"]
                if not (isinstance(sock, dict) and sock.get("__sock__")):
                    raise SealError("runtime: tcp_send expects a socket")
                if not isinstance(data, str):
                    data = str(data)
                raw = data.encode("utf-8")
                sock["s"].sendall(raw)
                return len(raw)
            if e.name == "tcp_recv":
                sock, n = args[0], int(args[1])
                if isinstance(sock, dict) and sock.get("__enum__") == "NetResult" and sock.get("variant") == "Ok":
                    sock = sock["payload"]
                if not (isinstance(sock, dict) and sock.get("__sock__")):
                    raise SealError("runtime: tcp_recv expects a socket")
                data = sock["s"].recv(max(0, n))
                return data.decode("utf-8", errors="replace")
            if e.name == "tcp_close":
                sock = args[0]
                if isinstance(sock, dict) and sock.get("__enum__") == "NetResult" and sock.get("variant") == "Ok":
                    sock = sock["payload"]
                if isinstance(sock, dict) and sock.get("__sock__"):
                    try:
                        sock["s"].close()
                    except OSError:
                        pass
                return None
            if e.name == "http_get":
                import urllib.request
                url = args[0]
                if not isinstance(url, str):
                    return {"__enum__": "NetResult", "variant": "Err", "payload": "http_get: url must be string"}
                try:
                    req = urllib.request.Request(url, headers={"User-Agent": "SEAL/1.0"})
                    with urllib.request.urlopen(req, timeout=15) as resp:
                        body = resp.read(1 << 20).decode("utf-8", errors="replace")
                    return {"__enum__": "NetResult", "variant": "Ok", "payload": body}
                except Exception as ex:
                    return {"__enum__": "NetResult", "variant": "Err", "payload": str(ex)}
            if e.name == "time_now":
                import time
                return int(time.time())
            if e.name == "time_now_ms":
                import time
                return int(time.time() * 1000)
            if e.name == "env_get":
                import os
                key = args[0]
                if not isinstance(key, str):
                    raise SealError("runtime: env_get expects a string key")
                return os.environ.get(key, "")
            if e.name == "process_spawn":
                import subprocess
                cmd = args[0]
                if not isinstance(cmd, str):
                    raise SealError("runtime: process_spawn expects a command string")
                # simple shell form for portability in interpreter
                proc = subprocess.Popen(cmd, shell=True)
                return int(proc.pid)
            if e.name == "process_wait":
                import os, time
                pid = int(args[0])
                while True:
                    wpid, status = os.waitpid(pid, 0)
                    if wpid == pid:
                        return os.WEXITSTATUS(status) if os.WIFEXITED(status) else -1
            if e.name == "try_process_spawn":
                import subprocess
                cmd = args[0]
                if not isinstance(cmd, str):
                    return {"__enum__": "IoResult", "variant": "Err", "payload": "try_process_spawn: bad cmd"}
                try:
                    proc = subprocess.Popen(cmd, shell=True)
                    return {"__enum__": "IoResult", "variant": "Ok", "payload": int(proc.pid)}
                except OSError as ex:
                    return {"__enum__": "IoResult", "variant": "Err", "payload": str(ex)}
            if e.name == "try_process_wait":
                import os
                pid = int(args[0])
                try:
                    wpid, status = os.waitpid(pid, 0)
                    if wpid != pid:
                        return {"__enum__": "IoResult", "variant": "Err", "payload": "waitpid mismatch"}
                    code = os.WEXITSTATUS(status) if os.WIFEXITED(status) else -1
                    return {"__enum__": "IoResult", "variant": "Ok", "payload": code}
                except OSError as ex:
                    return {"__enum__": "IoResult", "variant": "Err", "payload": str(ex)}
            if e.name == "map_get_or":
                m, k, default = args[0], args[1], args[2]
                if not (isinstance(m, dict) and m.get("__map__")):
                    raise SealError("runtime: map_get_or expects a map")
                return m["data"][k] if k in m["data"] else default
            if e.name == "path_exists":
                import os
                path = args[0]
                if not isinstance(path, str):
                    raise SealError("runtime: path_exists expects a string")
                return os.path.exists(path)
            if e.name == "dir_create":
                import os
                path = args[0]
                if not isinstance(path, str):
                    raise SealError("runtime: dir_create expects a string")
                os.makedirs(path, exist_ok=True)
                return True
            if e.name == "file_remove":
                import os
                path = args[0]
                if not isinstance(path, str):
                    raise SealError("runtime: file_remove expects a string")
                try:
                    os.remove(path)
                    return True
                except OSError:
                    return False
            if e.name == "env_set":
                import os
                k, v = args[0], args[1]
                if not isinstance(k, str) or not isinstance(v, str):
                    raise SealError("runtime: env_set expects strings")
                os.environ[k] = v
                return True
            if e.name == "json_get":
                import json as _json
                s, key = args[0], args[1]
                try:
                    obj = _json.loads(s) if isinstance(s, str) else s
                    if isinstance(obj, dict) and isinstance(key, str):
                        return str(obj.get(key, ""))
                    return ""
                except Exception:
                    return ""
            if e.name == "json_has":
                import json as _json
                s, key = args[0], args[1]
                try:
                    obj = _json.loads(s) if isinstance(s, str) else s
                    return isinstance(obj, dict) and isinstance(key, str) and key in obj
                except Exception:
                    return False
            if e.name == "regex_find":
                import re
                pat, s = args[0], args[1]
                if not isinstance(pat, str) or not isinstance(s, str):
                    return ""
                m = re.search(pat, s)
                return m.group(0) if m else ""
            if e.name == "hash_fnv":
                s = args[0]
                if not isinstance(s, str):
                    return 0
                h = 2166136261
                for c in s.encode():
                    h ^= c
                    h = (h * 16777619) & 0xFFFFFFFF
                return h
            if e.name == "regex_match":
                import re
                pat, s = args[0], args[1]
                if not isinstance(pat, str) or not isinstance(s, str):
                    return False
                return bool(re.search(pat, s))
            if e.name == "args_count":
                import sys
                return max(0, len(sys.argv) - 1)
            if e.name == "args_get":
                import sys
                i = int(args[0])
                av = sys.argv[1:]
                return av[i] if 0 <= i < len(av) else ""
            if e.name == "path_join":
                import os
                a, b = args[0], args[1]
                return os.path.join(str(a), str(b))
            if e.name == "dir_list":
                import os
                p = args[0]
                if not isinstance(p, str) or not os.path.isdir(p):
                    return ""
                return ",".join(sorted(os.listdir(p))[:32])
            if e.name == "str_slice":
                s, start, end = args[0], int(args[1]), int(args[2])
                if not isinstance(s, str):
                    raise SealError("runtime: str_slice expects a string")
                return s[start:end]
            if e.name == "str_split":
                s, sep = args[0], args[1]
                if not isinstance(s, str) or not isinstance(sep, str):
                    raise SealError("runtime: str_split expects strings")
                return s.split(sep) if sep else list(s)
            if e.name == "str_join":
                parts, sep = args[0], args[1]
                if not isinstance(parts, list) or not isinstance(sep, str):
                    raise SealError("runtime: str_join expects (array, string)")
                return sep.join(str(p) for p in parts)
            if e.name == "str_contains":
                s, sub = args[0], args[1]
                return isinstance(s, str) and isinstance(sub, str) and sub in s
            if e.name == "str_starts_with":
                s, sub = args[0], args[1]
                return isinstance(s, str) and isinstance(sub, str) and s.startswith(sub)
            if e.name == "str_ends_with":
                s, sub = args[0], args[1]
                return isinstance(s, str) and isinstance(sub, str) and s.endswith(sub)
            if e.name == "str_byte":
                s, i = args[0], int(args[1])
                if not isinstance(s, str):
                    raise SealError("runtime: str_byte expects a string")
                b = s.encode("utf-8")
                if i < 0 or i >= len(b):
                    raise SealError(f"runtime: str_byte index {i} out of bounds")
                return b[i]
            if e.name == "str_replace":
                s, old, new = args[0], args[1], args[2]
                if not all(isinstance(x, str) for x in (s, old, new)):
                    raise SealError("runtime: str_replace expects strings")
                return s.replace(old, new)
            if e.name == "str_format":
                fmt, arg = args[0], args[1]
                if not isinstance(fmt, str):
                    raise SealError("runtime: str_format expects a format string")
                return fmt.replace("{}", str(arg), 1)
            if e.name == "str_upper":
                if not isinstance(args[0], str):
                    raise SealError("runtime: str_upper expects a string")
                return args[0].upper()
            if e.name == "str_lower":
                if not isinstance(args[0], str):
                    raise SealError("runtime: str_lower expects a string")
                return args[0].lower()
            if e.name == "str_trim":
                if not isinstance(args[0], str):
                    raise SealError("runtime: str_trim expects a string")
                return args[0].strip()
            if e.name == "memcpy":
                # memcpy(dst_slice_or_list, src, n) — best-effort for lists
                dst, src, n = args[0], args[1], int(args[2])
                if isinstance(dst, list) and isinstance(src, list):
                    for i in range(min(n, len(dst), len(src))):
                        dst[i] = src[i]
                    return n
                return 0
            # variable holding a function ref?
            if e.name in env and isinstance(env[e.name], FuncRefValue):
                return self.call(env[e.name].name, args)
            return self.call(e.name, args)
        if isinstance(e, MethodCall):
            # Enum.Variant(payload)
            if isinstance(e.object, Name) and e.object.value in self.enums:
                variants = self.enums[e.object.value].variants
                vnames = {v[0] if isinstance(v, tuple) else v for v in variants}
                if e.method not in vnames:
                    raise SealError(f"runtime: unknown variant {e.object.value}.{e.method}")
                payload = self.eval(e.args[0], env) if e.args else None
                return {"__enum__": e.object.value, "variant": e.method, "payload": payload}
            obj = self.eval(e.object, env)
            args = [obj] + [self.eval(a, env) for a in e.args]
            return self.call(e.method, args)
        if isinstance(e, Unary):
            v = self.eval(e.right, env)
            if e.op == "!":
                return not v
            if e.op == "-":
                return -v
            if e.op == "~":
                return ~int(v)
            if e.op == "&":
                # address-of: box a mutable cell reference
                return {"__ptr__": True, "cell": [v]}
            if e.op == "*":
                if isinstance(v, dict) and v.get("__ptr__"):
                    return v["cell"][0]
                raise SealError("runtime: deref of non-pointer")
            raise SealError(f"runtime: bad unary {e.op}")
        if isinstance(e, Binary):
            a = self.eval(e.left, env)
            if e.op == "&&" and not a: return False
            if e.op == "||" and a: return True
            b = self.eval(e.right, env)
            if e.op == "+":
                if isinstance(a, str) or isinstance(b, str):
                    return str(a) + str(b)
                # pointer + offset
                if isinstance(a, dict) and a.get("__ptr__") and isinstance(b, int):
                    return {"__ptr__": True, "cell": a["cell"], "off": a.get("off", 0) + b}
                if isinstance(b, dict) and b.get("__ptr__") and isinstance(a, int):
                    return {"__ptr__": True, "cell": b["cell"], "off": b.get("off", 0) + a}
                return a + b
            def _eq(x, y):
                if isinstance(x, dict) and isinstance(y, dict) and "__enum__" in x and "__enum__" in y:
                    return x["__enum__"] == y["__enum__"] and x["variant"] == y["variant"]
                return x == y
            ops = {
                "-": lambda: a - b, "*": lambda: a * b,
                "/": lambda: a // b, "%": lambda: a % b,
                "&": lambda: a & b, "|": lambda: a | b, "^": lambda: a ^ b,
                "<<": lambda: a << b, ">>": lambda: a >> b,
                "==": lambda: _eq(a, b), "!=": lambda: not _eq(a, b),
                "<": lambda: a < b, "<=": lambda: a <= b,
                ">": lambda: a > b, ">=": lambda: a >= b,
                "&&": lambda: bool(a and b), "||": lambda: bool(a or b),
            }
            if e.op in ("/", "%") and b == 0:
                raise SealError("runtime: division by zero")
            try:
                return ops[e.op]()
            except (TypeError, ValueError) as ex:
                raise SealError(f"runtime: invalid operands for {e.op}: {ex}")
        if isinstance(e, ArrayLit):
            return [self.eval(el, env) for el in e.elements]
        if isinstance(e, Index):
            arr = self.eval(e.array, env)
            idx = self.eval(e.index, env)
            if not isinstance(idx, int):
                raise SealError("runtime: array index must be integer")
            if isinstance(arr, dict) and arr.get("__slice__"):
                data = arr.get("data")
                if not isinstance(data, list):
                    raise SealError("runtime: slice has no indexable data")
                off = arr.get("off", 0)
                if idx < 0 or idx >= arr["len"]:
                    raise SealError(f"runtime: slice index {idx} out of bounds")
                return data[off + idx]
            if not isinstance(arr, list):
                raise SealError("runtime: indexing non-array")
            if idx < 0 or idx >= len(arr):
                raise SealError(f"runtime: array index {idx} out of bounds (len={len(arr)})")
            return arr[idx]
        if isinstance(e, Field):
            # Enum.Variant: Color.Red (unit)
            if isinstance(e.object, Name) and e.object.value in self.enums:
                variants = self.enums[e.object.value].variants
                vnames = {v[0] if isinstance(v, tuple) else v for v in variants}
                if e.name not in vnames:
                    raise SealError(f"runtime: unknown variant {e.object.value}.{e.name}")
                return {"__enum__": e.object.value, "variant": e.name, "payload": None}
            obj = self.eval(e.object, env)
            # tuple index
            if isinstance(obj, tuple):
                try:
                    idx = int(e.name)
                except ValueError:
                    raise SealError(f"runtime: invalid tuple index {e.name!r}")
                if idx < 0 or idx >= len(obj):
                    raise SealError(f"runtime: tuple index {idx} out of bounds")
                return obj[idx]
            if not isinstance(obj, dict) or "__struct__" not in obj:
                raise SealError("runtime: field access on non-struct")
            if e.name not in obj:
                raise SealError(f"runtime: struct has no field {e.name!r}")
            return obj[e.name]
        if isinstance(e, TupleLit):
            return tuple(self.eval(el, env) for el in e.elements)
        if isinstance(e, ModuleAccess):
            # treat as function reference
            mangled = f"{e.module}_{e.name}"
            if self.resolve_fn(mangled):
                return FuncRefValue(mangled)
            raise SealError(f"runtime: unknown module member {e.module}::{e.name}")
        if isinstance(e, StructLit):
            if e.name not in self.structs:
                raise SealError(f"runtime: unknown struct {e.name}")
            inst = {"__struct__": e.name}
            for fname, fexpr in e.fields:
                inst[fname] = self.eval(fexpr, env)
            return inst
        if isinstance(e, Range):
            start = self.eval(e.start, env)
            end = self.eval(e.end, env)
            if not isinstance(start, int) or not isinstance(end, int):
                raise SealError("runtime: range bounds must be integers")
            return list(range(start, end))
        raise SealError("runtime: unsupported expression")

    def exec_body(self, body: list[Stmt], env: dict):
        for s in body:
            self.steps += 1
            if self.steps > 1_000_000:
                raise SealError("runtime: instruction limit exceeded")
            if isinstance(s, Let):
                env[s.name] = self.eval(s.expr, env)
            elif isinstance(s, Assign):
                if s.name not in env:
                    raise SealError(f"runtime: undefined variable {s.name}")
                env[s.name] = self.eval(s.expr, env)
            elif isinstance(s, IndexAssign):
                arr = self.eval(s.array, env)
                idx = self.eval(s.index, env)
                val = self.eval(s.value, env)
                if not isinstance(arr, list):
                    raise SealError("runtime: indexing non-array")
                if not isinstance(idx, int):
                    raise SealError("runtime: array index must be integer")
                if idx < 0 or idx >= len(arr):
                    raise SealError(f"runtime: array index {idx} out of bounds")
                arr[idx] = val
            elif isinstance(s, FieldAssign):
                obj = self.eval(s.object, env)
                val = self.eval(s.value, env)
                if not isinstance(obj, dict) or "__struct__" not in obj:
                    raise SealError("runtime: field assignment on non-struct")
                if s.name not in obj:
                    raise SealError(f"runtime: struct has no field {s.name!r}")
                obj[s.name] = val
            elif isinstance(s, Print):
                v = self.eval(s.expr, env)
                if isinstance(v, dict) and "__struct__" in v:
                    fields = {k: val for k, val in v.items() if k != "__struct__"}
                    print(f"{v['__struct__']}{fields}")
                elif isinstance(v, dict) and "__enum__" in v:
                    if v.get("payload") is not None:
                        print(f"{v['__enum__']}.{v['variant']}({v['payload']!r})")
                    else:
                        print(f"{v['__enum__']}.{v['variant']}")
                elif isinstance(v, tuple):
                    print("(" + ", ".join(repr(x) for x in v) + ")")
                else:
                    print(v)
            elif isinstance(s, Return):
                raise ReturnSignal(None if s.expr is None else self.eval(s.expr, env))
            elif isinstance(s, If):
                branch = s.then_body if self.eval(s.condition, env) else s.else_body
                self.exec_body(branch, env)
            elif isinstance(s, While):
                while self.eval(s.condition, env):
                    try:
                        self.exec_body(s.body, env)
                    except BreakSignal:
                        break
                    except ContinueSignal:
                        continue
            elif isinstance(s, For):
                iterable = self.eval(s.iterable, env)
                if isinstance(iterable, dict) and iterable.get("__map__"):
                    items = list(iterable["data"].keys())
                elif isinstance(iterable, dict) and iterable.get("__set__"):
                    items = list(iterable["data"])
                elif isinstance(iterable, dict) and iterable.get("__buf__"):
                    items = list(iterable["data"])
                elif isinstance(iterable, list):
                    items = iterable
                else:
                    raise SealError("runtime: for-loop requires array, range, map, set, or vector")
                for item in items:
                    env[s.var] = item
                    try:
                        self.exec_body(s.body, env)
                    except BreakSignal:
                        break
                    except ContinueSignal:
                        continue
            elif isinstance(s, Break):
                raise BreakSignal()
            elif isinstance(s, Continue):
                raise ContinueSignal()
            elif isinstance(s, FnDecl):
                self.local_funcs[s.function.name] = s.function
            elif isinstance(s, Unsafe):
                self.exec_body(s.body, env)
            elif isinstance(s, Match):
                val = self.eval(s.expr, env)
                if not (isinstance(val, dict) and "__enum__" in val):
                    raise SealError("runtime: match requires an enum value")
                matched = False
                for arm in s.arms:
                    if arm.variant == val["variant"]:
                        if arm.binding is not None:
                            env[arm.binding] = val.get("payload")
                        self.exec_body(arm.body, env)
                        matched = True
                        break
                if not matched:
                    raise SealError(f"runtime: non-exhaustive match for {val['variant']}")
            elif isinstance(s, ExprStmt):
                self.eval(s.expr, env)

# ---------- C code generation ----------
C_TYPE = {
    "Int": "long long",
    "i8": "int8_t", "i16": "int16_t", "i32": "int32_t", "i64": "int64_t", "isize": "intptr_t",
    "u8": "uint8_t", "u16": "uint16_t", "u32": "uint32_t", "u64": "uint64_t", "usize": "uintptr_t",
    "Bool": "int",
    "String": "const char*",
    "Unit": "void",
    "Any": "long long",
    "Array": "long long*",
    "Ptr": "void*",
    "Tuple": "long long*",  # simplified
}

_C_RESERVED = {
    "auto", "break", "case", "char", "const", "continue", "default", "do",
    "double", "else", "enum", "extern", "float", "for", "goto", "if",
    "inline", "int", "long", "register", "restrict", "return", "short",
    "signed", "sizeof", "static", "struct", "switch", "typedef", "union",
    "unsigned", "void", "volatile", "while", "_Bool", "_Complex", "_Imaginary",
    "bool", "true", "false",
    "printf", "scanf", "malloc", "free", "NULL", "stdin", "stdout", "stderr",
}

def _c_ident(name: str) -> str:
    # Only mangle C keywords / known conflicts — keep user export names stable
    if name in _C_RESERVED:
        return f"seal_{name}"
    return name

def _c_escape(s: str) -> str:
    out = []
    for ch in s:
        if ch == "\\": out.append("\\\\")
        elif ch == '"': out.append('\\"')
        elif ch == "\n": out.append("\\n")
        elif ch == "\t": out.append("\\t")
        elif ord(ch) < 32: out.append(f"\\x{ord(ch):02x}")
        else: out.append(ch)
    return "".join(out)

# Builtins the interpreter implements but the C backend does not.
# Calling one natively raises a clean SealError (below) instead of
# emitting a call to an undeclared C function, which used to fail
# confusingly inside gcc.
INTERP_ONLY_BUILTINS = frozenset({
    "assert", "assert_eq", "dir_list", "map_keys", "mem_leaks",
    "mem_stats", "mem_track", "set_items", "slice", "str_join",
    "str_split", "try_file_open",
})


class CGenerator:
    def __init__(self, program: Program):
        self.program = program
        self.funcs = {f.name: f for f in program.functions}
        self.structs = {s.name: s for s in program.structs}
        self.enums = {e.name for e in program.enums}
        self.lines: list[str] = []
        self.indent = 0
        self.temp = 0
        # nested functions collected as (mangled_name, Function)
        self.nested: list[tuple[str, Function]] = []
        self.nested_map: dict[str, str] = {}  # short name → mangled C name
        self.local_types: dict[str, str] = {}  # C local name → rough type
        self._collect_nested()

    def _collect_nested(self):
        def walk_stmts(stmts, prefix: str):
            for s in stmts:
                if isinstance(s, FnDecl):
                    mangled = f"{prefix}_{s.function.name}"
                    self.nested.append((mangled, s.function))
                    self.nested_map[s.function.name] = mangled
                    self.funcs[s.function.name] = s.function
                    self.funcs[mangled] = s.function
                    walk_stmts(s.function.body, mangled)
                elif isinstance(s, If):
                    walk_stmts(s.then_body, prefix)
                    walk_stmts(s.else_body, prefix)
                elif isinstance(s, While):
                    walk_stmts(s.body, prefix)
                elif isinstance(s, For):
                    walk_stmts(s.body, prefix)
                elif isinstance(s, Unsafe):
                    walk_stmts(s.body, prefix)
                elif isinstance(s, Match):
                    for arm in s.arms:
                        walk_stmts(arm.body, prefix)
        for f in self.program.functions:
            walk_stmts(f.body, f.name)

    def _c_fn_name(self, name: str) -> str:
        """Resolve short or nested function name to C symbol."""
        if name in self.nested_map:
            return _c_ident(self.nested_map[name])
        return _c_ident(name)

    def _c_sizeof_type_from_expr(self, e: Expr) -> str:
        # Prefer type-name Names: size_of(i32) style if Name matches a type
        if isinstance(e, Name) and (e.value in C_TYPE or e.value in self.structs or e.value.lstrip("*") in C_TYPE):
            return self._c_type(e.value)
        if isinstance(e, Name):
            # size_of(local): use the local's real C type when known instead
            # of silently assuming long long (wrong for structs, buffers, ...).
            t = self.local_types.get(e.value)
            if t and "(*)" not in t:
                return t
        if isinstance(e, Literal):
            if isinstance(e.value, bool): return "int"
            if isinstance(e.value, int): return "long long"
            if isinstance(e.value, str): return "const char*"
        return "long long"

    def _c_sizeof_expr(self, e: Expr) -> str:
        return f"sizeof({self._c_sizeof_type_from_expr(e)})"

    def emit(self, s: str = ""):
        self.lines.append("    " * self.indent + s)

    def fresh(self, prefix="t"):
        self.temp += 1
        return f"{prefix}{self.temp}"

    def generate(self) -> str:
        self.lines = []
        self.emit(f"/* SEAL_SOURCEMAP: generated by sealc {SEAL_VERSION} */")
        self._header()
        self._runtime()
        self._struct_defs()
        # extern FFI — skip libc symbols already declared by our headers
        _LIBC_KNOWN = {
            "memcpy", "memset", "memmove", "memcmp", "malloc", "calloc", "realloc",
            "free", "puts", "printf", "strlen", "strcmp", "exit", "abort", "write", "read",
        }
        for ex in self.program.externs:
            self.funcs[ex.name] = Function(ex.name, ex.params, ex.return_type, [])
            if ex.name in _LIBC_KNOWN:
                continue  # provided by string.h / stdlib.h / stdio.h
            ret = self._c_type(ex.return_type)
            params = ", ".join(f"{self._c_type(p.type_name)} {_c_ident(p.name)}" for p in ex.params) or "void"
            self.emit(f"extern {ret} {_c_ident(ex.name)}({params});")
        if any(ex.name not in _LIBC_KNOWN for ex in self.program.externs):
            self.emit()
        # forward declarations: top-level + nested
        for f in self.program.functions:
            if f.name == "main":
                continue
            ret = self._c_type(f.return_type)
            params = ", ".join(f"{self._c_type(p.type_name)} {_c_ident(p.name)}" for p in f.params) or "void"
            self.emit(f"{ret} {_c_ident(f.name)}({params});")
        for mangled, nf in self.nested:
            ret = self._c_type(nf.return_type)
            params = ", ".join(f"{self._c_type(p.type_name)} {_c_ident(p.name)}" for p in nf.params) or "void"
            self.emit(f"static {ret} {_c_ident(mangled)}({params});")
        self.emit()
        # definitions: nested first, then top-level
        for mangled, nf in self.nested:
            self._emit_function(nf, c_name=mangled, static=True)
        for f in self.program.functions:
            self._function(f)
        return "\n".join(self.lines) + "\n"

    def _c_type(self, t: str) -> str:
        # pointer types: *i32 → int32_t*, **u8 → uint8_t**
        if t.startswith("*"):
            stars = len(t) - len(t.lstrip("*"))
            base = t.lstrip("*")
            return self._c_type(base) + ("*" * stars)
        if t in self.structs:
            return f"struct {_c_ident(t)}"
        return C_TYPE.get(t, "long long")

    def _header(self):
        self.emit(f"/* Generated by SEAL {SEAL_VERSION} — systems build */")
        self.emit("#define _GNU_SOURCE")
        self.emit("#include <stdio.h>")
        self.emit("#include <stdlib.h>")
        self.emit("#include <string.h>")
        self.emit("#include <ctype.h>")
        self.emit("#include <errno.h>")
        self.emit("#include <sys/socket.h>")
        self.emit("#include <netinet/in.h>")
        self.emit("#include <arpa/inet.h>")
        self.emit("#include <netdb.h>")
        self.emit("#include <unistd.h>")
        self.emit("#include <fcntl.h>")
        self.emit("#include <sys/wait.h>")
        self.emit("#include <sys/stat.h>")
        self.emit("#include <unistd.h>")
        self.emit("#include <stdlib.h>")
        self.emit("#include <stdbool.h>")
        self.emit("#include <stdint.h>")
        self.emit("#include <stddef.h>")
        self.emit("#include <pthread.h>")
        self.emit("#include <unistd.h>")
        self.emit("#include <time.h>")
        self.emit()

    def _runtime(self):
        self.emit("static void seal_print_int(long long v) { printf(\"%lld\\n\", v); }")
        self.emit("static void seal_print_bool(int v) { printf(\"%s\\n\", v ? \"true\" : \"false\"); }")
        self.emit("static void seal_print_str(const char *v) { printf(\"%s\\n\", v ? v : \"\"); }")
        self.emit("static void seal_print_unit(void) { printf(\"()\\n\"); }")
        self.emit("static long long seal_len(long long *arr, long long n) { (void)arr; return n; }")
        self.emit("")
        self.emit("typedef struct { long long *data; long long len; long long cap; } seal_buf;")
        self.emit("static seal_buf seal_buf_new(long long cap) {")
        self.emit("    seal_buf b; b.len = 0; b.cap = cap > 0 ? cap : 0;")
        self.emit("    b.data = b.cap ? (long long*)malloc(sizeof(long long) * (size_t)b.cap) : NULL;")
        self.emit("    return b;")
        self.emit("}")
        self.emit("static long long seal_buf_len(seal_buf b) { return b.len; }")
        self.emit("static long long seal_buf_cap(seal_buf b) { return b.cap; }")
        self.emit("static long long seal_buf_push(seal_buf *b, long long v) {")
        self.emit("    if (b->len >= b->cap) {")
        self.emit("        long long nc = b->cap ? b->cap * 2 : 4;")
        self.emit("        b->data = (long long*)realloc(b->data, sizeof(long long) * (size_t)nc);")
        self.emit("        b->cap = nc;")
        self.emit("    }")
        self.emit("    b->data[b->len++] = v; return b->len;")
        self.emit("}")
        self.emit("static long long seal_buf_get(seal_buf b, long long i) { return b.data[i]; }")
        self.emit("static long long seal_buf_set(seal_buf b, long long i, long long v) { b.data[i] = v; return v; }")
        self.emit("static void seal_buf_free(seal_buf *b) { free(b->data); b->data = NULL; b->len = b->cap = 0; }")
        self.emit("")
        self.emit("typedef struct { int is_str; long long i; const char *s; } seal_val;")
        self.emit("typedef struct { const char **keys; seal_val *vals; long long len; long long cap; } seal_map;")
        self.emit("static seal_map seal_map_new(void) { seal_map m; m.keys = NULL; m.vals = NULL; m.len = 0; m.cap = 0; return m; }")
        self.emit("static inline long long seal_map_find(seal_map *m, const char *k) {")
        self.emit("    for (long long i = 0; i < m->len; i++) if (strcmp(m->keys[i], k) == 0) return i; return -1;")
        self.emit("}")
        self.emit("static void seal_map_grow(seal_map *m) {")
        self.emit("    if (m->len < m->cap) return; long long nc = m->cap ? m->cap * 2 : 4;")
        self.emit("    m->keys = (const char**)realloc((void*)m->keys, sizeof(char*)*(size_t)nc);")
        self.emit("    m->vals = (seal_val*)realloc(m->vals, sizeof(seal_val)*(size_t)nc); m->cap = nc;")
        self.emit("}")
        self.emit("static long long seal_map_set(seal_map *m, const char *k, long long v) {")
        self.emit("    long long i = seal_map_find(m, k); seal_val val; val.is_str = 0; val.i = v; val.s = NULL;")
        self.emit("    if (i >= 0) { m->vals[i] = val; return v; }")
        self.emit("    seal_map_grow(m); m->keys[m->len] = k; m->vals[m->len] = val; m->len++; return v;")
        self.emit("}")
        self.emit("static const char* seal_map_set_str(seal_map *m, const char *k, const char *v) {")
        self.emit("    long long i = seal_map_find(m, k); seal_val val; val.is_str = 1; val.i = 0; val.s = v ? v : \"\";")
        self.emit("    if (i >= 0) { m->vals[i] = val; return val.s; }")
        self.emit("    seal_map_grow(m); m->keys[m->len] = k; m->vals[m->len] = val; m->len++; return val.s;")
        self.emit("}")
        self.emit("static long long seal_map_get(seal_map m, const char *k) {")
        self.emit("    long long i = seal_map_find(&m, k); if (i < 0) return 0;")
        self.emit("    return m.vals[i].is_str ? 0 : m.vals[i].i;")
        self.emit("}")
        self.emit("static const char* seal_map_get_str(seal_map m, const char *k) {")
        self.emit("    long long i = seal_map_find(&m, k); if (i < 0) return \"\";")
        self.emit("    return m.vals[i].is_str ? (m.vals[i].s ? m.vals[i].s : \"\") : \"\";")
        self.emit("}")
        self.emit("static inline int seal_map_has(seal_map m, const char *k) { return seal_map_find(&m, k) >= 0; }")
        self.emit("static long long seal_map_len(seal_map m) { return m.len; }")
        self.emit("static void seal_map_clear(seal_map *m) { if (m) m->len = 0; }")
        self.emit("typedef struct { long long *items; long long len; long long cap; } seal_set;")
        self.emit("static seal_set seal_set_new(void) { seal_set s; s.items = NULL; s.len = 0; s.cap = 0; return s; }")
        self.emit("static int seal_set_has(seal_set s, long long v) { for (long long i = 0; i < s.len; i++) if (s.items[i] == v) return 1; return 0; }")
        self.emit("static long long seal_set_add(seal_set *s, long long v) {")
        self.emit("    if (seal_set_has(*s, v)) return s->len;")
        self.emit("    if (s->len >= s->cap) { long long nc = s->cap ? s->cap * 2 : 4;")
        self.emit("        s->items = (long long*)realloc(s->items, sizeof(long long)*(size_t)nc); s->cap = nc; }")
        self.emit("    s->items[s->len++] = v; return s->len;")
        self.emit("}")
        self.emit("static long long seal_set_len(seal_set s) { return s.len; }")
        self.emit("")
        self.emit("static pthread_mutex_t* seal_mutex_new(void) {")
        self.emit("    pthread_mutex_t *m = (pthread_mutex_t*)malloc(sizeof(pthread_mutex_t));")
        self.emit("    pthread_mutex_init(m, NULL); return m;")
        self.emit("}")
        self.emit("static void seal_mutex_lock(pthread_mutex_t *m) { pthread_mutex_lock(m); }")
        self.emit("static void seal_mutex_unlock(pthread_mutex_t *m) { pthread_mutex_unlock(m); }")
        self.emit("typedef void (*seal_thread_fn)(void);")
        self.emit("static void* seal_thread_entry(void *p) { seal_thread_fn f = (seal_thread_fn)p; f(); return NULL; }")
        self.emit("static pthread_t* seal_thread_spawn(seal_thread_fn f) {")
        self.emit("    pthread_t *t = (pthread_t*)malloc(sizeof(pthread_t));")
        self.emit("    pthread_create(t, NULL, seal_thread_entry, (void*)f); return t;")
        self.emit("}")
        self.emit("static long long seal_thread_join(pthread_t *t) { pthread_join(*t, NULL); free(t); return 0; }")
        self.emit("static void seal_thread_sleep_ms(long long ms) {")
        self.emit("    if (ms > 0) { struct timespec ts; ts.tv_sec = ms/1000; ts.tv_nsec = (ms%1000)*1000000L; nanosleep(&ts, NULL); }")
        self.emit("}")
        self.emit("")
        self.emit("static FILE* seal_file_open(const char *path, const char *mode) {")
        self.emit("    FILE *f = fopen(path, mode);")
        self.emit("    if (!f) { fprintf(stderr, \"sealc: file_open failed: %s\\n\", path); exit(1); }")
        self.emit("    return f;")
        self.emit("}")
        self.emit("static const char* seal_file_read(FILE *f, long long n) {")
        self.emit("    static char buf[1 << 20];")
        self.emit("    if (n < 0) n = 0;")
        self.emit("    if (n > (long long)sizeof(buf) - 1) n = (long long)sizeof(buf) - 1;")
        self.emit("    size_t got = fread(buf, 1, (size_t)n, f);")
        self.emit("    buf[got] = '\\0';")
        self.emit("    return buf;")
        self.emit("}")
        self.emit("static long long seal_file_write(FILE *f, const char *s) {")
        self.emit("    size_t n = strlen(s);")
        self.emit("    return (long long)fwrite(s, 1, n, f);")
        self.emit("}")
        self.emit("static void seal_file_close(FILE *f) { if (f) fclose(f); }")
        self.emit("static int seal_file_exists(const char *path) {")
        self.emit("    FILE *f = fopen(path, \"r\"); if (f) { fclose(f); return 1; } return 0;")
        self.emit("}")
        self.emit("")
        # --- strings + try I/O (1.2 native parity) ---
        self.emit("typedef struct { int ok; const char *msg; char *data; long long n; } seal_result;")
        self.emit("static char _seal_str_buf[1 << 20];")
        self.emit("static const char* seal_str_slice(const char *s, long long start, long long end) {")
        self.emit("    if (!s) s = \"\"; long long n = (long long)strlen(s);")
        self.emit("    if (start < 0) start = 0; if (end > n) end = n; if (end < start) end = start;")
        self.emit("    long long len = end - start; if (len > (long long)sizeof(_seal_str_buf) - 1) len = sizeof(_seal_str_buf) - 1;")
        self.emit("    memcpy(_seal_str_buf, s + start, (size_t)len); _seal_str_buf[len] = 0; return _seal_str_buf;")
        self.emit("}")
        self.emit("static int seal_str_contains(const char *s, const char *sub) { return s && sub && strstr(s, sub) != NULL; }")
        self.emit("static int seal_str_starts_with(const char *s, const char *sub) {")
        self.emit("    if (!s || !sub) return 0; size_t n = strlen(sub); return strncmp(s, sub, n) == 0;")
        self.emit("}")
        self.emit("static int seal_str_ends_with(const char *s, const char *sub) {")
        self.emit("    if (!s || !sub) return 0; size_t ns = strlen(s), nsub = strlen(sub);")
        self.emit("    if (nsub > ns) return 0; return strcmp(s + (ns - nsub), sub) == 0;")
        self.emit("}")
        self.emit("static long long seal_str_byte(const char *s, long long i) {")
        self.emit("    if (!s || i < 0 || i >= (long long)strlen(s)) return -1; return (unsigned char)s[i];")
        self.emit("}")
        self.emit("static const char* seal_str_concat(const char *a, const char *b) {")
        self.emit("    if (!a) a = \"\"; if (!b) b = \"\"; size_t na = strlen(a), nb = strlen(b);")
        self.emit("    char *out = (char*)malloc(na + nb + 1); if (!out) return \"\";")
        self.emit("    memcpy(out, a, na); memcpy(out + na, b, nb + 1); return out;")
        self.emit("}")
        self.emit("static const char* seal_str_upper(const char *s) {")
        self.emit("    if (!s) s = \"\"; size_t n = strlen(s); if (n > sizeof(_seal_str_buf)-1) n = sizeof(_seal_str_buf)-1;")
        self.emit("    for (size_t i = 0; i < n; i++) _seal_str_buf[i] = (char)toupper((unsigned char)s[i]); _seal_str_buf[n]=0; return _seal_str_buf;")
        self.emit("}")
        self.emit("static const char* seal_str_lower(const char *s) {")
        self.emit("    if (!s) s = \"\"; size_t n = strlen(s); if (n > sizeof(_seal_str_buf)-1) n = sizeof(_seal_str_buf)-1;")
        self.emit("    for (size_t i = 0; i < n; i++) _seal_str_buf[i] = (char)tolower((unsigned char)s[i]); _seal_str_buf[n]=0; return _seal_str_buf;")
        self.emit("}")
        self.emit("static const char* seal_str_trim(const char *s) {")
        self.emit("    if (!s) return \"\"; while (*s && isspace((unsigned char)*s)) s++;")
        self.emit("    size_t n = strlen(s); while (n > 0 && isspace((unsigned char)s[n-1])) n--;")
        self.emit("    if (n > sizeof(_seal_str_buf)-1) n = sizeof(_seal_str_buf)-1;")
        self.emit("    memcpy(_seal_str_buf, s, n); _seal_str_buf[n]=0; return _seal_str_buf;")
        self.emit("}")
        self.emit("static const char* seal_str_format(const char *fmt, const char *arg) {")
        self.emit("    if (!fmt) fmt = \"\"; if (!arg) arg = \"\";")
        self.emit("    const char *p = strstr(fmt, \"{}\");")
        self.emit("    if (!p) { snprintf(_seal_str_buf, sizeof(_seal_str_buf), \"%s\", fmt); return _seal_str_buf; }")
        self.emit("    long long pre = (long long)(p - fmt);")
        self.emit("    snprintf(_seal_str_buf, sizeof(_seal_str_buf), \"%.*s%s%s\", (int)pre, fmt, arg, p+2);")
        self.emit("    return _seal_str_buf;")
        self.emit("}")
        self.emit("static const char* seal_str_format_i(const char *fmt, long long arg) {")
        self.emit("    char num[64]; snprintf(num, sizeof(num), \"%lld\", arg); return seal_str_format(fmt, num);")
        self.emit("}")
        self.emit("static const char* seal_str_replace(const char *s, const char *old, const char *neu) {")
        self.emit("    if (!s) s = \"\"; if (!old || !*old) { snprintf(_seal_str_buf, sizeof(_seal_str_buf), \"%s\", s); return _seal_str_buf; }")
        self.emit("    if (!neu) neu = \"\"; _seal_str_buf[0]=0; const char *cur = s; char *out = _seal_str_buf;")
        self.emit("    size_t left = sizeof(_seal_str_buf)-1, olen = strlen(old), nlen = strlen(neu);")
        self.emit("    while (*cur && left > 0) { const char *f = strstr(cur, old); if (!f) { snprintf(out, left+1, \"%s\", cur); break; }")
        self.emit("      size_t chunk = (size_t)(f-cur); if (chunk > left) chunk = left; memcpy(out, cur, chunk); out+=chunk; left-=chunk;")
        self.emit("      if (nlen > left) nlen = left; memcpy(out, neu, nlen); out+=nlen; left-=nlen; *out=0; cur = f+olen; }")
        self.emit("    return _seal_str_buf;")
        self.emit("}")
        self.emit("static seal_result seal_try_read_to_string(const char *path) {")
        self.emit("    seal_result r; r.ok = 0; r.msg = \"\"; r.data = NULL; r.n = 0;")
        self.emit("    FILE *f = fopen(path, \"r\"); if (!f) { r.msg = strerror(errno); return r; }")
        self.emit("    static char buf[1 << 20]; size_t got = fread(buf, 1, sizeof(buf)-1, f); fclose(f); buf[got]=0;")
        self.emit("    r.ok = 1; r.data = buf; r.n = (long long)got; return r;")
        self.emit("}")
        self.emit("static seal_result seal_try_write_string(const char *path, const char *data) {")
        self.emit("    seal_result r; r.ok = 0; r.msg = \"\"; r.data = NULL; r.n = 0;")
        self.emit("    if (!data) data = \"\"; FILE *f = fopen(path, \"w\"); if (!f) { r.msg = strerror(errno); return r; }")
        self.emit("    size_t n = fwrite(data, 1, strlen(data), f); fclose(f);")
        self.emit("    r.ok = 1; r.n = (long long)n; return r;")
        self.emit("}")
        self.emit("/* --- native TCP (1.6) --- */")
        self.emit("static seal_result seal_tcp_connect(const char *host, long long port) {")
        self.emit("    seal_result r; r.ok = 0; r.msg = \"\"; r.data = NULL; r.n = -1;")
        self.emit("    char portstr[16]; snprintf(portstr, sizeof(portstr), \"%lld\", port);")
        self.emit("    struct addrinfo hints; memset(&hints, 0, sizeof(hints));")
        self.emit("    hints.ai_family = AF_UNSPEC; hints.ai_socktype = SOCK_STREAM;")
        self.emit("    struct addrinfo *res = NULL;")
        self.emit("    int gai = getaddrinfo(host, portstr, &hints, &res);")
        self.emit("    if (gai != 0) { r.msg = (char*)gai_strerror(gai); return r; }")
        self.emit("    int fd = -1;")
        self.emit("    for (struct addrinfo *p = res; p; p = p->ai_next) {")
        self.emit("        fd = socket(p->ai_family, p->ai_socktype, p->ai_protocol);")
        self.emit("        if (fd < 0) continue;")
        self.emit("        if (connect(fd, p->ai_addr, p->ai_addrlen) == 0) break;")
        self.emit("        close(fd); fd = -1;")
        self.emit("    }")
        self.emit("    freeaddrinfo(res);")
        self.emit("    if (fd < 0) { r.msg = strerror(errno); return r; }")
        self.emit("    r.ok = 1; r.n = fd; return r;")
        self.emit("}")
        self.emit("static seal_result seal_tcp_listen(long long port) {")
        self.emit("    seal_result r; r.ok = 0; r.msg = \"\"; r.data = NULL; r.n = -1;")
        self.emit("    int fd = socket(AF_INET, SOCK_STREAM, 0);")
        self.emit("    if (fd < 0) { r.msg = strerror(errno); return r; }")
        self.emit("    int yes = 1; setsockopt(fd, SOL_SOCKET, SO_REUSEADDR, &yes, sizeof(yes));")
        self.emit("    struct sockaddr_in addr; memset(&addr, 0, sizeof(addr));")
        self.emit("    addr.sin_family = AF_INET; addr.sin_addr.s_addr = htonl(INADDR_ANY);")
        self.emit("    addr.sin_port = htons((uint16_t)port);")
        self.emit("    if (bind(fd, (struct sockaddr*)&addr, sizeof(addr)) < 0) { r.msg = strerror(errno); close(fd); return r; }")
        self.emit("    if (listen(fd, 8) < 0) { r.msg = strerror(errno); close(fd); return r; }")
        self.emit("    r.ok = 1; r.n = fd; return r;")
        self.emit("}")
        self.emit("static seal_result seal_tcp_accept(long long listen_fd) {")
        self.emit("    seal_result r; r.ok = 0; r.msg = \"\"; r.data = NULL; r.n = -1;")
        self.emit("    int fd = accept((int)listen_fd, NULL, NULL);")
        self.emit("    if (fd < 0) { r.msg = strerror(errno); return r; }")
        self.emit("    r.ok = 1; r.n = fd; return r;")
        self.emit("}")
        self.emit("static long long seal_tcp_send(long long fd, const char *data) {")
        self.emit("    if (!data) data = \"\"; size_t n = strlen(data);")
        self.emit("    ssize_t w = send((int)fd, data, n, 0); return w < 0 ? -1 : (long long)w;")
        self.emit("}")
        self.emit("static const char* seal_tcp_recv(long long fd, long long maxn) {")
        self.emit("    static char buf[1 << 20];")
        self.emit("    if (maxn < 0) maxn = 0; if (maxn > (long long)sizeof(buf)-1) maxn = sizeof(buf)-1;")
        self.emit("    ssize_t got = recv((int)fd, buf, (size_t)maxn, 0);")
        self.emit("    if (got < 0) { buf[0]=0; return buf; }")
        self.emit("    buf[got]=0; return buf;")
        self.emit("}")
        self.emit("static void seal_tcp_close(long long fd) { if (fd >= 0) close((int)fd); }")
        self.emit("/* --- native HTTP (2.1) --- */")
        self.emit("static seal_result seal_http_get(const char *url) {")
        self.emit("    seal_result r; r.ok = 0; r.msg = \"\"; r.data = NULL; r.n = 0;")
        self.emit("    if (!url || strncmp(url, \"http://\", 7) != 0) { r.msg = \"only http:// supported natively\"; return r; }")
        self.emit("    const char *hoststart = url + 7;")
        self.emit("    const char *slash = strchr(hoststart, '/');")
        self.emit("    char host[256]; char path[1024];")
        self.emit("    if (slash) { size_t hlen = (size_t)(slash - hoststart); if (hlen > sizeof(host)-1) hlen = sizeof(host)-1; memcpy(host, hoststart, hlen); host[hlen]=0; snprintf(path, sizeof(path), \"%s\", slash); }")
        self.emit("    else { snprintf(host, sizeof(host), \"%s\", hoststart); snprintf(path, sizeof(path), \"/\"); }")
        self.emit("    char *portstr = \"80\";")
        self.emit("    char hostonly[256]; snprintf(hostonly, sizeof(hostonly), \"%s\", host);")
        self.emit("    char *colon = strchr(hostonly, ':'); if (colon) { *colon = 0; portstr = colon + 1; }")
        self.emit("    struct addrinfo hints; memset(&hints, 0, sizeof(hints)); hints.ai_family = AF_UNSPEC; hints.ai_socktype = SOCK_STREAM;")
        self.emit("    struct addrinfo *res = NULL; int gai = getaddrinfo(hostonly, portstr, &hints, &res);")
        self.emit("    if (gai != 0) { r.msg = (char*)gai_strerror(gai); return r; }")
        self.emit("    int fd = -1; for (struct addrinfo *p = res; p; p = p->ai_next) { fd = socket(p->ai_family, p->ai_socktype, p->ai_protocol); if (fd < 0) continue; if (connect(fd, p->ai_addr, p->ai_addrlen) == 0) break; close(fd); fd = -1; }")
        self.emit("    freeaddrinfo(res); if (fd < 0) { r.msg = strerror(errno); return r; }")
        self.emit("    char req[2048]; snprintf(req, sizeof(req), \"GET %s HTTP/1.0\\r\\nHost: %s\\r\\nConnection: close\\r\\n\\r\\n\", path, hostonly);")
        self.emit("    send(fd, req, strlen(req), 0);")
        self.emit("    static char buf[1 << 20]; size_t got = 0;")
        self.emit("    while (got < sizeof(buf)-1) { ssize_t n = recv(fd, buf + got, sizeof(buf)-1-got, 0); if (n <= 0) break; got += (size_t)n; }")
        self.emit("    buf[got] = 0; close(fd);")
        self.emit("    char *body = strstr(buf, \"\\r\\n\\r\\n\"); if (body) body += 4; else body = buf;")
        self.emit("    r.ok = 1; r.data = body; r.n = (long long)strlen(body); return r;")
        self.emit("}")
        self.emit("/* --- process / env / time (1.7) --- */")
        self.emit("static long long seal_time_now(void) { return (long long)time(NULL); }")
        self.emit("static long long seal_time_now_ms(void) {")
        self.emit("    struct timespec ts; clock_gettime(CLOCK_REALTIME, &ts);")
        self.emit("    return (long long)ts.tv_sec * 1000 + ts.tv_nsec / 1000000;")
        self.emit("}")
        self.emit("static const char* seal_env_get(const char *key) {")
        self.emit("    const char *v = getenv(key); return v ? v : \"\";")
        self.emit("}")
        self.emit("static int seal_dir_create(const char *path) {")
        self.emit("    if (!path) return 0;")
        self.emit("    return mkdir(path, 0755) == 0 || errno == EEXIST;")
        self.emit("}")
        self.emit("static int seal_file_remove(const char *path) {")
        self.emit("    return path && unlink(path) == 0;")
        self.emit("}")
        self.emit("static int seal_env_set(const char *k, const char *v) {")
        self.emit("    return k && v && setenv(k, v, 1) == 0;")
        self.emit("}")
        self.emit("static int seal_path_exists(const char *path) {")
        self.emit("    struct stat st; return path && stat(path, &st) == 0;")
        self.emit("}")
        self.emit("static long long seal_process_spawn(const char *cmd) {")
        self.emit("    pid_t pid = fork();")
        self.emit("    if (pid < 0) return -1;")
        self.emit("    if (pid == 0) {")
        self.emit("        execl(\"/bin/sh\", \"sh\", \"-c\", cmd, (char*)NULL);")
        self.emit("        _exit(127);")
        self.emit("    }")
        self.emit("    return (long long)pid;")
        self.emit("}")
        self.emit("static long long seal_process_wait(long long pid) {")
        self.emit("    int status = 0;")
        self.emit("    if (waitpid((pid_t)pid, &status, 0) < 0) return -1;")
        self.emit("    if (WIFEXITED(status)) return WEXITSTATUS(status);")
        self.emit("    return -1;")
        self.emit("}")
        self.emit("static const char* seal_json_get(const char *s, const char *key) {")
        self.emit("    static char out[4096]; out[0] = 0;")
        self.emit("    if (!s || !key) return out;")
        self.emit("    char needle[256];")
        self.emit("    snprintf(needle, sizeof(needle), \"%c%s%c:\", 34, key, 34);")
        self.emit("    const char *p = strstr(s, needle); if (!p) return out;")
        self.emit("    p = strchr(p, ':'); if (!p) return out; p++;")
        self.emit("    while (*p == ' ') p++;")
        self.emit("    if (*p == 34) { p++; const char *e = strchr(p, 34);")
        self.emit("      if (e) { size_t n = (size_t)(e - p); if (n > sizeof(out)-1) n = sizeof(out)-1; memcpy(out, p, n); out[n] = 0; }")
        self.emit("    } else { size_t n = 0; while (p[n] && p[n] != ',' && p[n] != '}' && n < sizeof(out)-1) { out[n] = p[n]; n++; } out[n] = 0; }")
        self.emit("    return out;")
        self.emit("}")
        self.emit("static int seal_json_has(const char *s, const char *key) {")
        self.emit("    if (!s || !key) return 0;")
        self.emit("    char needle[256];")
        self.emit("    snprintf(needle, sizeof(needle), \"%c%s%c:\", 34, key, 34);")
        self.emit("    return strstr(s, needle) != NULL;")
        self.emit("}")
        self.emit("static const char* seal_regex_find(const char *pat, const char *s) {")
        self.emit("    static char out[1024]; out[0] = 0;")
        self.emit("    if (!pat || !s) return out;")
        self.emit("    const char *p = strstr(s, pat); if (!p) return out;")
        self.emit("    size_t n = strlen(pat); if (n > sizeof(out)-1) n = sizeof(out)-1;")
        self.emit("    memcpy(out, p, n); out[n] = 0; return out;")
        self.emit("}")
        self.emit("static long long seal_hash_fnv(const char *s) {")
        self.emit("    unsigned int h = 2166136261u;")
        self.emit("    if (!s) return 0;")
        self.emit("    for (const unsigned char *p = (const unsigned char*)s; *p; p++) { h ^= *p; h *= 16777619u; }")
        self.emit("    return (long long)h;")
        self.emit("}")
        self.emit("static int seal_regex_match(const char *pat, const char *s) { return pat && s && strstr(s, pat) != NULL; }")
        self.emit("static int seal_argc = 0; static char **seal_argv = NULL;")
        self.emit("static long long seal_args_count(void) { return (long long)seal_argc; }")
        self.emit("static const char* seal_args_get(long long i) {")
        self.emit("    if (i < 0 || i >= seal_argc || !seal_argv) return ""; return seal_argv[i];")
        self.emit("}")
        self.emit("static const char* seal_path_join(const char *a, const char *b) {")
        self.emit("    static char buf[1024]; snprintf(buf, sizeof(buf), \"%s/%s\", a ? a : \"\", b ? b : \"\"); return buf;")
        self.emit("}")
        self.emit("static seal_result seal_try_process_spawn(const char *cmd) {")
        self.emit("    seal_result r; r.ok = 0; r.msg = \"\"; r.data = NULL; r.n = -1;")
        self.emit("    pid_t pid = fork();")
        self.emit("    if (pid < 0) { r.msg = strerror(errno); return r; }")
        self.emit("    if (pid == 0) { execl(\"/bin/sh\", \"sh\", \"-c\", cmd, (char*)NULL); _exit(127); }")
        self.emit("    r.ok = 1; r.n = (long long)pid; return r;")
        self.emit("}")
        self.emit("static seal_result seal_try_process_wait(long long pid) {")
        self.emit("    seal_result r; r.ok = 0; r.msg = \"\"; r.data = NULL; r.n = -1;")
        self.emit("    int status = 0;")
        self.emit("    if (waitpid((pid_t)pid, &status, 0) < 0) { r.msg = strerror(errno); return r; }")
        self.emit("    r.ok = 1;")
        self.emit("    r.n = WIFEXITED(status) ? WEXITSTATUS(status) : -1;")
        self.emit("    return r;")
        self.emit("}")
        self.emit("static long long seal_map_get_or(seal_map m, const char *k, long long def) {")
        self.emit("    long long i = seal_map_find(&m, k); if (i < 0) return def;")
        self.emit("    return m.vals[i].is_str ? def : m.vals[i].i;")
        self.emit("}")
        self.emit()
        self.emit()

    def _struct_defs(self):
        for s in self.program.structs:
            self.emit(f"struct {_c_ident(s.name)} {{")
            self.indent += 1
            for f in s.fields:
                self.emit(f"{self._c_type(f.type_name)} {_c_ident(f.name)};")
            self.indent -= 1
            self.emit("};")
            self.emit()

    def _function(self, f: Function):
        if f.name == "main":
            self.emit("int main(int argc, char **argv) { seal_argc = argc - 1; seal_argv = argv + 1;")
            self.indent += 1
            self.local_types = {}  # locals are per-function; never leak across fns
            self._body(f.body, is_main=True)
            self.emit("return 0;")
            self.indent -= 1
            self.emit("}")
            self.emit()
            return
        self._emit_function(f, c_name=f.name, static=False)

    def _emit_function(self, f: Function, c_name: str, static: bool):
        ret = self._c_type(f.return_type)
        params = ", ".join(f"{self._c_type(p.type_name)} {_c_ident(p.name)}" for p in f.params) or "void"
        # export fn → globally visible; nested stay static
        if getattr(f, "exported", False):
            prefix = ""  # exported symbol
        elif static:
            prefix = "static "
        else:
            prefix = ""
        self.emit(f"{prefix}{ret} {_c_ident(c_name)}({params}) {{")
        self.indent += 1
        # Locals are per-function; seed with parameter types so print/concat
        # of String params (and size_of of params) see the real type.
        self.local_types = {p.name: self._c_type(p.type_name) for p in f.params}
        self._body(f.body, is_main=False, return_type=f.return_type)
        if f.return_type != "Unit":
            if f.return_type in self.structs:
                self.emit(f"return ({self._c_type(f.return_type)}){{0}};")
            else:
                self.emit("return 0;")
        self.indent -= 1
        self.emit("}")
        self.emit()

    def _body(self, body: list[Stmt], is_main: bool = False, return_type: str = "Unit"):
        for s in body:
            self._stmt(s, is_main=is_main, return_type=return_type)

    def _stmt(self, s: Stmt, is_main: bool = False, return_type: str = "Unit"):
        if isinstance(s, Let):
            ctype = self._guess_type(s.expr)
            self.local_types[s.name] = ctype
            if ctype == "long long (*)":
                self.emit(f"long long (*{_c_ident(s.name)})(long long) = {self._expr(s.expr)};")
            else:
                self.emit(f"{ctype} {_c_ident(s.name)} = {self._expr(s.expr)};")
        elif isinstance(s, Assign):
            self.emit(f"{_c_ident(s.name)} = {self._expr(s.expr)};")
        elif isinstance(s, IndexAssign):
            self.emit(f"{self._expr(s.array)}[{self._expr(s.index)}] = {self._expr(s.value)};")
        elif isinstance(s, FieldAssign):
            self.emit(f"{self._expr(s.object)}.{_c_ident(s.name)} = {self._expr(s.value)};")
        elif isinstance(s, Print):
            self._print(s.expr)
        elif isinstance(s, Return):
            if is_main:
                if s.expr is not None:
                    self.emit(f"(void)({self._expr(s.expr)});")
                self.emit("return 0;")
            else:
                if s.expr is None or return_type == "Unit":
                    self.emit("return;")
                else:
                    self.emit(f"return {self._expr(s.expr)};")
        elif isinstance(s, If):
            self.emit(f"if ({self._expr(s.condition)}) {{")
            self.indent += 1
            self._body(s.then_body, is_main=is_main, return_type=return_type)
            self.indent -= 1
            if s.else_body:
                self.emit("} else {")
                self.indent += 1
                self._body(s.else_body, is_main=is_main, return_type=return_type)
                self.indent -= 1
            self.emit("}")
        elif isinstance(s, While):
            self.emit(f"while ({self._expr(s.condition)}) {{")
            self.indent += 1
            self._body(s.body, is_main=is_main, return_type=return_type)
            self.indent -= 1
            self.emit("}")
        elif isinstance(s, For):
            # Only ranges and array literals are supported natively: C arrays
            # carry no length, so iterating a named array cannot be done
            # correctly. Fail loudly instead of emitting a loop that never
            # runs (old code stubbed the length to 0 / dropped the loop
            # behind a comment).
            if isinstance(s.iterable, Range):
                start = self._expr(s.iterable.start)
                end = self._expr(s.iterable.end)
                var = _c_ident(s.var)
                self.emit(f"for (long long {var} = {start}; {var} < {end}; {var}++) {{")
                self.indent += 1
                self._body(s.body, is_main=is_main, return_type=return_type)
                self.indent -= 1
                self.emit("}")
            elif isinstance(s.iterable, ArrayLit):
                # simple array iteration; ArrayLit: we know the length.
                arr = self._expr(s.iterable)
                n = self.fresh("n")
                i = self.fresh("i")
                var = _c_ident(s.var)
                length = str(len(s.iterable.elements))
                self.emit(f"{{")
                self.indent += 1
                self.emit(f"long long* _arr = {arr};")
                self.emit(f"long long {n} = {length};")
                self.emit(f"for (long long {i} = 0; {i} < {n}; {i}++) {{")
                self.indent += 1
                self.emit(f"long long {var} = _arr[{i}];")
                self._body(s.body, is_main=is_main, return_type=return_type)
                self.indent -= 1
                self.emit("}")
                self.indent -= 1
                self.emit("}")
            else:
                if isinstance(s.iterable, Name):
                    what = f"array variable {s.iterable.value!r}"
                else:
                    what = f"{type(s.iterable).__name__} iterable"
                raise SealError(
                    f"C backend: for loop over {what} is not supported natively; "
                    "only ranges (0..n) and array literals are supported. "
                    "Run with `sealc run` (interpreter) instead."
                )
        elif isinstance(s, Break):
            self.emit("break;")
        elif isinstance(s, Continue):
            self.emit("continue;")
        elif isinstance(s, FnDecl):
            pass
        elif isinstance(s, Unsafe):
            self.emit("/* unsafe */")
            self._body(s.body, is_main=is_main, return_type=return_type)
        elif isinstance(s, Match):
            for arm in s.arms:
                if arm.variant not in ("Ok", "ok", "Err", "err"):
                    raise SealError(
                        f"C backend: match arm {arm.variant!r} is not supported natively; "
                        "only Result arms (Ok/Err) are supported. "
                        "Run with `sealc run` (interpreter) instead."
                    )
            tmp = self.fresh("match")
            self.emit(f"seal_result {tmp} = {self._expr(s.expr)};")
            first = True
            for arm in s.arms:
                kw = "if" if first else "else if"
                first = False
                if arm.variant in ("Ok", "ok"):
                    self.emit(f"{kw} ({tmp}.ok) {{")
                    self.indent += 1
                    if arm.binding:
                        # Dual payload: string data + integer n (fd / pid / count)
                        prefer_str = False
                        if isinstance(s.expr, Call) and s.expr.name in (
                            "try_read_to_string", "http_get", "file_read",
                        ):
                            prefer_str = True
                        # Also prefer string for common result variables
                        if isinstance(s.expr, Name) and s.expr.value in ("r", "body", "data", "resp"):
                            prefer_str = True
                        self.local_types[arm.binding + "__fd"] = "long long"
                        self.emit(f"long long {_c_ident(arm.binding)}__fd = {tmp}.n;")
                        self.emit(f"long long {_c_ident(arm.binding)}_n = {tmp}.n;")
                        self.emit(f"const char *{_c_ident(arm.binding)}_s = {tmp}.data ? {tmp}.data : \"\";")
                        if prefer_str:
                            self.local_types[arm.binding] = "const char*"
                            self.emit(f"const char *{_c_ident(arm.binding)} = {tmp}.data ? {tmp}.data : \"\";")
                        else:
                            self.local_types[arm.binding] = "long long"
                            self.emit(f"long long {_c_ident(arm.binding)} = {tmp}.n;")
                    self._body(arm.body, is_main=is_main, return_type=return_type)
                    self.indent -= 1
                    self.emit("}")
                else:
                    self.emit(f"{kw} (!{tmp}.ok) {{")
                    self.indent += 1
                    if arm.binding:
                        self.emit(f"const char *{_c_ident(arm.binding)} = {tmp}.msg ? {tmp}.msg : \"error\";")
                    self._body(arm.body, is_main=is_main, return_type=return_type)
                    self.indent -= 1
                    self.emit("}")
        elif isinstance(s, ExprStmt):
            self.emit(f"(void)({self._expr(s.expr)});")
        else:
            raise SealError(f"internal: unsupported statement {type(s).__name__} in C generator")

    def _print(self, e: Expr):
        if isinstance(e, Literal):
            if isinstance(e.value, bool):
                self.emit(f"seal_print_bool({1 if e.value else 0});")
            elif isinstance(e.value, int):
                self.emit(f"seal_print_int({e.value}LL);")
            elif isinstance(e.value, str):
                self.emit(f'seal_print_str("{_c_escape(e.value)}");')
            else:
                self.emit("seal_print_unit();")
            return
        if isinstance(e, Call) and e.name == "len":
            if isinstance(e.args[0], ArrayLit):
                self.emit(f"seal_print_int({len(e.args[0].elements)}LL);")
            else:
                raise SealError(
                    "C backend: len() is only supported on array literals natively; "
                    "C arrays carry no length. Run with `sealc run` (interpreter) instead."
                )
            return
        if isinstance(e, Call) and e.name in ("file_read", "str_slice", "str_upper", "str_lower", "str_trim", "str_replace", "str_format", "map_get_str", "tcp_recv", "env_get", "json_get", "path_join"):
            self.emit(f"seal_print_str({self._expr(e)});")
            return
        if isinstance(e, Call) and e.name == "file_exists":
            self.emit(f"seal_print_bool({self._expr(e)});")
            return
        if isinstance(e, Call) and e.name in ("str_len", "str_ptr"):
            if e.name == "str_len":
                self.emit(f"seal_print_int({self._expr(e)});")
            else:
                self.emit(f"seal_print_int((long long)(uintptr_t){self._expr(e)});")
            return
        if isinstance(e, Name):
            t = self.local_types.get(e.value, "long long")
            if t in ("const char*", "char*"):
                self.emit(f"seal_print_str({_c_ident(e.value)});")
            elif t == "int":
                self.emit(f"seal_print_bool({_c_ident(e.value)});")
            else:
                self.emit(f"seal_print_int((long long){_c_ident(e.value)});")
            return
        if isinstance(e, Call):
            f = self.funcs.get(e.name)
            if f:
                rt = f.return_type
                if rt == "Bool":
                    self.emit(f"seal_print_bool({self._expr(e)});")
                elif rt == "String":
                    self.emit(f"seal_print_str({self._expr(e)});")
                elif rt == "Unit":
                    self.emit(f"(void)({self._expr(e)}); seal_print_unit();")
                else:
                    self.emit(f"seal_print_int({self._expr(e)});")
                return
        if isinstance(e, Field) or isinstance(e, Index):
            self.emit(f"seal_print_int({self._expr(e)});")
            return
        if isinstance(e, Binary) and e.op in ("==", "!=", "<", "<=", ">", ">=", "&&", "||"):
            self.emit(f"seal_print_bool({self._expr(e)});")
            return
        if isinstance(e, Binary) and e.op == "+" and (
            self._is_string_expr(e.left) or self._is_string_expr(e.right)
        ):
            self.emit(f"seal_print_str({self._expr(e)});")
            return
        if isinstance(e, Unary) and e.op == "!":
            self.emit(f"seal_print_bool({self._expr(e)});")
            return
        if self._is_string_expr(e):
            self.emit(f"seal_print_str({self._expr(e)});")
            return
        self.emit(f"seal_print_int({self._expr(e)});")

    def _is_string_expr(self, e: Expr) -> bool:
        """Best-effort check: does this expression hold a Seal String?"""
        if isinstance(e, Literal):
            return isinstance(e.value, str)
        if isinstance(e, Name):
            return self.local_types.get(e.value) in ("const char*", "char*")
        if isinstance(e, Binary) and e.op == "+":
            return self._is_string_expr(e.left) or self._is_string_expr(e.right)
        if isinstance(e, Call):
            return self._guess_type(e) in ("const char*", "char*")
        if isinstance(e, Field) and isinstance(e.object, Name):
            t = self.local_types.get(e.object.value, "")
            if t.startswith("struct "):
                st = self.structs.get(t[len("struct "):])
                if st is not None:
                    for fd in st.fields:
                        if fd.name == e.name:
                            return self._c_type(fd.type_name) in ("const char*", "char*")
        return False

    def _guess_type(self, e: Expr) -> str:
        if isinstance(e, Literal):
            if isinstance(e.value, bool): return "int"
            if isinstance(e.value, int): return "long long"
            if isinstance(e.value, str): return "const char*"
            return "void*"
        if isinstance(e, ArrayLit): return "long long*"
        if isinstance(e, StructLit): return f"struct {_c_ident(e.name)}"
        if isinstance(e, Name) and e.value in self.funcs:
            return "long long (*)"  # marker; special-cased in Let
        if isinstance(e, Name):
            # `let b = a;` keeps a's type (previously defaulted to long long,
            # so string aliases printed as integers).
            return self.local_types.get(e.value, "long long")
        if isinstance(e, Unary) and e.op == "&":
            return "long long*"
        if isinstance(e, Unary) and e.op == "*":
            return "long long"
        if isinstance(e, Call):
            if e.name == "buf_new": return "seal_buf"
            if e.name == "map_new": return "seal_map"
            if e.name == "map_get_str": return "const char*"
            if e.name == "vec_new": return "seal_buf"
            if e.name == "mutex_new": return "pthread_mutex_t*"
            if e.name == "thread_spawn": return "pthread_t*"
            if e.name == "set_new": return "seal_set"
            if e.name in ("map_has", "set_has"): return "int"
            if e.name == "file_open": return "FILE*"
            if e.name == "file_read": return "const char*"
            if e.name in ("str_slice", "str_upper", "str_lower", "str_trim", "str_replace", "str_format"): return "const char*"
            if e.name in ("str_contains", "str_starts_with", "str_ends_with"): return "int"
            if e.name in ("try_read_to_string", "try_write_string", "tcp_connect", "tcp_listen", "tcp_accept", "http_get"): return "seal_result"
            if e.name == "tcp_send": return "long long"
            if e.name == "tcp_recv": return "const char*"
            if e.name == "tcp_close": return "long long"
            if e.name in ("time_now", "time_now_ms", "process_spawn", "process_wait", "map_get_or"): return "long long"
            if e.name in ("try_process_spawn", "try_process_wait"): return "seal_result"
            if e.name == "env_get": return "const char*"
            if e.name in ("json_get", "path_join", "dir_list", "args_get", "regex_find"): return "const char*"
            if e.name in ("json_has", "regex_match"): return "int"
            if e.name == "hash_fnv": return "long long"
            if e.name in ("regex_match", "args_count"): return "int"
            if e.name == "path_exists": return "int"
            if e.name == "file_exists": return "int"
            if e.name in ("len", "abs", "min", "max", "buf_len", "buf_cap", "buf_push", "buf_get", "buf_set", "buf_free", "file_write", "file_close"):
                return "long long"
            if e.name in ("size_of", "align_of"): return "long long"
            f = self.funcs.get(e.name)
            if f: return self._c_type(f.return_type)
        if isinstance(e, MethodCall):
            f = self.funcs.get(e.method)
            if f: return self._c_type(f.return_type)
            return "long long"
        if isinstance(e, Field) or isinstance(e, Index): return "long long"
        if isinstance(e, Binary) and e.op in ("==", "!=", "<", "<=", ">", ">=", "&&", "||"): return "int"
        if isinstance(e, Unary) and e.op == "!": return "int"
        if isinstance(e, Binary) and e.op == "+":
            if self._is_string_expr(e.left) or self._is_string_expr(e.right):
                return "const char*"
        return "long long"

    def _expr(self, e: Expr) -> str:
        if isinstance(e, Literal):
            if e.value is None: return "0"
            if isinstance(e.value, bool): return "1" if e.value else "0"
            if isinstance(e.value, int): return f"{e.value}LL"
            if isinstance(e.value, str): return f'"{_c_escape(e.value)}"'
            raise SealError(f"internal: unsupported literal value {e.value!r} in C generator")
        if isinstance(e, Name):
            # if this name is a known function, treat as function pointer value
            if e.value in self.funcs and e.value not in self.structs:
                return f"((long long(*)(long long)){self._c_fn_name(e.value)})"
            return _c_ident(e.value)
        if isinstance(e, Unary):
            if e.op == "!": return f"(!{self._expr(e.right)})"
            if e.op == "~": return f"(~{self._expr(e.right)})"
            if e.op == "&": return f"(&{self._expr(e.right)})"
            if e.op == "*": return f"(*{self._expr(e.right)})"
            if e.op == "-": return f"(-{self._expr(e.right)})"
            raise SealError(f"internal: unsupported unary operator {e.op!r} in C generator")
        if isinstance(e, Binary):
            if e.op == "+":
                if isinstance(e.left, Literal) and isinstance(e.left.value, str) and \
                   isinstance(e.right, Literal) and isinstance(e.right.value, str):
                    return f'"{_c_escape(e.left.value + e.right.value)}"'
                if self._is_string_expr(e.left) or self._is_string_expr(e.right):
                    # String concat (checker guarantees both sides are String
                    # here); previously fell through to C pointer arithmetic.
                    return f"seal_str_concat({self._expr(e.left)}, {self._expr(e.right)})"
            # string equality
            if e.op in ("==", "!="):
                left_str = isinstance(e.left, Literal) and isinstance(e.left.value, str)
                right_str = isinstance(e.right, Literal) and isinstance(e.right.value, str)
                # also if local type is const char*
                lt = self.local_types.get(getattr(e.left, "value", None), "")
                rt = self.local_types.get(getattr(e.right, "value", None), "")
                if left_str or right_str or "char" in lt or "char" in rt:
                    cmp = f"strcmp({self._expr(e.left)}, {self._expr(e.right)}) == 0"
                    return f"({cmp})" if e.op == "==" else f"(!{cmp})"
            op_map = {
                "&&": "&&", "||": "||",
                "==": "==", "!=": "!=",
                "<": "<", "<=": "<=", ">": ">", ">=": ">=",
                "+": "+", "-": "-", "*": "*", "/": "/", "%": "%",
                "&": "&", "|": "|", "^": "^", "<<": "<<", ">>": ">>",
            }
            if e.op not in op_map:
                raise SealError(f"internal: unsupported binary operator {e.op!r} in C generator")
            op = op_map[e.op]
            return f"({self._expr(e.left)} {op} {self._expr(e.right)})"
        if isinstance(e, Call):
            if e.name == "len":
                if isinstance(e.args[0], ArrayLit):
                    return f"{len(e.args[0].elements)}LL"
                raise SealError(
                    "C backend: len() is only supported on array literals natively; "
                    "C arrays carry no length. Run with `sealc run` (interpreter) instead."
                )
            if e.name == "abs":
                a = self._expr(e.args[0])
                return f"(({a}) < 0 ? -({a}) : ({a}))"
            if e.name == "min":
                a, b = self._expr(e.args[0]), self._expr(e.args[1])
                return f"(({a}) < ({b}) ? ({a}) : ({b}))"
            if e.name == "max":
                a, b = self._expr(e.args[0]), self._expr(e.args[1])
                return f"(({a}) > ({b}) ? ({a}) : ({b}))"
            if e.name == "size_of":
                return f"((long long){self._c_sizeof_expr(e.args[0])})"
            if e.name == "align_of":
                return f"((long long)_Alignof({self._c_sizeof_type_from_expr(e.args[0])}))"
            if e.name == "buf_new":
                return f"seal_buf_new({self._expr(e.args[0])})"
            if e.name == "buf_len":
                return f"seal_buf_len({self._expr(e.args[0])})"
            if e.name == "buf_cap":
                return f"seal_buf_cap({self._expr(e.args[0])})"
            if e.name == "buf_push":
                return f"seal_buf_push(&{self._expr(e.args[0])}, {self._expr(e.args[1])})"
            if e.name == "buf_get":
                return f"seal_buf_get({self._expr(e.args[0])}, {self._expr(e.args[1])})"
            if e.name == "buf_set":
                return f"seal_buf_set({self._expr(e.args[0])}, {self._expr(e.args[1])}, {self._expr(e.args[2])})"
            if e.name == "buf_free":
                return f"(seal_buf_free(&{self._expr(e.args[0])}), 0)"
            if e.name == "map_new":
                return "seal_map_new()"
            if e.name == "map_set":
                val = e.args[2]
                if isinstance(val, Literal) and isinstance(val.value, str):
                    return f"((long long)(uintptr_t)seal_map_set_str(&{self._expr(e.args[0])}, {self._expr(e.args[1])}, {self._expr(val)}))"
                return f"seal_map_set(&{self._expr(e.args[0])}, {self._expr(e.args[1])}, {self._expr(e.args[2])})"
            if e.name == "map_get":
                return f"seal_map_get({self._expr(e.args[0])}, {self._expr(e.args[1])})"
            if e.name == "map_get_str":
                return f"seal_map_get_str({self._expr(e.args[0])}, {self._expr(e.args[1])})"
            if e.name == "map_has":
                return f"seal_map_has({self._expr(e.args[0])}, {self._expr(e.args[1])})"
            if e.name == "map_len":
                return f"seal_map_len({self._expr(e.args[0])})"
            if e.name == "map_clear":
                return f"(seal_map_clear(&{self._expr(e.args[0])}), 0)"
            if e.name == "set_new":
                return "seal_set_new()"
            if e.name == "set_add":
                return f"seal_set_add(&{self._expr(e.args[0])}, {self._expr(e.args[1])})"
            if e.name == "set_has":
                return f"seal_set_has({self._expr(e.args[0])}, {self._expr(e.args[1])})"
            if e.name == "set_len":
                return f"seal_set_len({self._expr(e.args[0])})"
            if e.name == "vec_new":
                return f"seal_buf_new({self._expr(e.args[0])})"
            if e.name == "vec_push":
                return f"seal_buf_push(&{self._expr(e.args[0])}, {self._expr(e.args[1])})"
            if e.name == "vec_get":
                return f"seal_buf_get({self._expr(e.args[0])}, {self._expr(e.args[1])})"
            if e.name == "vec_len":
                return f"seal_buf_len({self._expr(e.args[0])})"
            if e.name == "mutex_new":
                return "seal_mutex_new()"
            if e.name == "mutex_lock":
                return f"(seal_mutex_lock({self._expr(e.args[0])}), 0)"
            if e.name == "mutex_unlock":
                return f"(seal_mutex_unlock({self._expr(e.args[0])}), 0)"
            if e.name == "thread_spawn":
                # expect Name of zero-arg function
                if isinstance(e.args[0], Name):
                    return f"seal_thread_spawn((seal_thread_fn){_c_ident(e.args[0].value)})"
                return f"seal_thread_spawn((seal_thread_fn){self._expr(e.args[0])})"
            if e.name == "thread_join":
                return f"seal_thread_join({self._expr(e.args[0])})"
            if e.name == "thread_sleep_ms":
                return f"(seal_thread_sleep_ms({self._expr(e.args[0])}), 0)"
            if e.name == "str_len":
                return f"((long long)strlen({self._expr(e.args[0])}))"
            if e.name == "str_ptr":
                return f"((uint8_t*)(const char*){self._expr(e.args[0])})"
            if e.name == "file_open":
                return f"seal_file_open({self._expr(e.args[0])}, {self._expr(e.args[1])})"
            if e.name == "file_read":
                return f"seal_file_read({self._expr(e.args[0])}, {self._expr(e.args[1])})"
            if e.name == "file_write":
                return f"seal_file_write({self._expr(e.args[0])}, {self._expr(e.args[1])})"
            if e.name == "file_close":
                return f"(seal_file_close({self._expr(e.args[0])}), 0)"
            if e.name == "file_exists":
                return f"seal_file_exists({self._expr(e.args[0])})"
            if e.name == "str_slice":
                return f"seal_str_slice({self._expr(e.args[0])}, {self._expr(e.args[1])}, {self._expr(e.args[2])})"
            if e.name == "str_contains":
                return f"seal_str_contains({self._expr(e.args[0])}, {self._expr(e.args[1])})"
            if e.name == "str_starts_with":
                return f"seal_str_starts_with({self._expr(e.args[0])}, {self._expr(e.args[1])})"
            if e.name == "str_ends_with":
                return f"seal_str_ends_with({self._expr(e.args[0])}, {self._expr(e.args[1])})"
            if e.name == "str_byte":
                return f"seal_str_byte({self._expr(e.args[0])}, {self._expr(e.args[1])})"
            if e.name == "str_upper":
                return f"seal_str_upper({self._expr(e.args[0])})"
            if e.name == "str_lower":
                return f"seal_str_lower({self._expr(e.args[0])})"
            if e.name == "str_trim":
                return f"seal_str_trim({self._expr(e.args[0])})"
            if e.name == "str_replace":
                return f"seal_str_replace({self._expr(e.args[0])}, {self._expr(e.args[1])}, {self._expr(e.args[2])})"
            if e.name == "str_format":
                ae = e.args[1]
                if isinstance(ae, Literal) and isinstance(ae.value, int):
                    return f"seal_str_format_i({self._expr(e.args[0])}, {self._expr(ae)})"
                return f"seal_str_format({self._expr(e.args[0])}, {self._expr(ae)})"
            if e.name == "try_read_to_string":
                return f"seal_try_read_to_string({self._expr(e.args[0])})"
            if e.name == "try_write_string":
                return f"seal_try_write_string({self._expr(e.args[0])}, {self._expr(e.args[1])})"
            if e.name == "tcp_connect":
                return f"seal_tcp_connect({self._expr(e.args[0])}, {self._expr(e.args[1])})"
            if e.name == "tcp_listen":
                return f"seal_tcp_listen({self._expr(e.args[0])})"
            if e.name == "tcp_accept":
                a0 = e.args[0]
                if isinstance(a0, Name) and (a0.value + "__fd") in self.local_types:
                    fd = _c_ident(a0.value + "__fd")
                else:
                    fd = self._expr(a0)
                return f"seal_tcp_accept({fd})"
            if e.name == "tcp_send":
                a0 = e.args[0]
                if isinstance(a0, Name) and (a0.value + "__fd") in self.local_types:
                    fd = _c_ident(a0.value + "__fd")
                else:
                    fd = self._expr(a0)
                return f"seal_tcp_send({fd}, {self._expr(e.args[1])})"
            if e.name == "tcp_recv":
                a0 = e.args[0]
                if isinstance(a0, Name) and (a0.value + "__fd") in self.local_types:
                    fd = _c_ident(a0.value + "__fd")
                else:
                    fd = self._expr(a0)
                return f"seal_tcp_recv({fd}, {self._expr(e.args[1])})"
            if e.name == "tcp_close":
                a0 = e.args[0]
                if isinstance(a0, Name) and (a0.value + "__fd") in self.local_types:
                    fd = _c_ident(a0.value + "__fd")
                else:
                    fd = self._expr(a0)
                return f"(seal_tcp_close({fd}), 0)"
            if e.name == "http_get":
                return f"seal_http_get({self._expr(e.args[0])})"
            if e.name == "time_now":
                return "seal_time_now()"
            if e.name == "time_now_ms":
                return "seal_time_now_ms()"
            if e.name == "env_get":
                return f"seal_env_get({self._expr(e.args[0])})"
            if e.name == "path_exists":
                return f"seal_path_exists({self._expr(e.args[0])})"
            if e.name == "dir_create":
                return f"seal_dir_create({self._expr(e.args[0])})"
            if e.name == "file_remove":
                return f"seal_file_remove({self._expr(e.args[0])})"
            if e.name == "env_set":
                return f"seal_env_set({self._expr(e.args[0])}, {self._expr(e.args[1])})"
            if e.name == "json_get":
                return f"seal_json_get({self._expr(e.args[0])}, {self._expr(e.args[1])})"
            if e.name == "json_has":
                return f"seal_json_has({self._expr(e.args[0])}, {self._expr(e.args[1])})"
            if e.name == "regex_find":
                return f"seal_regex_find({self._expr(e.args[0])}, {self._expr(e.args[1])})"
            if e.name == "hash_fnv":
                return f"seal_hash_fnv({self._expr(e.args[0])})"
            if e.name == "regex_match":
                return f"seal_regex_match({self._expr(e.args[0])}, {self._expr(e.args[1])})"
            if e.name == "path_join":
                return f"seal_path_join({self._expr(e.args[0])}, {self._expr(e.args[1])})"
            if e.name == "args_count":
                return "seal_args_count()"
            if e.name == "args_get":
                return f"seal_args_get({self._expr(e.args[0])})"
            if e.name == "process_spawn":
                return f"seal_process_spawn({self._expr(e.args[0])})"
            if e.name == "process_wait":
                a0 = e.args[0]
                if isinstance(a0, Name) and (a0.value + "__fd") in self.local_types:
                    pid = _c_ident(a0.value + "__fd")
                else:
                    pid = self._expr(a0)
                return f"seal_process_wait({pid})"
            if e.name == "try_process_spawn":
                return f"seal_try_process_spawn({self._expr(e.args[0])})"
            if e.name == "try_process_wait":
                a0 = e.args[0]
                if isinstance(a0, Name) and (a0.value + "__fd") in self.local_types:
                    pid = _c_ident(a0.value + "__fd")
                else:
                    pid = self._expr(a0)
                return f"seal_try_process_wait({pid})"
            if e.name == "map_get_or":
                return f"seal_map_get_or({self._expr(e.args[0])}, {self._expr(e.args[1])}, {self._expr(e.args[2])})"
            if e.name in INTERP_ONLY_BUILTINS:
                raise SealError(
                    f"C backend: builtin {e.name}() is interpreter-only; "
                    "it has no native implementation yet. "
                    "Run with `sealc run` (interpreter) instead."
                )
            # Prefer declared/extern symbols (including libc memcpy)
            args = ", ".join(self._expr(a) for a in e.args)
            if e.name in self.funcs:
                return f"{self._c_fn_name(e.name)}({args})"
            if e.name == "memcpy":
                return f"((long long)(uintptr_t)memcpy({args}))"
            # variable holding a function pointer (Int->Int assumed)
            return f"((long long(*)(long long)){_c_ident(e.name)})({args})"
        if isinstance(e, MethodCall):
            if isinstance(e.object, Name) and e.object.value in self.enums:
                raise SealError(
                    f"C backend: enum construction {e.object.value}.{e.method}(...) is not supported natively; "
                    "enums have no C representation yet. Run with `sealc run` (interpreter) instead."
                )
            # obj.method(args) → method(obj, args...)
            args = ", ".join([self._expr(e.object)] + [self._expr(a) for a in e.args])
            return f"{self._c_fn_name(e.method)}({args})"
        if isinstance(e, ArrayLit):
            elems = ", ".join(self._expr(el) for el in e.elements)
            return f"(long long[]){{ {elems} }}"
        if isinstance(e, Index):
            return f"({self._expr(e.array)})[{self._expr(e.index)}]"
        if isinstance(e, Field):
            if isinstance(e.object, Name) and e.object.value in self.enums:
                raise SealError(
                    f"C backend: enum value {e.object.value}.{e.name} is not supported natively; "
                    "enums have no C representation yet. Run with `sealc run` (interpreter) instead."
                )
            return f"({self._expr(e.object)}).{_c_ident(e.name)}"
        if isinstance(e, StructLit):
            parts = [f".{_c_ident(fname)} = {self._expr(fexpr)}" for fname, fexpr in e.fields]
            return f"(struct {_c_ident(e.name)}){{ {', '.join(parts)} }}"
        if isinstance(e, Range):
            raise SealError(
                "C backend: range values are only supported as for-loop iterables; "
                "a range cannot be used as a value natively."
            )
        raise SealError("internal: unsupported expression in C generator")

def generate_c(program: Program) -> str:
    return CGenerator(program).generate()

def generate_header(program: Program, header_guard: str = "SEAL_EXPORTS_H") -> str:
    """C header declaring exported SEAL functions for host languages."""
    lines = [
        f"/* Generated by SEAL {SEAL_VERSION} — do not edit */",
        f"#ifndef {header_guard}",
        f"#define {header_guard}",
        "#include <stdint.h>",
        "#include <stddef.h>",
        "",
        "#ifdef __cplusplus",
        'extern "C" {',
        "#endif",
        "",
    ]
    cg = CGenerator(program)
    for f in program.functions:
        if not getattr(f, "exported", False):
            continue
        ret = cg._c_type(f.return_type)
        params = ", ".join(f"{cg._c_type(p.type_name)} {_c_ident(p.name)}" for p in f.params) or "void"
        lines.append(f"{ret} {_c_ident(f.name)}({params});")
    lines += [
        "",
        "#ifdef __cplusplus",
        "}",
        "#endif",
        "",
        f"#endif /* {header_guard} */",
        "",
    ]
    return "\n".join(lines)

def find_c_compiler() -> str | None:
    for cand in ("gcc", "clang", "cc"):
        path = shutil.which(cand)
        if path: return path
    return None

def compile_to_native(
    program: Program,
    output_path: pathlib.Path,
    keep_c: bool = False,
    c_path: pathlib.Path | None = None,
    extra_objs: list[str] | None = None,
    link_flags: list[str] | None = None,
    emit_obj: bool = False,
    target: str = "native",
    release: bool = False,
) -> None:
    c_source = generate_c(program)
    compiler = find_c_compiler()
    if compiler is None:
        raise SealError("no C compiler found (tried gcc, clang, cc).")
    if c_path is None:
        tmp = tempfile.NamedTemporaryFile(suffix=".c", delete=False, mode="w", encoding="utf-8")
        tmp.write(c_source)
        tmp.close()
        c_file = pathlib.Path(tmp.name)
        cleanup_c = not keep_c
    else:
        c_path.write_text(c_source, encoding="utf-8")
        c_file = c_path
        cleanup_c = False
    try:
        if emit_obj:
            # linkable object file (no main required by linker yet)
            cmd = [compiler, "-O3", "-std=c11", "-Wall", "-pthread", "-c", "-o", str(output_path), str(c_file)]
        else:
            opt = "-O3" if release else "-O2"
            cmd = [compiler, opt, "-std=c11", "-Wall", "-pthread", "-o", str(output_path), str(c_file)]
            if release:
                cmd.insert(1, "-DNDEBUG")
            tgt = (target or "native").lower()
            if tgt == "windows":
                # cross via x86_64-w64-mingw32-gcc if present
                mingw = shutil.which("x86_64-w64-mingw32-gcc")
                if mingw:
                    cmd[0] = mingw
                    cmd = [c for c in cmd if c != "-pthread"]
                else:
                    print("warning: mingw not found; building native instead", file=sys.stderr)
            elif tgt == "macos":
                print("warning: macos cross-compile requires OSXCross; building native", file=sys.stderr)
            elif tgt == "linux":
                pass  # current host is linux
            if extra_objs:
                cmd.extend(extra_objs)
            if link_flags:
                cmd.extend(link_flags)
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            msg = result.stderr.strip() or result.stdout.strip() or "unknown compiler error"
            raise SealError(f"C compilation failed:\n{msg}")
    finally:
        if cleanup_c and c_file.exists():
            c_file.unlink(missing_ok=True)

def load_source(path: pathlib.Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except OSError as e:
        raise SealError(f"cannot read {path}: {e}")

def merge_programs(base: Program, extra: Program) -> Program:
    return Program(
        structs=base.structs + extra.structs,
        enums=base.enums + extra.enums,
        modules=base.modules + extra.modules,
        functions=base.functions + extra.functions,
        externs=base.externs + extra.externs,
        uses=base.uses + extra.uses,
    )

def _use_search_dirs(from_file: pathlib.Path) -> list[pathlib.Path]:
    """Directories searched for `use \"...\"` paths."""
    dirs = [from_file.parent.resolve()]
    # SEAL_PATH like PATH
    import os as _os
    for part in (_os.environ.get("SEAL_PATH") or "").split(_os.pathsep):
        if part:
            dirs.append(pathlib.Path(part).resolve())
    # compiler-adjacent std/
    here = pathlib.Path(__file__).resolve().parent
    dirs.append(here / "std")
    dirs.append(here)
    # dedupe preserving order
    out, seen = [], set()
    for d in dirs:
        s = str(d)
        if s not in seen:
            seen.add(s)
            out.append(d)
    return out

def resolve_use_path(from_file: pathlib.Path, use_path: str) -> pathlib.Path:
    # std::ffi → std/ffi.seal ; std::fs → std/fs.seal or std/fs/mod.seal
    norm = use_path.replace("::", "/")
    cands = [use_path, norm]
    for c in list(cands):
        if not c.endswith(".seal"):
            cands.append(c + ".seal")
            cands.append(c + "/mod.seal")
    if pathlib.Path(use_path).is_absolute() and pathlib.Path(use_path).exists():
        return pathlib.Path(use_path)
    for d in _use_search_dirs(from_file):
        for c in cands:
            cand = (d / c).resolve()
            if cand.is_file():
                return cand
            if cand.is_dir():
                mod = cand / "mod.seal"
                if mod.is_file():
                    return mod.resolve()
            cand2 = (d / "std" / pathlib.Path(c).name).resolve()
            if cand2.is_file():
                return cand2
    raise SealError(f"cannot resolve use \"{use_path}\" (searched SEAL_PATH and std/)")

def run_repl() -> int:
    """Interactive REPL. Supports expressions, statements, and fn/struct/enum decls."""
    print(VERSION)
    print("Type :quit or :exit to leave. Prefix expressions are printed automatically.")
    buffer: list[str] = []
    preamble = "fn __repl_boot() -> Unit { }\n"  # keep parser happy until user defines main
    stored_decls = ""

    def try_run(src: str) -> None:
        nonlocal stored_decls
        full = stored_decls + "\n" + src
        # Ensure there is a main
        if "fn main" not in full:
            # wrap statements in main
            if src.strip().startswith(("fn ", "struct ", "enum ", "mod ", "use ", "extern ", "pub ", "export ")):
                stored_decls = full
                # declare empty main for check
                prog_src = full + "\nfn main() -> Unit { }\n"
            else:
                body = src if src.rstrip().endswith(";") or src.strip().endswith("}") else src + ";"
                # auto-print bare expressions (no trailing assignment keyword)
                stripped = body.strip().rstrip(";")
                if stripped and not any(stripped.startswith(k) for k in (
                    "let ", "print", "return", "if ", "while ", "for ", "match ", "break", "continue", "unsafe"
                )):
                    body = f"print({stripped});"
                prog_src = stored_decls + f"\nfn main() -> Unit {{\n{body}\n}}\n"
        else:
            prog_src = full
        program = Parser(Lexer(prog_src).tokenize()).parse()
        check_program(program)
        Interpreter(program).run()
        if src.strip().startswith(("fn ", "struct ", "enum ", "mod ", "use ", "extern ", "pub ", "export ")):
            stored_decls = stored_decls + "\n" + src

    while True:
        try:
            line = input("seal> " if not buffer else "...   ")
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        if not buffer and line.strip() in (":quit", ":exit", "quit", "exit"):
            return 0
        if not buffer and line.strip() in (":help", "help"):
            print("Commands: :quit, :help")
            print("Enter SEAL code. Declarations persist. Expressions are printed.")
            continue
        buffer.append(line)
        text = "\n".join(buffer)
        # continue if braces unbalanced
        if text.count("{") > text.count("}"):
            continue
        buffer = []
        if not text.strip():
            continue
        try:
            try_run(text)
        except SealError as e:
            print(f"{e}")
        except Exception as e:
            print(f"{e}")
    return 0

def format_seal_source(src: str) -> str:
    """Lightweight formatter: normalize indentation and spacing around braces/semicolons."""
    lines = src.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    out: list[str] = []
    indent = 0
    for raw in lines:
        line = raw.strip()
        if not line:
            out.append("")
            continue
        # decrease before closing braces
        closes = 0
        i = 0
        while i < len(line) and line[i] == "}":
            closes += 1
            i += 1
        indent = max(0, indent - closes)
        # simple spacing: " )" -> ")", "( " -> "("
        spaced = line
        for a, b in [("( ", "("), (" )", ")"), (" ,", ","), (",  ", ", "), ("  ", " ")]:
            while a in spaced:
                spaced = spaced.replace(a, b)
        out.append(("    " * indent) + spaced)
        # increase after lines ending with {
        if spaced.endswith("{"):
            indent += 1
        # account for } only lines already handled; trailing } on same line
        if spaced.endswith("}") and not spaced.startswith("}"):
            # e.g. } else {
            pass
        elif "}" in spaced and not spaced.startswith("}"):
            # mid-line closes already counted poorly; keep simple
            pass
    text = "\n".join(out)
    if not text.endswith("\n"):
        text += "\n"
    return text


def format_seal_file(path: pathlib.Path, write: bool = True) -> str:
    src = path.read_text(encoding="utf-8")
    formatted = format_seal_source(src)
    if write and formatted != src:
        path.write_text(formatted, encoding="utf-8")
    return formatted


def project_init(root: pathlib.Path, name: str | None = None) -> pathlib.Path:
    """Create a minimal Seal.toml + src/main.seal project."""
    root = root.resolve()
    root.mkdir(parents=True, exist_ok=True)
    proj = name or root.name or "app"
    toml = root / "Seal.toml"
    src = root / "src"
    src.mkdir(exist_ok=True)
    main = src / "main.seal"
    if not toml.exists():
        toml.write_text(
            f'''# SEAL project
name = "{proj}"
version = "0.1.0"
entry = "src/main.seal"
sources = []
deps = []
output = "target/{proj}"
''',
            encoding="utf-8",
        )
    if not main.exists():
        main.write_text(
            '''fn main() -> Unit {
    print("hello from SEAL project");
}
''',
            encoding="utf-8",
        )
    (root / "target").mkdir(exist_ok=True)
    return toml


def run_tests(paths: list[str] | None) -> int:
    """Run .seal test files. Default: tests/ under cwd or next to sealc."""
    roots: list[pathlib.Path] = []
    if paths:
        for p in paths:
            roots.append(pathlib.Path(p))
    else:
        for cand in (pathlib.Path("tests"), pathlib.Path(__file__).resolve().parent / "tests"):
            if cand.is_dir():
                roots.append(cand)
                break
        if not roots:
            print("sealc test: no tests/ directory found")
            return 1
    files: list[pathlib.Path] = []
    for r in roots:
        if r.is_file() and r.suffix == ".seal":
            files.append(r)
        elif r.is_dir():
            files.extend(sorted(r.glob("test_*.seal")))
            files.extend(sorted(r.glob("*_test.seal")))
            if not files:
                files.extend(sorted(r.glob("*.seal")))
    # dedupe
    seen = set()
    uniq = []
    for f in files:
        k = str(f.resolve())
        if k not in seen:
            seen.add(k)
            uniq.append(f)
    files = uniq
    if not files:
        print("sealc test: no test files found")
        return 1
    passed = failed = 0
    for f in files:
        name = str(f)
        try:
            program = load_and_resolve(f)
            check_program(program)
            Interpreter(program, str(f)).run()
            print(f"ok   {name}")
            passed += 1
        except Exception as e:
            print(f"FAIL {name}: {e}")
            failed += 1
    total = passed + failed
    print("---")
    print(f"test summary: {passed} passed, {failed} failed, {total} total")
    if failed:
        print("result: FAIL")
        return 1
    print("result: OK")
    return 0

def load_and_resolve(path: pathlib.Path, seen: set[str] | None = None) -> Program:
    """Parse a file and recursively resolve `use \"other.seal\";` with search paths."""
    seen = seen or set()
    key = str(path.resolve())
    if key in seen:
        return Program([], [], [], [], [], [])
    seen.add(key)
    src = load_source(path)
    program = Parser(Lexer(src).tokenize()).parse()
    origin = str(path.resolve())
    for f in program.functions:
        f.origin = origin
    for m in program.modules:
        for mf in m.functions:
            mf.origin = origin
    for u in list(program.uses):
        other = resolve_use_path(path, u.path)
        child = load_and_resolve(other, seen)
        program = merge_programs(program, child)
    return program

def parse_seal_toml(path: pathlib.Path) -> dict:
    """Minimal TOML-ish parser for Seal.toml (key = value strings/bools)."""
    data: dict = {
        "name": path.parent.name,
        "version": "0.0.0",
        "entry": "main.seal",
        "sources": [],
        "deps": [],
        "output": None,
    }
    text = path.read_text(encoding="utf-8")
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if "=" not in line:
            continue
        key, _, val = line.partition("=")
        key = key.strip()
        val = val.strip().strip('"').strip("'")
        if key in ("sources", "deps"):
            val = val.strip("[]")
            parts = [x.strip().strip('"').strip("'") for x in val.split(",") if x.strip()]
            data[key] = parts
        elif key in data or key in ("name", "version", "entry", "output"):
            data[key] = val
    return data


def load_project(root: pathlib.Path) -> tuple[Program, dict]:
    """Load Seal.toml project: entry + sources + recursive use."""
    toml = root / "Seal.toml"
    if not toml.is_file():
        raise SealError(f"no Seal.toml in {root}")
    cfg = parse_seal_toml(toml)
    entry = root / cfg["entry"]
    if not entry.is_file():
        raise SealError(f"entry not found: {entry}")
    program = load_and_resolve(entry)
    # path dependencies (local packages or .seal files)
    for rel in cfg.get("deps") or []:
        dep = (root / rel).resolve()
        if dep.is_dir():
            dep_toml = dep / "Seal.toml"
            if dep_toml.is_file():
                dep_prog, dep_cfg = load_project(dep)
                program = merge_programs(program, dep_prog)
            else:
                for f in sorted(dep.rglob("*.seal")):
                    program = merge_programs(program, load_and_resolve(f))
        elif dep.is_file():
            program = merge_programs(program, load_and_resolve(dep))
        else:
            raise SealError(f"dep not found: {dep}")
    for rel in cfg.get("sources") or []:
        sp = root / rel
        if sp.is_dir():
            for f in sorted(sp.rglob("*.seal")):
                if f.resolve() == entry.resolve():
                    continue
                program = merge_programs(program, load_and_resolve(f))
        elif sp.is_file():
            if sp.resolve() != entry.resolve():
                program = merge_programs(program, load_and_resolve(sp))
        else:
            raise SealError(f"source not found: {sp}")
    return program, cfg


def build_project(root: pathlib.Path, out: pathlib.Path | None = None) -> pathlib.Path:
    program, cfg = load_project(root)
    check_program(program)
    name = cfg.get("name") or root.name
    if out is None:
        if cfg.get("output"):
            out = root / cfg["output"]
        else:
            out = root / "target" / name
    out.parent.mkdir(parents=True, exist_ok=True)
    compile_to_native(program, out)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(prog="sealc", description=f"SEAL {SEAL_VERSION} systems compiler/interpreter")
    sub = ap.add_subparsers(dest="command", required=True)
    sub.add_parser("version")
    for cmd in ("run", "check", "tokens"):
        p = sub.add_parser(cmd)
        p.add_argument("file")
        if cmd != "tokens":
            p.add_argument("extra", nargs="*", help="additional .seal files to merge")
            if cmd == "run":
                p.add_argument("--trace", action="store_true", help="print call trace")
    p_compile = sub.add_parser("compile", help="transpile SEAL to C and produce a native executable")
    p_compile.add_argument("file")
    p_compile.add_argument("extra", nargs="*", help="additional .seal files or .c/.o to link")
    p_compile.add_argument("--target", default="native", help="native, linux, windows, macos")
    p_compile.add_argument("--release", action="store_true", help="optimize for speed (-O3 -DNDEBUG)")
    p_compile.add_argument("-o", "--output", help="output binary path")
    p_compile.add_argument("--emit-c", help="write generated C source")
    p_compile.add_argument("--emit-obj", action="store_true", help="emit a linkable .o instead of an executable")
    p_compile.add_argument("--keep-c", action="store_true")
    p_compile.add_argument("-l", "--link", action="append", default=[], help="extra linker libs, e.g. -lm")
    p_build = sub.add_parser("build", help="build linkable .o + C header for export fns")
    p_build.add_argument("file")
    p_build.add_argument("extra", nargs="*", help="additional .seal files")
    p_build.add_argument("-o", "--output", required=True, help="output directory or base path")
    sub.add_parser("repl", help="interactive SEAL read-eval-print loop")
    p_lsp = sub.add_parser("lsp", help="basic language server (diagnostics over stdin)")
    p_debug = sub.add_parser("debug", help="run with call trace")
    p_debug.add_argument("file")
    p_lsp.add_argument("--stdio", action="store_true", help="run over stdio (default)")
    p_test = sub.add_parser("test", help="run SEAL tests (tests/*.seal or given paths)")
    p_test.add_argument("paths", nargs="*", help="test files or directories (default: tests/)")
    p_fmt = sub.add_parser("fmt", help="format .seal sources (basic indent/spacing)")
    p_fmt.add_argument("paths", nargs="+", help="files or directories to format")
    p_fmt.add_argument("--check", action="store_true", help="exit 1 if any file would change")
    p_pkg = sub.add_parser("pkg", help="package manager (local path deps + lockfile)")
    p_pkg_sub = p_pkg.add_subparsers(dest="pkg_cmd")
    p_pkg_init = p_pkg_sub.add_parser("init", help="initialize package")
    p_pkg_init.add_argument("-C", "--directory", default=".")
    p_pkg_init.add_argument("--name")
    p_pkg_add = p_pkg_sub.add_parser("add", help="add a path dependency")
    p_pkg_add.add_argument("path")
    p_pkg_add.add_argument("-C", "--directory", default=".")
    p_pkg_lock = p_pkg_sub.add_parser("lock", help="write Seal.lock")
    p_pkg_lock.add_argument("-C", "--directory", default=".")
    p_pkg_status = p_pkg_sub.add_parser("status", help="show deps and lock")
    p_pkg_status.add_argument("-C", "--directory", default=".")
    p_proj = sub.add_parser("project", help="Seal.toml project tools")
    p_proj_sub = p_proj.add_subparsers(dest="project_cmd")
    p_proj_build = p_proj_sub.add_parser("build", help="compile project entry + sources to native binary")
    p_proj_build.add_argument("-C", "--directory", default=".", help="project root (default: .)")
    p_proj_build.add_argument("-o", "--output", help="output binary path")
    p_proj_check = p_proj_sub.add_parser("check", help="typecheck project")
    p_proj_check.add_argument("-C", "--directory", default=".", help="project root (default: .)")
    p_proj_init = p_proj_sub.add_parser("init", help="create Seal.toml + src/main.seal")
    p_proj_init.add_argument("-C", "--directory", default=".", help="project root (default: .)")
    p_proj_init.add_argument("--name", help="project name (default: directory name)")
    p_proj_ver = p_proj_sub.add_parser("version", help="print package name and version from Seal.toml")
    p_proj_ver.add_argument("-C", "--directory", default=".", help="project root (default: .)")
    args = ap.parse_args(argv)
    try:
        if args.command == "version":
            print(VERSION)
            return 0
        if args.command == "lsp":
            # Improved LSP 2.6: basic initialize + publishDiagnostics for a file if given
            import json, os
            print("SEAL LSP 2.6 ready (stdio).", file=sys.stderr)
            # Simple loop for a few messages
            for _ in range(5):
                line = sys.stdin.readline()
                if not line:
                    break
                if line.startswith("Content-Length:"):
                    length = int(line.split(":")[1].strip())
                    sys.stdin.readline()  # blank
                    body = sys.stdin.read(length)
                    try:
                        msg = json.loads(body)
                        if msg.get("method") == "initialize":
                            resp = {"jsonrpc":"2.0","id":msg.get("id"),"result":{"capabilities":{"textDocumentSync":1,"diagnosticProvider":{"interFileDependencies":False,"workspaceDiagnostics":False}}}}
                            out = json.dumps(resp)
                            sys.stdout.write(f"Content-Length: {len(out)}\r\n\r\n{out}")
                            sys.stdout.flush()
                        elif msg.get("method") == "textDocument/didOpen":
                            uri = msg.get("params",{}).get("textDocument",{}).get("uri","")
                            path = uri.replace("file://","") if uri.startswith("file://") else None
                            diags = []
                            if path and pathlib.Path(path).is_file():
                                try:
                                    prog = load_and_resolve(pathlib.Path(path))
                                    check_program(prog)
                                except SealError as e:
                                    diags.append({"range":{"start":{"line":0,"character":0},"end":{"line":0,"character":1}},"message":str(e),"severity":1})
                            notif = {"jsonrpc":"2.0","method":"textDocument/publishDiagnostics","params":{"uri":uri,"diagnostics":diags}}
                            out = json.dumps(notif)
                            sys.stdout.write(f"Content-Length: {len(out)}\r\n\r\n{out}")
                            sys.stdout.flush()
                    except Exception as ex:
                        print(f"lsp error: {ex}", file=sys.stderr)
            return 0
        if args.command == "repl":
            return run_repl()
        if args.command == "test":
            return run_tests(args.paths)
        if args.command == "fmt":
            paths: list[pathlib.Path] = []
            for raw in args.paths:
                pth = pathlib.Path(raw)
                if pth.is_dir():
                    paths.extend(sorted(pth.rglob("*.seal")))
                else:
                    paths.append(pth)
            changed = 0
            for fp in paths:
                if not fp.is_file():
                    print(f"skip {fp}: not a file", file=sys.stderr)
                    continue
                original = fp.read_text(encoding="utf-8")
                formatted = format_seal_source(original)
                if formatted != original:
                    changed += 1
                    if args.check:
                        print(f"would format {fp}")
                    else:
                        fp.write_text(formatted, encoding="utf-8")
                        print(f"formatted {fp}")
                else:
                    print(f"ok {fp}")
            if args.check and changed:
                print(f"fmt check: {changed} file(s) need formatting")
                return 1
            print(f"fmt: {len(paths)} file(s), {changed} changed")
            return 0
        if args.command == "pkg":
            root = pathlib.Path(getattr(args, "directory", ".")).resolve()
            toml_path = root / "Seal.toml"
            if args.pkg_cmd == "init":
                project_init(root, getattr(args, "name", None))
                print(f"OK: package initialized in {root}")
                return 0
            if not toml_path.is_file():
                raise SealError(f"no Seal.toml in {root}")
            cfg = parse_seal_toml(toml_path)
            if args.pkg_cmd == "add":
                dep = args.path
                deps = list(cfg.get("deps") or [])
                if dep not in deps:
                    deps.append(dep)
                # rewrite toml simply
                lines = toml_path.read_text().splitlines()
                out = []
                found = False
                for line in lines:
                    if line.strip().startswith("deps"):
                        out.append(f'deps = [{", ".join(repr(d) for d in deps)}]')
                        found = True
                    else:
                        out.append(line)
                if not found:
                    out.append(f'deps = [{", ".join(repr(d) for d in deps)}]')
                toml_path.write_text("\n".join(out) + "\n")
                print(f"OK: added dep {dep}")
                return 0
            if args.pkg_cmd == "lock":
                lock = {"name": cfg.get("name"), "version": cfg.get("version", "0.0.0"), "deps": cfg.get("deps") or []}
                import json
                (root / "Seal.lock").write_text(json.dumps(lock, indent=2) + "\n")
                print(f"OK: wrote {root / 'Seal.lock'}")
                return 0
            if args.pkg_cmd == "status":
                print(f"{cfg.get('name')} {cfg.get('version', '0.0.0')}")
                print("deps:", cfg.get("deps") or [])
                lockp = root / "Seal.lock"
                if lockp.is_file():
                    print("lock:", lockp.read_text().strip())
                else:
                    print("lock: (none)")
                return 0
            print("sealc pkg: use init, add, lock, or status", file=sys.stderr)
            return 1
        if args.command == "project":
            root = pathlib.Path(getattr(args, "directory", ".")).resolve()
            if args.project_cmd == "init":
                toml = project_init(root, getattr(args, "name", None))
                print(f"OK: project initialized -> {toml}")
                return 0
            if args.project_cmd == "version":
                toml = root / "Seal.toml"
                if not toml.is_file():
                    raise SealError(f"no Seal.toml in {root}")
                cfg = parse_seal_toml(toml)
                print(f"{cfg.get('name', root.name)} {cfg.get('version', '0.0.0')}")
                return 0
            if args.project_cmd == "check":
                program, cfg = load_project(root)
                check_program(program)
                print(f"OK: project {cfg.get('name', root.name)} checked")
                return 0
            if args.project_cmd == "build":
                out = pathlib.Path(args.output) if getattr(args, "output", None) else None
                built = build_project(root, out)
                print(f"OK: project built -> {built}")
                return 0
            print("sealc project: use 'init', 'build', or 'check'", file=sys.stderr)
            return 1
        path = pathlib.Path(args.file)
        if args.command == "tokens":
            for t in Lexer(load_source(path)).tokenize():
                print(t)
            return 0
        program = load_and_resolve(path)
        for extra in getattr(args, "extra", []) or []:
            ep = pathlib.Path(extra)
            if ep.suffix == ".seal":
                program = merge_programs(program, load_and_resolve(ep))
        check_program(program)
        if args.command == "check":
            print(f"OK: {args.file} passed SEAL {SEAL_VERSION} checks")
            return 0
        if args.command == "debug":
            path = pathlib.Path(args.file)
            program = load_and_resolve(path)
            check_program(program)
            interp = Interpreter(program, str(path))
            interp.trace = True
            try:
                interp.run()
            except SealError as e:
                print(e, file=sys.stderr)
                return 1
            return 0
        if args.command == "run":
            Interpreter(program, str(path)).run()
            return 0
        if args.command == "compile":
            if args.emit_obj:
                out = pathlib.Path(args.output) if args.output else path.with_suffix(".o")
            else:
                out = pathlib.Path(args.output) if args.output else path.with_suffix("")
            c_path = pathlib.Path(args.emit_c) if args.emit_c else None
            if args.keep_c and c_path is None:
                c_path = out.with_suffix(".c")
            extra_objs = [str(pathlib.Path(x)) for x in (args.extra or []) if not str(x).endswith(".seal")]
            compile_to_native(
                program, out,
                keep_c=args.keep_c, c_path=c_path,
                extra_objs=extra_objs, link_flags=args.link,
                emit_obj=args.emit_obj,
            )
            print(f"OK: compiled {args.file} -> {out}")
            return 0
        if args.command == "build":
            out_base = pathlib.Path(args.output)
            if out_base.suffix:
                # treated as base path prefix
                obj_path = out_base.with_suffix(".o")
                hdr_path = out_base.with_suffix(".h")
                c_path = out_base.with_suffix(".c")
            else:
                out_base.mkdir(parents=True, exist_ok=True)
                stem = path.stem
                obj_path = out_base / f"{stem}.o"
                hdr_path = out_base / f"{stem}.h"
                c_path = out_base / f"{stem}.c"
            compile_to_native(program, obj_path, keep_c=True, c_path=c_path, emit_obj=True)
            guard = "".join(ch if ch.isalnum() else "_" for ch in hdr_path.stem.upper()) + "_H"
            hdr_path.write_text(generate_header(program, header_guard=guard), encoding="utf-8")
            print(f"OK: build {args.file} -> {obj_path}, {hdr_path}")
            return 0
        return 0
    except SealError as e:
        print(f"sealc: {e}", file=sys.stderr)
        return 1
    except RecursionError:
        print("sealc: error: maximum call depth exceeded", file=sys.stderr)
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
