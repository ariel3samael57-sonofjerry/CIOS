use rept_lexer::{Lexer, Token};

#[test]
fn tokenizes_hello_world() {
    let toks = Lexer::new(r#"print("hi")"#).tokenize().unwrap();
    assert!(matches!(toks[0], Token::Ident(_)));
    assert!(matches!(toks[1], Token::LParen));
    assert!(matches!(toks[2], Token::Str(_)));
    assert!(matches!(toks[3], Token::RParen));
    assert!(matches!(toks[4], Token::Eof));
}

#[test]
fn tokenizes_ranges() {
    let toks = Lexer::new("0..5 0..=5").tokenize().unwrap();
    assert!(matches!(toks[1], Token::DotDot));
    assert!(matches!(toks[4], Token::DotDotEq));
}