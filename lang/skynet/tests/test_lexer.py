"""Lexer tests: tokens, comments, escapes, and located errors."""

from __future__ import annotations

import pytest

from skynet.errors import Incomplete, SkynetError
from skynet.lexer import Lexer, TokenKind


def _lex(source: str, filename: str = "<test>"):
    return Lexer(source, filename).tokenize()


def _kinds(source: str):
    return [(token.kind, token.lexeme) for token in _lex(source) if token.kind is not TokenKind.EOF]


def test_keywords_and_identifiers():
    kinds = _kinds("let mut fn return if else while for in true false and or not import as break continue ok Ok Err")
    assert kinds[0] == (TokenKind.LET, "let")
    assert kinds[1] == (TokenKind.MUT, "mut")
    assert (TokenKind.TRUE, "true") in kinds
    assert (TokenKind.FALSE, "false") in kinds
    assert (TokenKind.IDENT, "ok") in kinds
    assert (TokenKind.OK, "Ok") in kinds
    assert (TokenKind.ERR, "Err") in kinds
    assert (TokenKind.AND, "and") in kinds
    assert (TokenKind.OR, "or") in kinds
    assert (TokenKind.NOT, "not") in kinds


def test_positions_and_newline():
    tokens = _lex("let x = 1\n", "a.sky")
    located = [(token.kind, token.line, token.column) for token in tokens]
    assert located == [
        (TokenKind.LET, 1, 1),
        (TokenKind.IDENT, 1, 5),
        (TokenKind.EQ, 1, 7),
        (TokenKind.INT, 1, 9),
        (TokenKind.EOF, 2, 1),
    ]
    assert tokens[-1].kind is TokenKind.EOF


def test_crlf_is_one_newline():
    tokens = _lex("let\r\nx = 1;")
    ident = [token for token in tokens if token.lexeme == "x"][0]
    assert (ident.line, ident.column) == (2, 1)


def test_integers_floats_and_exponents():
    tokens = _lex("010 08 1.50 1e2 1.5e1 0.5")
    values = [token.value for token in tokens if token.kind is not TokenKind.EOF]
    assert values == [10, 8, 1.50, 100.0, 15.0, 0.5]
    assert [token.kind for token in tokens if token.kind is not TokenKind.EOF] == [
        TokenKind.INT,
        TokenKind.INT,
        TokenKind.FLOAT,
        TokenKind.FLOAT,
        TokenKind.FLOAT,
        TokenKind.FLOAT,
    ]


def test_number_does_not_glue_to_a_name():
    with pytest.raises(SkynetError) as caught:
        _lex("0x10")
    assert caught.value.message == "invalid number"
    assert caught.value.column == 1
    with pytest.raises(SkynetError) as caught:
        _lex("1each")
    assert caught.value.message == "invalid number"


def test_string_escapes_and_column():
    tokens = _lex('"hi\\n\\"\\\\"')
    string = tokens[0]
    assert string.kind is TokenKind.STRING
    assert string.value == 'hi\n"\\'
    assert string.column == 1


def test_unknown_escape_points_at_backslash():
    with pytest.raises(SkynetError) as caught:
        _lex(r'"\q"')
    err = caught.value
    assert err.message == "unknown escape '\\q'"
    assert (err.line, err.column) == (1, 2)


def test_unterminated_string():
    with pytest.raises(SkynetError) as caught:
        _lex('"abc\n')
    assert caught.value.message == "unterminated string"
    assert isinstance(caught.value, SkynetError)
    assert not isinstance(caught.value, Incomplete)


def test_line_and_block_comments():
    tokens = _lex("let /*\n*/ x = 1; // tail\n")
    body = [(token.kind, token.lexeme, token.line, token.column) for token in tokens if token.kind is not TokenKind.EOF]
    assert body[0][:2] == (TokenKind.LET, "let")
    assert body[1] == (TokenKind.IDENT, "x", 2, 4)
    assert "tail" not in [token.lexeme for token in tokens]


def test_unterminated_block_comment_is_incomplete():
    with pytest.raises(Incomplete) as caught:
        _lex("/* still open")
    assert caught.value.message == "unterminated block comment"
    assert caught.value.format().startswith("error: unterminated block comment at <test>:1:1")


def test_unexpected_character():
    with pytest.raises(SkynetError) as caught:
        _lex("let x = @;")
    err = caught.value
    assert err.message == "unexpected character '@'"
    assert err.column == 9


def test_operators():
    kinds = [token.kind for token in _lex("== != <= >= < > + - * / % = ( ) { } [ ] , ; : . ?") if token.kind is not TokenKind.EOF]
    assert kinds == [
        TokenKind.EQEQ,
        TokenKind.BANGEQ,
        TokenKind.LTE,
        TokenKind.GTE,
        TokenKind.LT,
        TokenKind.GT,
        TokenKind.PLUS,
        TokenKind.MINUS,
        TokenKind.STAR,
        TokenKind.SLASH,
        TokenKind.PERCENT,
        TokenKind.EQ,
        TokenKind.LPAREN,
        TokenKind.RPAREN,
        TokenKind.LBRACE,
        TokenKind.RBRACE,
        TokenKind.LBRACKET,
        TokenKind.RBRACKET,
        TokenKind.COMMA,
        TokenKind.SEMI,
        TokenKind.COLON,
        TokenKind.DOT,
        TokenKind.QUESTION,
    ]


def test_slash_slash_is_a_comment_not_an_operator():
    tokens = _lex("1 // 2\n;")
    kinds = [token.kind for token in tokens]
    assert kinds == [TokenKind.INT, TokenKind.SEMI, TokenKind.EOF]


def test_bom_is_ignored():
    tokens = _lex("\ufefflet x = 1;")
    assert tokens[0].kind is TokenKind.LET
    assert tokens[0].column == 1
