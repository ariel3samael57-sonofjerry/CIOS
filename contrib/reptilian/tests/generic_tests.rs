use rept_lexer::Lexer;
use rept_parser::Parser;
use rept_types::check::Checker;

fn check(src: &str) -> rept_types::check::Report {
    let toks = Lexer::new(src).tokenize().unwrap();
    let stmts = Parser::new(toks).parse_program().unwrap();
    Checker::new().run(&stmts)
}

#[test]
fn generic_struct_parses() {
    let r = check(r#"
        struct Box<T> { value: T }
        fn unwrap<T>(b: Box<T>) -> T { b.value }
    "#);
    assert!(r.errors.is_empty(), "{:?}", r.errors);
}

#[test]
fn typed_list_annotation() {
    let r = check("let xs: List<Int> = [1, 2, 3]");
    assert!(r.errors.is_empty(), "{:?}", r.errors);
}