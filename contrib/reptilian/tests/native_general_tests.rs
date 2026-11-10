use rept_lexer::Lexer;
use rept_native::lower::is_native_eligible;
use rept_parser::Parser;
use rept_ast::nodes::Stmt;

fn parse(src: &str) -> Vec<Stmt> {
    Parser::new(Lexer::new(src).tokenize().unwrap()).parse_program().unwrap()
}

#[test]
fn fib_is_eligible() {
    let stmts = parse("fn fib(n: Int) -> Int { if n < 2 { n } else { fib(n-1) + fib(n-2) } }");
    let Stmt::Fn { params, ret, body, .. } = &stmts[0] else { panic!() };
    assert!(is_native_eligible(params, ret, body));
}

#[test]
fn float_fn_is_eligible() {
    let stmts = parse("fn half(x: Float) -> Float { x / 2.0 }");
    let Stmt::Fn { params, ret, body, .. } = &stmts[0] else { panic!() };
    assert!(is_native_eligible(params, ret, body));
}

#[test]
fn untyped_not_eligible() {
    let stmts = parse("fn add(a, b) { a + b }");
    let Stmt::Fn { params, ret, body, .. } = &stmts[0] else { panic!() };
    assert!(!is_native_eligible(params, ret, body));
}

#[test]
fn struct_not_eligible_yet() {
    let stmts = parse("struct P { x: Int }");
    let Stmt::Struct { .. } = &stmts[0] else { panic!() };
    // Struct types are not yet in the scalar subset.
    let params: Vec<(String, Option<rept_ast::nodes::TypeAnn>)> = vec![];
    let ret = Some(rept_ast::nodes::TypeAnn::Struct {
        name: "P".into(), generics: vec![],
    });
    let body: Vec<Stmt> = vec![];
    assert!(!is_native_eligible(&params, &ret, &body));
}