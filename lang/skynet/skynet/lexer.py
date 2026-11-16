"""Lexer for Skynet v0.1. Columns count Unicode code points, starting at 1."""

from __future__ import annotations

import math
from dataclasses import dataclass
from enum import Enum

from skynet.errors import Incomplete, SkynetError


class TokenKind(Enum):
    EOF = "end of input"
    IDENT = "identifier"
    INT = "integer"
    FLOAT = "float"
    STRING = "string"
    LET = "let"
    MUT = "mut"
    FN = "fn"
    RETURN = "return"
    IF = "if"
    ELSE = "else"
    WHILE = "while"
    FOR = "for"
    IN = "in"
    TRUE = "true"
    FALSE = "false"
    AND = "and"
    OR = "or"
    NOT = "not"
    IMPORT = "import"
    AS = "as"
    BREAK = "break"
    CONTINUE = "continue"
    OK = "Ok"
    ERR = "Err"
    PLUS = "+"
    MINUS = "-"
    STAR = "*"
    SLASH = "/"
    PERCENT = "%"
    EQ = "="
    EQEQ = "=="
    BANGEQ = "!="
    LT = "<"
    LTE = "<="
    GT = ">"
    GTE = ">="
    LPAREN = "("
    RPAREN = ")"
    LBRACE = "{"
    RBRACE = "}"
    LBRACKET = "["
    RBRACKET = "]"
    COMMA = ","
    SEMI = ";"
    COLON = ":"
    DOT = "."
    QUESTION = "?"


KEYWORDS: dict[str, TokenKind] = {
    "let": TokenKind.LET,
    "mut": TokenKind.MUT,
    "fn": TokenKind.FN,
    "return": TokenKind.RETURN,
    "if": TokenKind.IF,
    "else": TokenKind.ELSE,
    "while": TokenKind.WHILE,
    "for": TokenKind.FOR,
    "in": TokenKind.IN,
    "true": TokenKind.TRUE,
    "false": TokenKind.FALSE,
    "and": TokenKind.AND,
    "or": TokenKind.OR,
    "not": TokenKind.NOT,
    "import": TokenKind.IMPORT,
    "as": TokenKind.AS,
    "break": TokenKind.BREAK,
    "continue": TokenKind.CONTINUE,
    "Ok": TokenKind.OK,
    "Err": TokenKind.ERR,
}

_TWO_CHAR = {
    "==": TokenKind.EQEQ,
    "!=": TokenKind.BANGEQ,
    "<=": TokenKind.LTE,
    ">=": TokenKind.GTE,
}

_ONE_CHAR = {
    "+": TokenKind.PLUS,
    "-": TokenKind.MINUS,
    "*": TokenKind.STAR,
    "/": TokenKind.SLASH,
    "%": TokenKind.PERCENT,
    "=": TokenKind.EQ,
    "<": TokenKind.LT,
    ">": TokenKind.GT,
    "(": TokenKind.LPAREN,
    ")": TokenKind.RPAREN,
    "{": TokenKind.LBRACE,
    "}": TokenKind.RBRACE,
    "[": TokenKind.LBRACKET,
    "]": TokenKind.RBRACKET,
    ",": TokenKind.COMMA,
    ";": TokenKind.SEMI,
    ":": TokenKind.COLON,
    ".": TokenKind.DOT,
    "?": TokenKind.QUESTION,
}

_ESCAPES = {"n": "\n", "t": "\t", "r": "\r", "\\": "\\", '"': '"'}


@dataclass(slots=True)
class Token:
    kind: TokenKind
    lexeme: str
    value: object
    line: int
    column: int


def expected_name(kind: TokenKind) -> str:
    if kind in (
        TokenKind.IDENT,
        TokenKind.INT,
        TokenKind.FLOAT,
        TokenKind.STRING,
        TokenKind.EOF,
    ):
        return kind.value
    return repr(kind.value)


def found_name(token: Token) -> str:
    if token.kind is TokenKind.EOF:
        return "end of input"
    if token.kind is TokenKind.STRING:
        return "string"
    return repr(token.lexeme)


