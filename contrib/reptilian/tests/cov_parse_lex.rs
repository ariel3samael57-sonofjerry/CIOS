//! Coverage tests for rept-lexer (was 117/136) and rept-parser
//! (was 327/420): token shapes, comments/escapes, and the parser's
//! less-travelled productions and error paths.

use rept_ast::nodes::{Expr, Stmt};
use rept_lexer::{Lexer, Token};
use rept_parser::Parser;

fn toks(src: &str) -> Vec<Token> {
    Lexer::new(src).tokenize().unwrap()
}

fn parse(src: &str) -> Vec<Stmt> {
    Parser::new(toks(src)).parse_program().unwrap()
}

fn parse_err(src: &str) -> String {
    Parser::new(Lexer::new(src).tokenize().unwrap())
        .parse_program()
        .unwrap_err()
}

// --------------------------------------------------------------------- lexer

#[test]
fn lexer_keywords_and_types() {
    let cases = [
        ("let", Token::Let),
        ("fn", Token::Fn),
        ("agent", Token::Agent),
        ("on", Token::On),
        ("state", Token::State),
        ("spawn", Token::Spawn),
        ("spawn_on", Token::SpawnOn),
        ("self", Token::SelfKw),
        ("receive", Token::Receive),
        ("if", Token::If),
        ("else", Token::Else),
        ("while", Token::While),
        ("for", Token::For),
        ("in", Token::In),
        ("return", Token::Return),
        ("true", Token::True),
        ("false", Token::False),
        ("nil", Token::Nil),
        ("and", Token::And),
        ("or", Token::Or),
        ("not", Token::Not),
        ("struct", Token::Struct),
        ("move", Token::Move),
        ("shared", Token::Shared),
        ("manual", Token::Manual),
        ("arena", Token::Arena),
        ("Tensor", Token::TyTensor),
        ("Int", Token::TyInt),
        ("Float", Token::TyFloat),
        ("Str", Token::TyStr),
        ("Bool", Token::TyBool),
        ("Nil", Token::TyNil),
        ("Any", Token::TyAny),
    ];
    for (word, want) in cases {
        let t = toks(word);
        assert_eq!(t[0], want, "word: {word}");
        assert_eq!(t[1], Token::Eof);
    }
    // Identifiers, numbers, floats.
    assert!(matches!(toks("foo_bar9")[0], Token::Ident(_)));
    assert!(matches!(toks("42")[0], Token::Int(42)));
    assert!(matches!(toks("3.14")[0], Token::Float(_)));
    // `1.` is an int followed by a dot (no digit after the dot).
    assert!(matches!(toks("1.")[0], Token::Int(1)));
    assert!(matches!(toks("1.")[1], Token::Dot));
}

#[test]
fn lexer_punctuation() {
    let cases = [
        (";", Token::Semi),
        ("(", Token::LParen),
        (")", Token::RParen),
        ("{", Token::LBrace),
        ("}", Token::RBrace),
        ("[", Token::LBracket),
        ("]", Token::RBracket),
        (",", Token::Comma),
        (":", Token::Colon),
        ("::", Token::ColonColon),
        ("!", Token::Bang),
        ("!=", Token::NotEq),
        ("+", Token::Plus),
        ("*", Token::Star),
        ("/", Token::Slash),
        ("&", Token::Amp),
        (".", Token::Dot),
        ("..", Token::DotDot),
        ("..=", Token::DotDotEq),
        ("-", Token::Minus),
        ("->", Token::Arrow),
        ("=", Token::Assign),
        ("==", Token::EqEq),
        ("<", Token::Lt),
        ("<=", Token::Le),
        (">", Token::Gt),
        (">=", Token::Ge),
    ];
    for (text, want) in cases {
        assert_eq!(toks(text)[0], want, "text: {text}");
    }
}

#[test]
fn lexer_comments_strings_errors() {
    // `#` comments run to end of line and are skipped.
    let t = toks("# hello\nlet x = 1 # trailing");
    assert!(matches!(t[0], Token::Let));
    assert!(matches!(t[1], Token::Ident(_)));
    // String escapes.
    assert!(matches!(toks("\"a\\nb\\tc\\\"d\\\\e\"")[0], Token::Str(ref s) if s == "a\nb\tc\"d\\e"));
    // Unknown escapes keep the literal character.
    assert!(matches!(toks("\"\\q\"")[0], Token::Str(ref s) if s == "q"));
    // Unterminated string and unexpected characters are errors.
    assert!(Lexer::new("\"abc").tokenize().is_err());
    assert!(Lexer::new("\"abc\\").tokenize().is_err());
    assert!(Lexer::new("@").tokenize().unwrap_err().contains("unexpected char"));
    // Integer overflow is a lex error.
    assert!(Lexer::new("99999999999999999999999").tokenize().is_err());
}

