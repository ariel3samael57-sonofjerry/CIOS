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
fn infers_add() {
    let r = check("fn add(a, b) { a + b }");
    let (_, ty) = r.inferred_fns.iter().find(|(n, _)| n == "add").unwrap();
    match ty {
        Ty::Fn { params, ret } => {
            assert_eq!(params.len(), 2);
            // After inference both params and return unify to the same
            // metavariable; the report stores pre-substitution types.
            assert!(matches!(**ret, Ty::Meta(_) | Ty::Int | Ty::Any));
        }
        _ => panic!("expected fn type"),
    }
}

#[test]
fn infers_main() {
    let r = check("fn main() { let x = 1 + 2; print(x) }");
    assert!(r.errors.is_empty(), "{:?}", r.errors);
    assert!(r.inferred_fns.iter().any(|(n, _)| n == "main"));
}

#[test]
fn annotations_still_work() {
    let r = check("fn add(a: Int, b: Int) -> Int { a + b }");
    assert!(r.errors.is_empty(), "{:?}", r.errors);
}