use rept_lexer::Lexer;
use rept_parser::Parser;
use rept_types::check::Checker;

fn check(src: &str) -> rept_types::check::Report {
    let toks = Lexer::new(src).tokenize().unwrap();
    let stmts = Parser::new(toks).parse_program().unwrap();
    Checker::new().run(&stmts)
}

#[test]
fn strict_accepts_fully_typed() {
    let r = check("fn fib(n: Int) -> Int { if n < 2 { n } else { fib(n - 1) + fib(n - 2) } }");
    assert!(r.is_strict_ok(), "errors: {:?}", r.errors);
}

#[test]
fn strict_rejects_untyped() {
    let r = check("fn f(x) { x }");
    assert!(!r.is_strict_ok());
}

#[test]
fn struct_types_checked() {
    let r = check(r#"
        struct Point { x: Int, y: Int }
        fn make() -> Point { Point { x: 1, y: 2 } }
    "#);
    assert!(r.errors.is_empty(), "{:?}", r.errors);
}