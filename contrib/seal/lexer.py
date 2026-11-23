#!/usr/bin/env python3
"""SEAL 3.5.0 — lexer: source text to tokens."""
from __future__ import annotations

import dataclasses

from ast_nodes import SealError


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
                        table = {"n": "\n", "t": "\t", "r": "\r", '"': '"', "\\": "\\"}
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
