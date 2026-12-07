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

class Lexer: pass
