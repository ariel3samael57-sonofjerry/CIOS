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

def test_interpreter_handles_arithmetic(capsys):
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
    with pytest.raises(SyntaxError):
        lexer = Lexer(src)
        parser = Parser(lexer)
        parser.parse()

if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__]))