// -------------------------------------------------------------------- parser

#[test]
fn parser_generics_and_methods() {
    let s = parse("fn f<T, U>(x: T, y: U) -> T { x }");
    assert!(matches!(&s[0], Stmt::Fn { generics, .. } if generics.len() == 2));
    let s = parse("struct Pair<T, U> { a: T, b: U }");
    assert!(matches!(&s[0], Stmt::Struct { generics, fields, .. }
        if generics.len() == 2 && fields.len() == 2));
    let s = parse("struct P { x: Int, }");
    assert!(matches!(&s[0], Stmt::Struct { .. }));
    let s = parse("fn Box::get<T>(self) -> T { self.v }");
    assert!(matches!(&s[0], Stmt::Fn { self_ty: Some(_), generics, .. }
        if generics.len() == 1));
    // Stray semicolons are skipped.
    let s = parse(";; let x = 1;;");
    assert_eq!(s.len(), 1);
}

#[test]
fn parser_control_flow_forms() {
    // else-if chains nest an If inside the else arm.
    let s = parse("if true { 1 } else if false { 2 } else { 3 }");
    match &s[0] {
        Stmt::If { els: Some(e), .. } => {
            assert!(matches!(&e[0], Stmt::If { .. }));
        }
        _ => panic!("not an if-chain"),
    }
    // Empty list / map, spawn forms, send chains, postfix chains.
    let s = parse("let a = []\nlet b = {}\nlet c = spawn Counter()\nlet d = spawn_on(\"a\", Counter())");
    assert_eq!(s.len(), 4);
    assert!(matches!(&s[2], Stmt::Let { value: Expr::Spawn { .. }, .. }));
    assert!(matches!(&s[3], Stmt::Let { value: Expr::SpawnOn { .. }, .. }));
    let s = parse("a ! M(1) ! N(2)");
    assert!(matches!(&s[0], Stmt::Expr(Expr::Send { .. })));
    let s = parse("a.b.c(1)[0]");
    assert!(matches!(&s[0], Stmt::Expr(Expr::Index { .. })));
    // Unary chains and `state` / `receive` as ordinary identifiers.
    let s = parse("let x = - -5\nlet y = not not true\nlet z = state + 1\nreceive()");
    assert_eq!(s.len(), 4);
    assert!(matches!(&s[3], Stmt::Expr(Expr::Call { .. })));
}

#[test]
fn parser_type_forms() {
    // Every parse_type production, via let annotations.
    for src in [
        "let a: List = [1]",
        "let b: List<Int> = [1]",
        "let c: Map = {}",
        "let d: Map<Str, Int> = {}",
        "let e: &Int = &x",
        "let f: &mut Int = &mut x",
        "let g: shared(Int) = shared(1)",
        "let h: fn(Int) -> Int = fn(x) { x }",
        "let i: fn() -> Int = fn() { 1 }",
        "let j: Tensor<Float, (2, 3)> = Tensor::zeros(2, 3)",
        "let k: Tensor<Float, ()> = Tensor::zeros(0, 0)",
        "let l: T = x",
        "let m: Box<Int> = Box { v: 1 }",
    ] {
        let s = parse(src);
        assert!(matches!(&s[0], Stmt::Let { ty: Some(_), .. }), "src: {src}");
    }
    // Lowercase type names become Var; uppercase become Struct.
    let s = parse("let x: foo = 1");
    assert!(matches!(&s[0], Stmt::Let { ty: Some(rept_ast::nodes::TypeAnn::Var { .. }), .. }));
}

#[test]
fn parser_errors() {
    for (src, frag) in [
        ("let = 1", "expected identifier"),
        ("let x 1", "expected Assign"),
        ("fn (", "expected identifier"),
        ("fn f() {", "unexpected token"),
        ("1 +", "unexpected token"),
        ("struct P { x }", "expected Colon"),
        ("agent A { foo }", "unexpected token in agent"),
        ("let t: Tensor<Float, (-1, 2)> = Tensor::zeros(1, 1)", "integer literals"),
        ("let t: Tensor<Float, (N, 2)> = Tensor::zeros(1, 1)", "integer literals"),
        ("let p = Point { x: }", "unexpected token"),
        ("let x = ", "unexpected token"),
        ("fn f(a: Int, ) -> Int { a }", "expected identifier"),
    ] {
        let err = parse_err(src);
        assert!(err.contains(frag), "src: {src} err: {err}");
    }
}
