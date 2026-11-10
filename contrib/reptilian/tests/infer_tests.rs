use rept_lexer::Lexer;
use rept_parser::Parser;
use rept_types::check::Checker;
use rept_types::ty::Ty;

fn check(src: &str) -> rept_types::check::Report {
    let toks = Lexer::new(src).tokenize().unwrap();
    let stmts = Parser::new(toks).parse_program().unwrap();
    Checker::new().run(&stmts)
}

#[test]
fn infers_int() {
    let r = check("let x = 1 + 2");
    let (_, ty) = r.inferred_lets.iter().find(|(n, _)| n == "x").unwrap();
    assert_eq!(*ty, Ty::Int);
}

#[test]
fn infers_float() {
    let r = check("let x = 3.14");
    let (_, ty) = r.inferred_lets.iter().find(|(n, _)| n == "x").unwrap();
    assert_eq!(*ty, Ty::Float);
}

#[test]
fn infers_list_of_int() {
    let r = check("let xs = [1, 2, 3]");
    let (_, ty) = r.inferred_lets.iter().find(|(n, _)| n == "xs").unwrap();
    assert!(matches!(ty, Ty::List(Some(_))));
}

#[test]
fn annotation_still_works() {
    let r = check("let x: Int = 1");
    assert!(r.errors.is_empty(), "{:?}", r.errors);
}

#[test]
fn annotation_mismatch_errors() {
    let r = check(r#"let x: Int = "hello""#);
    assert!(!r.errors.is_empty());
}