class Lexer:
    def __init__(self, source: str, filename: str = "<stdin>") -> None:
        if source.startswith("\ufeff"):
            source = source[1:]
        self.source = source
        self.filename = filename
        self.pos = 0
        self.line = 1
        self.col = 1

    def tokenize(self) -> list[Token]:
        tokens: list[Token] = []
        while True:
            token = self._next()
            tokens.append(token)
            if token.kind is TokenKind.EOF:
                return tokens

    def _eof(self) -> bool:
        return self.pos >= len(self.source)

    def peek(self, offset: int = 0) -> str:
        index = self.pos + offset
        if index >= len(self.source):
            return ""
        return self.source[index]

    def advance(self) -> str:
        ch = self.source[self.pos]
        self.pos += 1
        if ch == "\n":
            self.line += 1
            self.col = 1
        elif ch == "\r":
            if not self._eof() and self.source[self.pos] == "\n":
                self.pos += 1
            self.line += 1
            self.col = 1
        else:
            self.col += 1
        return ch

    def _next(self) -> Token:
        self._skip()
        if self._eof():
            return Token(TokenKind.EOF, "", None, self.line, self.col)
        ch = self.peek()
        if _ident_start(ch):
            return self._ident()
        if _digit(ch):
            return self._number()
        if ch == '"':
            return self._string()
        pair = ch + self.peek(1)
        if pair in _TWO_CHAR:
            line, column = self.line, self.col
            self.advance()
            self.advance()
            return Token(_TWO_CHAR[pair], pair, pair, line, column)
        if ch in _ONE_CHAR:
            line, column = self.line, self.col
            self.advance()
            return Token(_ONE_CHAR[ch], ch, ch, line, column)
        raise SkynetError(
            f"unexpected character {ch!r}",
            self.line,
            self.col,
            self.filename,
        )

    def _skip(self) -> None:
        while not self._eof():
            ch = self.peek()
            if ch in " \t":
                self.advance()
                continue
            if ch in "\r\n":
                self.advance()
                continue
            if ch == "/" and self.peek(1) == "/":
                self.advance()
                self.advance()
                while not self._eof() and self.peek() not in "\r\n":
                    self.advance()
                continue
            if ch == "/" and self.peek(1) == "*":
                self._block_comment()
                continue
            return

    def _block_comment(self) -> None:
        line, column = self.line, self.col
        self.advance()
        self.advance()
        while not self._eof():
            if self.peek() == "*" and self.peek(1) == "/":
                self.advance()
                self.advance()
                return
            self.advance()
        raise Incomplete("unterminated block comment", line, column, self.filename)

    def _ident(self) -> Token:
        line, column = self.line, self.col
        start = self.pos
        self.advance()
        while _ident_continue(self.peek()):
            self.advance()
        text = self.source[start : self.pos]
        kind = KEYWORDS.get(text, TokenKind.IDENT)
        value: object = text
        if kind is TokenKind.TRUE:
            value = True
        elif kind is TokenKind.FALSE:
            value = False
        return Token(kind, text, value, line, column)

    def _number(self) -> Token:
        line, column = self.line, self.col
        start = self.pos
        while _digit(self.peek()):
            self.advance()
        is_float = False
        if self.peek() == "." and _digit(self.peek(1)):
            is_float = True
            self.advance()
            while _digit(self.peek()):
                self.advance()
        # Membership against a string would treat EOF as a match: "" in "eE" is true.
        if self.peek() in ("e", "E"):
            is_float = True
            self.advance()
            if self.peek() in ("+", "-"):
                self.advance()
            if not _digit(self.peek()):
                raise SkynetError("invalid number", line, column, self.filename)
            while _digit(self.peek()):
                self.advance()
        if _ident_continue(self.peek()):
            raise SkynetError("invalid number", line, column, self.filename)
        text = self.source[start : self.pos]
        if is_float:
            try:
                value = float(text)
            except ValueError:
                raise SkynetError("invalid number", line, column, self.filename) from None
            if not math.isfinite(value):
                raise SkynetError("invalid number", line, column, self.filename)
            return Token(TokenKind.FLOAT, text, value, line, column)
        return Token(TokenKind.INT, text, int(text), line, column)

    def _string(self) -> Token:
        line, column = self.line, self.col
        self.advance()
        chars: list[str] = []
        while not self._eof():
            ch = self.peek()
            if ch == '"':
                self.advance()
                text = "".join(chars)
                return Token(TokenKind.STRING, text, text, line, column)
            if ch in "\r\n":
                raise SkynetError("unterminated string", line, column, self.filename)
            if ch == "\\":
                esc_line, esc_col = self.line, self.col
                self.advance()
                if self._eof():
                    raise SkynetError("unterminated string", line, column, self.filename)
                esc = self.peek()
                mapped = _ESCAPES.get(esc)
                if mapped is None:
                    raise SkynetError(
                        f"unknown escape '\\{esc}'",
                        esc_line,
                        esc_col,
                        self.filename,
                    )
                chars.append(mapped)
                self.advance()
                continue
            chars.append(ch)
            self.advance()
        raise SkynetError("unterminated string", line, column, self.filename)


def _digit(ch: str) -> bool:
    return len(ch) == 1 and "0" <= ch <= "9"


def _ident_start(ch: str) -> bool:
    return len(ch) == 1 and (ch == "_" or "A" <= ch <= "Z" or "a" <= ch <= "z")


def _ident_continue(ch: str) -> bool:
    return _ident_start(ch) or _digit(ch)


def is_identifier(name: str) -> bool:
    """True when `name` is an identifier and not a keyword."""
    if not name or not _ident_start(name[0]):
        return False
    if not all(_ident_continue(ch) for ch in name):
        return False
    return name not in KEYWORDS
