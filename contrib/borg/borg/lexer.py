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

<!-- drafted by the CIOS dev queue (job #1889, model tier mid); merged on green CI, reported -->
## Design

The `BorgLexer` class is designed as a foundational component for parsing input streams into meaningful tokens based on predefined rules. It encapsulates the logic necessary to identify and categorize tokens, ensuring that they conform to the syntax defined by the system's language.

The class is initialized with a `token_class` which specifies the type of tokens it can handle, and a `token_map` that maps strings to their corresponding token types. This design allows for flexibility in extending the lexer's capabilities without altering its core structure.

Key methods include `check_token`, `insert_token`, and `insert_constant`. These methods facilitate the verification and insertion of tokens into the lexer's state, ensuring that only valid tokens are processed. The `__str__` method provides a human-readable representation of the lexer's current state, aiding in debugging and development.

Overall, the `BorgLexer` class serves as a robust base for building more complex parsers, enabling the CIOS kernel to efficiently process input data according to its specified grammar.
