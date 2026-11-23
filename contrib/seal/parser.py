#!/usr/bin/env python3
"""SEAL 3.5.0 — parser: tokens to AST."""
from __future__ import annotations

from ast_nodes import (
    SealError,
    ArrayLit,
    Assign,
    Binary,
    Break,
    Call,
    Continue,
    EnumDef,
    Expr,
    ExprStmt,
    ExternFn,
    Field,
    FieldAssign,
    FieldDecl,
    FnDecl,
    For,
    Function,
    If,
    Index,
    IndexAssign,
    Let,
    Literal,
    Match,
    MatchArm,
    MethodCall,
    ModuleAccess,
    ModuleDef,
    Name,
    Param,
    Print,
    Program,
    Range,
    Return,
    Stmt,
    StructDef,
    StructLit,
    TupleLit,
    Unary,
    Unsafe,
    UseDecl,
    While,
)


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
        if self.at("TRUE", "FALSE"):  # lexer uppercases keyword kinds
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
