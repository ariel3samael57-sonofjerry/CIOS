use rept_lexer::Lexer;
use rept_native::lower::is_native_eligible;
use rept_parser::Parser;
use rept_ast::nodes::Stmt;

fn parse(src: &str) -> Vec<Stmt> {
    Parser::new(Lexer::new(src).tokenize().unwrap()).parse_program().unwrap()
}

#[test]
fn struct_fn_is_eligible() {
    let stmts = parse("fn sum(p: Point) -> Int { p.x + p.y }");
    let Stmt::Fn { params, ret, body, .. } = &stmts[0] else { panic!() };
    assert!(is_native_eligible(params, ret, body));
}

#[test]
fn manual_fn_is_eligible() {
    let stmts = parse("fn f() -> Int { manual { let p = alloc(8); free(p) }; 0 }");
    let Stmt::Fn { params, ret, body, .. } = &stmts[0] else { panic!() };
    assert!(is_native_eligible(params, ret, body));
}