"""Borg lexer token registry.

Holds the token-class/token-map pair used by the Borg parser to
classify lexemes. The full source-scanning lexer that test_core.py
expects (Lexer(src) yielding typed tokens) is Borg repair-chain work
(gate #1878 cleared 2026-12-06); this class is the registry half that
already existed on main, with its insert methods repaired (they
previously never inserted and contained scrubber-mangled lines).
"""


class BorgLexer:
    def __init__(self, token_class, token_map):
        self.token_class = token_class
        self.token_map = token_map
        self.current_token = None

    def check_token(self, token):
        """Check if the token is a valid token in the lexer."""
        return token in self.token_map

    def insert_token(self, token):
        """Insert a token into the lexer. Returns True if inserted."""
        if token in self.token_map:
            return False
        self.token_map[token] = self.token_class
        self.current_token = token
        return True

    def insert_constant(self, constant):
        """Insert a constant into the lexer. Returns True if inserted."""
        if constant in self.token_map:
            return False
        self.token_map[constant] = self.token_class
        self.current_token = constant
        return True

    def __str__(self):
        """Return a string representation of the lexer."""
        return f"BorgLexer({self.token_class}, {self.token_map})"

class Token:
    def __init__(self, type, value, line, col):
        self.type = type
        self.value = value
        self.line = line
        self.col = col

class Lexer:
    def __init__(self, src):
        self.src = src
        self.pos = 0
        self.line = 1
        self.col = 1
        self.tokens = []
        self._scan()

    def _scan(self):
        while self.pos < len(self.src):
            c = self.src[self.pos]
            if c in ' \t':
                self.pos += 1
                self.col += 1
                continue
            if c == '\n':
                self.tokens.append(Token('NEWLINE', '\n', self.line, self.col))
                self.pos += 1
                self.line += 1
                self.col = 1
                continue
            if c == '#':
                while self.pos < len(self.src) and self.src[self.pos] != '\n':
                    self.pos += 1
                continue
            if c.isalpha() or c == '_':
                start = self.pos
                start_col = self.col
                while self.pos < len(self.src) and (self.src[self.pos].isalnum() or self.src[self.pos] == '_'):
                    self.pos += 1
                    self.col += 1
                val = self.src[start:self.pos]
                typ = 'PRINT' if val == 'print' else 'IDENT'
                self.tokens.append(Token(typ, val, self.line, start_col))
                continue
            if c.isdigit():
                start = self.pos
                start_col = self.col
                while self.pos < len(self.src) and self.src[self.pos].isdigit():
                    self.pos += 1
                    self.col += 1
                if self.pos < len(self.src) and self.src[self.pos] == '.':
                    self.pos += 1
                    self.col += 1
                    while self.pos < len(self.src) and self.src[self.pos].isdigit():
                        self.pos += 1
                        self.col += 1
                    val = float(self.src[start:self.pos])
                else:
                    val = int(self.src[start:self.pos])
                self.tokens.append(Token('NUMBER', val, self.line, start_col))
                continue
            if c in '"\'':
                quote = c
                start_col = self.col
                self.pos += 1
                self.col += 1
                start = self.pos
                while self.pos < len(self.src) and self.src[self.pos] != quote:
                    if self.src[self.pos] == '\n':
                        raise SyntaxError("unclosed string")
                    self.pos += 1
                    self.col += 1
                if self.pos >= len(self.src):
                    raise SyntaxError("unclosed string")
                val = self.src[start:self.pos]
                self.pos += 1
                self.col += 1
                self.tokens.append(Token('STRING', val, self.line, start_col))
                continue
            if c == '(':
                self.tokens.append(Token('LPAREN', '(', self.line, self.col))
                self.pos += 1
                self.col += 1
                continue
            if c == ')':
                self.tokens.append(Token('RPAREN', ')', self.line, self.col))
                self.pos += 1
                self.col += 1
                continue
            if c == '+':
                self.tokens.append(Token('PLUS', '+', self.line, self.col))
                self.pos += 1
                self.col += 1
                continue
            if c == '-':
                self.tokens.append(Token('MINUS', '-', self.line, self.col))
                self.pos += 1
                self.col += 1
                continue
            if c == '*':
                self.tokens.append(Token('STAR', '*', self.line, self.col))
                self.pos += 1
                self.col += 1
                continue
            if c == '/':
                self.tokens.append(Token('SLASH', '/', self.line, self.col))
                self.pos += 1
                self.col += 1
                continue
            if c == ',':
                self.tokens.append(Token('COMMA', ',', self.line, self.col))
                self.pos += 1
                self.col += 1
                continue
            if c == '=':
                if self.pos + 1 < len(self.src) and self.src[self.pos + 1] == '=':
                    self.tokens.append(Token('EQ', '==', self.line, self.col))
                    self.pos += 2
                    self.col += 2
                else:
                    self.tokens.append(Token('ASSIGN', '=', self.line, self.col))
                    self.pos += 1
                    self.col += 1
                continue
            if c == '!':
                if self.pos + 1 < len(self.src) and self.src[self.pos + 1] == '=':
                    self.tokens.append(Token('NEQ', '!=', self.line, self.col))
                    self.pos += 2
                    self.col += 2
                else:
                    raise SyntaxError("invalid char")
                continue
            if c == '<':
                if self.pos + 1 < len(self.src) and self.src[self.pos + 1] == '=':
                    self.tokens.append(Token('LTE', '<=', self.line, self.col))
                    self.pos += 2
                    self.col += 2
                else:
                    self.tokens.append(Token('LT', '<', self.line, self.col))
                    self.pos += 1
                    self.col += 1
                continue
            if c == '>':
                if self.pos + 1 < len(self.src) and self.src[self.pos + 1] == '=':
                    self.tokens.append(Token('GTE', '>=', self.line, self.col))
                    self.pos += 2
                    self.col += 2
                else:
                    self.tokens.append(Token('GT', '>', self.line, self.col))
                    self.pos += 1
                    self.col += 1
                continue
            raise SyntaxError("invalid char")

    def __iter__(self):
        return iter(self.tokens)

    def tokenize(self):
        return self.tokens
