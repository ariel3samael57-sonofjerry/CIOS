"""Recursive-descent parser. Assignment is a statement, not an expression."""

from __future__ import annotations

from skynet.ast import (
    Assign,
    Binary,
    Block,
    BoolLit,
    Break,
    Call,
    Continue,
    ErrLit,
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
    Program,
    Return,
    StrLit,
    TryOp,
    Unary,
    UnitLit,
    While,
)
from skynet.errors import Incomplete, SkynetError
from skynet.lexer import Token, TokenKind, expected_name, found_name

_CMP = {
    TokenKind.EQEQ: "==",
    TokenKind.BANGEQ: "!=",
    TokenKind.LT: "<",
    TokenKind.LTE: "<=",
    TokenKind.GT: ">",
    TokenKind.GTE: ">=",
}


class Parser:
    def __init__(self, tokens: list[Token], filename: str = "<stdin>") -> None:
        self.tokens = tokens
        self.filename = filename
        self.pos = 0
        self.fn_depth = 0
        self.loop_depth = 0

    def parse(self) -> Program:
        statements = []
        while not self._check(TokenKind.EOF):
            statements.append(self._top_level())
        return Program(line=1, column=1, statements=statements)

    def _top_level(self) -> Node:
        if self._check(TokenKind.IMPORT):
            return self._import()
        return self._statement()

    def _statement(self) -> Node:
        if self._check(TokenKind.IMPORT):
            token = self._current()
            raise SkynetError(
                "import is only allowed at the top level",
                token.line,
                token.column,
                self.filename,
            )
        if self._check(TokenKind.LET):
            return self._let()
        if self._named_function():
            return self._fn_stmt()
        if self._check(TokenKind.RETURN):
            return self._return()
        if self._check(TokenKind.IF):
            return self._if()
        if self._check(TokenKind.WHILE):
            return self._while()
        if self._check(TokenKind.FOR):
            return self._for()
        if self._check(TokenKind.BREAK):
            return self._break()
        if self._check(TokenKind.CONTINUE):
            return self._continue()
        if self._check(TokenKind.LBRACE):
            return self._block()
        return self._expr_or_assign()

    def _named_function(self) -> bool:
        if not self._check(TokenKind.FN):
            return False
        if self.pos + 2 >= len(self.tokens):
            return False
        return (
            self.tokens[self.pos + 1].kind is TokenKind.IDENT
            and self.tokens[self.pos + 2].kind is TokenKind.LPAREN
        )

    def _import(self) -> Import:
        token = self._expect(TokenKind.IMPORT)
        path = self._expect(TokenKind.STRING)
        alias = None
        if self._match(TokenKind.AS):
            alias = self._expect(TokenKind.IDENT).lexeme
        self._expect(TokenKind.SEMI)
        if path.value == "":
            raise SkynetError("empty import path", token.line, token.column, self.filename)
        return Import(line=token.line, column=token.column, path=path.value, alias=alias)

    def _let(self) -> Let:
        token = self._expect(TokenKind.LET)
        mutable = self._match(TokenKind.MUT) is not None
        name = self._expect(TokenKind.IDENT)
        self._expect(TokenKind.EQ)
        expr = self._expression()
        self._expect(TokenKind.SEMI)
        return Let(
            line=token.line,
            column=token.column,
            name=name.lexeme,
            mutable=mutable,
            expr=expr,
        )

    def _fn_stmt(self) -> FnStmt:
        token = self._expect(TokenKind.FN)
        name = self._expect(TokenKind.IDENT)
        self._expect(TokenKind.LPAREN)
        params = self._params()
        self._expect(TokenKind.RPAREN)
        body = self._fn_body()
        return FnStmt(
            line=token.line,
            column=token.column,
            name=name.lexeme,
            params=params,
            body=body,
        )

    def _fn_expr(self, token: Token) -> FnExpr:
        self._expect(TokenKind.LPAREN)
        params = self._params()
        self._expect(TokenKind.RPAREN)
        body = self._fn_body()
        return FnExpr(line=token.line, column=token.column, params=params, body=body)

    def _fn_body(self) -> Block:
        saved_loop = self.loop_depth
        self.loop_depth = 0
        self.fn_depth += 1
        try:
            return self._block()
        finally:
            self.fn_depth -= 1
            self.loop_depth = saved_loop

    def _params(self) -> list[str]:
        params: list[str] = []
        seen: set[str] = set()
        if self._check(TokenKind.RPAREN):
            return params
        while True:
            token = self._expect(TokenKind.IDENT)
            if token.lexeme in seen:
                raise SkynetError(
                    f"duplicate parameter '{token.lexeme}'",
                    token.line,
                    token.column,
                    self.filename,
                )
            seen.add(token.lexeme)
            params.append(token.lexeme)
            if self._match(TokenKind.COMMA) is None:
                break
            if self._check(TokenKind.RPAREN):
                break
        return params

    def _return(self) -> Return:
        token = self._expect(TokenKind.RETURN)
        if self.fn_depth == 0:
            raise SkynetError(
                "return outside of a function",
                token.line,
                token.column,
                self.filename,
            )
        expr = None
        if not self._check(TokenKind.SEMI):
            expr = self._expression()
        self._expect(TokenKind.SEMI)
        return Return(line=token.line, column=token.column, expr=expr)

    def _if(self) -> If:
        token = self._expect(TokenKind.IF)
        cond = self._expression()
        then_branch = self._block()
        else_branch = None
        if self._match(TokenKind.ELSE):
            if self._check(TokenKind.IF):
                else_branch = self._if()
            else:
                else_branch = self._block()
        return If(
            line=token.line,
            column=token.column,
            cond=cond,
            then_branch=then_branch,
            else_branch=else_branch,
        )

    def _while(self) -> While:
        token = self._expect(TokenKind.WHILE)
        cond = self._expression()
        self.loop_depth += 1
        try:
            body = self._block()
        finally:
            self.loop_depth -= 1
        return While(line=token.line, column=token.column, cond=cond, body=body)

    def _for(self) -> For:
        token = self._expect(TokenKind.FOR)
        name = self._expect(TokenKind.IDENT)
        self._expect(TokenKind.IN)
        iterable = self._expression()
        self.loop_depth += 1
        try:
            body = self._block()
        finally:
            self.loop_depth -= 1
        return For(
            line=token.line,
            column=token.column,
            name=name.lexeme,
            iterable=iterable,
            body=body,
        )

    def _break(self) -> Break:
        token = self._expect(TokenKind.BREAK)
        if self.loop_depth == 0:
            raise SkynetError(
                "break outside of a loop",
                token.line,
                token.column,
                self.filename,
            )
        self._expect(TokenKind.SEMI)
        return Break(line=token.line, column=token.column)

    def _continue(self) -> Continue:
        token = self._expect(TokenKind.CONTINUE)
        if self.loop_depth == 0:
            raise SkynetError(
                "continue outside of a loop",
                token.line,
                token.column,
                self.filename,
            )
        self._expect(TokenKind.SEMI)
        return Continue(line=token.line, column=token.column)

    def _block(self) -> Block:
        token = self._expect(TokenKind.LBRACE)
        statements = []
        while not self._check(TokenKind.RBRACE) and not self._check(TokenKind.EOF):
            statements.append(self._statement())
        if self._check(TokenKind.EOF):
            raise Incomplete("unclosed '{'", token.line, token.column, self.filename)
        self._expect(TokenKind.RBRACE)
        return Block(line=token.line, column=token.column, statements=statements)

    def _expr_or_assign(self) -> Node:
        expr = self._expression()
        if self._match(TokenKind.EQ):
            if not _is_assign_target(expr):
                raise SkynetError(
                    "invalid assignment target",
                    expr.line,
                    expr.column,
                    self.filename,
                )
            value = self._expression()
            self._expect(TokenKind.SEMI)
            return Assign(line=expr.line, column=expr.column, target=expr, expr=value)
        self._expect(TokenKind.SEMI)
        return ExprStmt(line=expr.line, column=expr.column, expr=expr)

    def _expression(self) -> Node:
        return self._or()

    def _or(self) -> Node:
        expr = self._and()
        while True:
            token = self._match(TokenKind.OR)
            if token is None:
                return expr
            right = self._and()
            expr = Binary(line=token.line, column=token.column, op="or", left=expr, right=right)

    def _and(self) -> Node:
        expr = self._not()
        while True:
            token = self._match(TokenKind.AND)
            if token is None:
                return expr
            right = self._not()
            expr = Binary(line=token.line, column=token.column, op="and", left=expr, right=right)

    def _not(self) -> Node:
        token = self._match(TokenKind.NOT)
        if token is None:
            return self._comparison()
        expr = self._not()
        return Unary(line=token.line, column=token.column, op="not", expr=expr)

    def _comparison(self) -> Node:
        expr = self._sum()
        op_kind = self._current().kind
        if op_kind not in _CMP:
            return expr
        token = self._advance()
        right = self._sum()
        expr = Binary(
            line=token.line,
            column=token.column,
            op=_CMP[op_kind],
            left=expr,
            right=right,
        )
        if self._current().kind in _CMP:
            bad = self._current()
            raise SkynetError(
                "chained comparison is not allowed",
                bad.line,
                bad.column,
                self.filename,
            )
        return expr

    def _sum(self) -> Node:
        expr = self._product()
        while self._current().kind in (TokenKind.PLUS, TokenKind.MINUS):
            token = self._advance()
            right = self._product()
            expr = Binary(
                line=token.line,
                column=token.column,
                op=token.lexeme,
                left=expr,
                right=right,
            )
        return expr

    def _product(self) -> Node:
        expr = self._unary()
        while self._current().kind in (TokenKind.STAR, TokenKind.SLASH, TokenKind.PERCENT):
            token = self._advance()
            right = self._unary()
            expr = Binary(
                line=token.line,
                column=token.column,
                op=token.lexeme,
                left=expr,
                right=right,
            )
        return expr

    def _unary(self) -> Node:
        token = self._match(TokenKind.MINUS)
        if token is None:
            return self._postfix()
        expr = self._unary()
        return Unary(line=token.line, column=token.column, op="-", expr=expr)

    def _postfix(self) -> Node:
        expr = self._primary()
        while True:
            if self._match(TokenKind.LPAREN):
                args = self._args()
                self._expect(TokenKind.RPAREN)
                expr = Call(line=expr.line, column=expr.column, callee=expr, args=args)
                continue
            if self._match(TokenKind.LBRACKET):
                index = self._expression()
                bracket = self._expect(TokenKind.RBRACKET)
                expr = Index(
                    line=expr.line,
                    column=expr.column,
                    object=expr,
                    index=index,
                )
                del bracket
                continue
            dot = self._match(TokenKind.DOT)
            if dot is not None:
                name = self._expect(TokenKind.IDENT)
                expr = Member(
                    line=dot.line,
                    column=dot.column,
                    object=expr,
                    name=name.lexeme,
                )
                continue
            question = self._match(TokenKind.QUESTION)
            if question is not None:
                if self.fn_depth == 0:
                    raise SkynetError(
                        "'?' outside of a function",
                        question.line,
                        question.column,
                        self.filename,
                    )
                expr = TryOp(line=question.line, column=question.column, expr=expr)
                continue
            return expr

    def _args(self) -> list:
        args = []
        if self._check(TokenKind.RPAREN):
            return args
        while True:
            args.append(self._expression())
            if self._match(TokenKind.COMMA) is None:
                break
            if self._check(TokenKind.RPAREN):
                break
        return args

    def _primary(self) -> Node:
        token = self._current()
        if token.kind is TokenKind.INT:
            self._advance()
            return IntLit(line=token.line, column=token.column, value=token.value)
        if token.kind is TokenKind.FLOAT:
            self._advance()
            return FloatLit(line=token.line, column=token.column, value=token.value)
        if token.kind is TokenKind.STRING:
            self._advance()
            return StrLit(line=token.line, column=token.column, value=token.value)
        if token.kind is TokenKind.TRUE:
            self._advance()
            return BoolLit(line=token.line, column=token.column, value=True)
        if token.kind is TokenKind.FALSE:
            self._advance()
            return BoolLit(line=token.line, column=token.column, value=False)
        if token.kind is TokenKind.IDENT:
            self._advance()
            return Name(line=token.line, column=token.column, name=token.lexeme)
        if token.kind is TokenKind.OK:
            self._advance()
            self._expect(TokenKind.LPAREN)
            expr = self._expression()
            self._expect(TokenKind.RPAREN)
            return OkLit(line=token.line, column=token.column, expr=expr)
        if token.kind is TokenKind.ERR:
            self._advance()
            self._expect(TokenKind.LPAREN)
            expr = self._expression()
            self._expect(TokenKind.RPAREN)
            return ErrLit(line=token.line, column=token.column, expr=expr)
        if token.kind is TokenKind.LPAREN:
            self._advance()
            if self._match(TokenKind.RPAREN):
                return UnitLit(line=token.line, column=token.column)
            expr = self._expression()
            self._expect(TokenKind.RPAREN)
            return expr
        if token.kind is TokenKind.LBRACKET:
            return self._list(token)
        if token.kind is TokenKind.LBRACE:
            return self._map(token)
        if token.kind is TokenKind.FN:
            self._advance()
            return self._fn_expr(token)
        if token.kind is TokenKind.EOF:
            raise Incomplete(
                "expected expression, found end of input",
                token.line,
                token.column,
                self.filename,
            )
        raise SkynetError(
            f"expected expression, found {found_name(token)}",
            token.line,
            token.column,
            self.filename,
        )

    def _list(self, token: Token) -> ListLit:
        self._advance()
        elements = []
        if not self._check(TokenKind.RBRACKET):
            while True:
                elements.append(self._expression())
                if self._match(TokenKind.COMMA) is None:
                    break
                if self._check(TokenKind.RBRACKET):
                    break
        self._expect(TokenKind.RBRACKET)
        return ListLit(line=token.line, column=token.column, elements=elements)

    def _map(self, token: Token) -> MapLit:
        self._advance()
        entries = []
        if not self._check(TokenKind.RBRACE):
            while True:
                key = self._expression()
                self._expect(TokenKind.COLON)
                value = self._expression()
                entries.append((key, value))
                if self._match(TokenKind.COMMA) is None:
                    break
                if self._check(TokenKind.RBRACE):
                    break
        self._expect(TokenKind.RBRACE)
        return MapLit(line=token.line, column=token.column, entries=entries)

    def _current(self) -> Token:
        return self.tokens[self.pos]

    def _check(self, kind: TokenKind) -> bool:
        return self._current().kind is kind

    def _advance(self) -> Token:
        token = self._current()
        if token.kind is not TokenKind.EOF:
            self.pos += 1
        return token

    def _match(self, kind: TokenKind) -> Token | None:
        if not self._check(kind):
            return None
        return self._advance()

    def _expect(self, kind: TokenKind) -> Token:
        if self._check(kind):
            return self._advance()
        token = self._current()
        message = f"expected {expected_name(kind)}, found {found_name(token)}"
        if token.kind is TokenKind.EOF:
            raise Incomplete(message, token.line, token.column, self.filename)
        raise SkynetError(message, token.line, token.column, self.filename)


def _is_assign_target(node: Node) -> bool:
    if isinstance(node, Name):
        return True
    if isinstance(node, Index):
        return _is_index_place(node.object)
    return False


def _is_index_place(node: Node) -> bool:
    if isinstance(node, (Name, Member)):
        return True
    if isinstance(node, Index):
        return _is_index_place(node.object)
    return False


def parse_source(source: str, filename: str = "<stdin>") -> Program:
    from skynet.lexer import Lexer

    tokens = Lexer(source, filename).tokenize()
    return Parser(tokens, filename).parse()
