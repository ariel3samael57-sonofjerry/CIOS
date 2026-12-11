"""Recursive-descent parser: Lexer tokens -> AST (borg.ast_nodes)."""

try:
    from borg.ast_nodes import Assign, BinaryOp, Call, Identifier, Literal, UnaryOp
except ImportError:  # direct module execution
    from ast_nodes import Assign, BinaryOp, Call, Identifier, Literal, UnaryOp


_OP_SYMBOLS = {'PLUS': '+', 'MINUS': '-', 'STAR': '*', 'SLASH': '/',
               'EQ': '==', 'NE': '!=', 'LT': '<', 'LE': '<=', 'GT': '>', 'GE': '>='}


class Parser:
    def __init__(self, lexer):
        self.lexer = lexer
        self.tokens = []
        self.pos = 0
    def parse(self):
        self.tokens = [t for t in self.lexer if t.type != 'NEWLINE']
        self.pos = 0
        if not self.tokens:
            raise SyntaxError("empty")
        node = self._statement()
        if self.pos < len(self.tokens):
            raise SyntaxError("trailing")
        return node
    def _statement(self):
        if self._peek('IDENT') and self._peek2('ASSIGN'):
            target = Identifier(self._advance().value)
            self._advance()
            value = self._expr()
            return Assign(target, value)
        return self._expr()
    def _expr(self):
        return self._comparison()
    def _comparison(self):
        node = self._additive()
        while self._peek_in(['EQ','NE','LT','LE','GT','GE']):
            op = _OP_SYMBOLS[self._advance().type]
            right = self._additive()
            node = BinaryOp(op, node, right)
        return node
    def _additive(self):
        node = self._multiplicative()
        while self._peek_in(['PLUS','MINUS']):
            op = _OP_SYMBOLS[self._advance().type]
            right = self._multiplicative()
            node = BinaryOp(op, node, right)
        return node
    def _multiplicative(self):
        node = self._unary()
        while self._peek_in(['STAR','SLASH']):
            op = _OP_SYMBOLS[self._advance().type]
            right = self._unary()
            node = BinaryOp(op, node, right)
        return node
    def _unary(self):
        if self._peek('MINUS'):
            self._advance()
            return UnaryOp('-', self._unary())
        if self._peek('NOT'):
            self._advance()
            return UnaryOp('not', self._unary())
        return self._primary()
    def _primary(self):
        tok = self._advance()
        if tok.type == 'NUMBER':
            return Literal(tok.value)
        if tok.type == 'STRING':
            return Literal(tok.value)
        if tok.type == 'PRINT':
            if not self._peek('LPAREN'):
                raise SyntaxError("unclosed")
            self._advance()
            args = []
            if not self._peek('RPAREN'):
                args.append(self._expr())
                while self._peek('COMMA'):
                    self._advance()
                    args.append(self._expr())
            if not self._peek('RPAREN'):
                raise SyntaxError("unclosed")
            self._advance()
            return Call(Identifier('print'), args)
        if tok.type == 'IDENT':
            if self._peek('LPAREN'):
                self._advance()
                args = []
                if not self._peek('RPAREN'):
                    args.append(self._expr())
                    while self._peek('COMMA'):
                        self._advance()
                        args.append(self._expr())
                if not self._peek('RPAREN'):
                    raise SyntaxError("unclosed")
                self._advance()
                return Call(Identifier(tok.value), args)
            return Identifier(tok.value)
        if tok.type == 'LPAREN':
            node = self._expr()
            if not self._peek('RPAREN'):
                raise SyntaxError("unclosed")
            self._advance()
            return node
        raise SyntaxError("unexpected")
    def _peek(self, t):
        return self.pos < len(self.tokens) and self.tokens[self.pos].type == t
    def _peek2(self, t):
        return self.pos+1 < len(self.tokens) and self.tokens[self.pos+1].type == t
    def _peek_in(self, ts):
        return self.pos < len(self.tokens) and self.tokens[self.pos].type in ts
    def _advance(self):
        if self.pos >= len(self.tokens):
            raise SyntaxError("eof")
        tok = self.tokens[self.pos]
        self.pos += 1
        return tok
