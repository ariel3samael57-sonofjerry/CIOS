class BorgLexer:
    def __init__(self, token_class, token_map):
        self.token_class = token_class
        self.token_map = token_map
        self.current_token = None

    def check_token(self, token):
        """Check if the token is a valid token in the lexer."""
        if token in self.token_map:
            return True
        return False

    def insert_token(self, token):
        """Insert a token into the lexer."""
        if token in self.token_map:
            self.current_token = token
            return True
        return False

    def insert_constant(self, constant):
        """Insert a constant into the lexer."""
        if constant in self.token_map:
            self.current_token = constant
            return True
        return False

    def __str__(self):
        """Return a string representation of the lexer."""
        return f"BorgLexer({self.token_class}, {self.token_map})"
