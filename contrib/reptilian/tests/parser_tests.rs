use rept_lexer::Lexer;
use rept_parser::Parser;
use rept_ast::nodes::{Expr, Stmt, TypeAnn};

fn parse(src: &str) -> Vec<Stmt> {
    Parser::new(Lexer::new(src).tokenize().unwrap()).parse_program().unwrap()
}

#[test]
fn typed_let() {
    let s = parse("let x: Int = 1");
    assert!(matches!(&s[0], Stmt::Let { ty: Some(TypeAnn::Int), .. }));
}

#[test]
fn struct_decl() {
    let s = parse("struct Point { x: Int, y: Int }");
    assert!(matches!(&s[0], Stmt::Struct { .. }));
}

#[test]
fn struct_literal() {
    let s = parse("let p = Point { x: 1, y: 2 }");
    assert!(matches!(&s[0], Stmt::Let { value: Expr::StructLit { .. }, .. }));
}

#[test]
fn method_decl() {
    let s = parse("fn Point::sum(self) -> Int { self.x + self.y }");
    assert!(matches!(&s[0], Stmt::Fn { self_ty: Some(_), .. }));
}

#[test]
fn ranges() {
    let s = parse("for i in 0..5 { print(i) }");
    let Stmt::For { iter, .. } = &s[0] else { panic!() };
    assert!(matches!(iter, Expr::Range { inclusive: false, .. }));
}