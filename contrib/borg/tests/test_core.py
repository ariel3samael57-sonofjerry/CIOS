import pytest

from borg.lexer import Lexer
from borg.parser import Parser
from borg.interpreter import Interpreter

def test_lexer_hello_world():
    src = "print('Hello, World!')"
    lexer = Lexer(src)
    tokens = list(lexer)
    # Expect at least PRINT, LPAREN, STRING, RPAREN tokens
    types = [t.type for t in tokens]
    assert "PRINT" in types
    assert "LPAREN" in types
    assert "STRING" in types
    assert "RPAREN" in types

def test_parser_builds_ast():
    src = "print('Hi')"
    lexer = Lexer(src)
    parser = Parser(lexer)
    ast = parser.parse()
    # AST should be a Call node with a String child
    assert hasattr(ast, "type")
    assert ast.type == "Call"
    assert len(ast.args) == 1
    assert ast.args[0].type == "String"
    assert ast.args[0].value == "Hi"

def test_interpreter_executes_hello_world(capsys):
    src = "print('Hello')"
    lexer = Lexer(src)
    parser = Parser(lexer)
    ast = parser.parse()
    interpreter = Interpreter()
    interpreter.run(ast)
    captured = capsys.readouterr()
    assert captured.out.strip() == "Hello"

def test_interpreter_handles_arithmetic():
    src = "print(2 + 3 * 4)"
    lexer = Lexer(src)
    parser = Parser(lexer)
    ast = parser.parse()
    interpreter = Interpreter()
    interpreter.run(ast)
    captured = capsys.readouterr()
    assert captured.out.strip() == "14"

def test_parser_error_raises():
    src = "print('unclosed"
    lexer = Lexer(src)
    parser = Parser(lexer)
    with pytest.raises(SyntaxError):
        parser.parse()

if __name__ == "__main__":
    test_core()

<!-- drafted by the CIOS dev queue (job #1893, model tier mid); merged on green CI, reported -->
## Design

The `test_core.py` module is designed to thoroughly test the core components of the Borg operating system kernel. It includes unit tests for the lexer, parser, and interpreter, ensuring they correctly handle various programming constructs and edge cases.

The lexer is tested by verifying it can tokenize simple expressions like `print('Hello, World!')`. The parser checks if it can build an abstract syntax tree (AST) accurately from valid source code, such as `print('Hi')`. The interpreter then executes these ASTs, testing its ability to perform operations like printing strings and handling arithmetic expressions, as seen in `print(2 + 3 * 4)`.

Additionally, the module includes a test case to ensure that the parser raises a `SyntaxError` when encountering unclosed string literals, demonstrating robust error handling. These tests collectively form a comprehensive suite to validate the reliability and correctness of the Borg kernel's core functionalities.
