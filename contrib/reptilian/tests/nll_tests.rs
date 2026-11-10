use rept_lexer::Lexer;
use rept_parser::Parser;
use rept_own::check::BorrowChecker;

fn check(src: &str) -> rept_own::check::OwnReport {
    let toks = Lexer::new(src).tokenize().unwrap();
    let stmts = Parser::new(toks).parse_program().unwrap();
    BorrowChecker::new().run(&stmts)
}

#[test]
fn nll_moves_after_last_use() {
    let r = check("let x = 1\nlet y = &x\nprint(y)\nlet z = move x");
    assert!(r.errors.is_empty(), "{:?}", r.errors);
}

#[test]
fn borrow_ends_reported() {
    let r = check("let x = 1\nlet y = &x\nprint(y)");
    let ends = r.borrow_ends.iter().find(|(p, _, _)| p == "x").unwrap();
    assert_eq!(ends.1, 2); // opened at line 2
    assert!(ends.2 >= 3);  // last use at line 3
}