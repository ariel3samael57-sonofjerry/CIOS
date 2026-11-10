use rept_fmt::printer::Printer;
use rept_lexer::Lexer;
use rept_parser::Parser;

fn fmt(src: &str) -> String {
    let toks = Lexer::new(src).tokenize().unwrap();
    let stmts = Parser::new(toks).parse_program().unwrap();
    Printer::new().format(&stmts)
}

#[test]
fn idempotent() {
    let src = "fn add(a, b) { a + b }\nlet x = 1\n";
    let once = fmt(src);
    let twice = fmt(&once);
    assert_eq!(once, twice);
}

#[test]
fn struct_roundtrips() {
    let src = "struct Point { x: Int, y: Int }\n";
    let out = fmt(src);
    assert!(out.contains("struct Point {"));
    assert!(out.contains("x: Int"));
}