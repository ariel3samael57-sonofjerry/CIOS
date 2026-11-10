use rept_lexer::Lexer;
use rept_parser::Parser;
use rept_own::check::BorrowChecker;

fn check(src: &str) -> rept_own::check::OwnReport {
    let toks = Lexer::new(src).tokenize().unwrap();
    let stmts = Parser::new(toks).parse_program().unwrap();
    BorrowChecker::new().run(&stmts)
}

#[test]
fn double_move_is_error() {
    let r = check("let x = 1\nmove x\nmove x");
    assert!(r.errors.iter().any(|e| e.contains("moved")));
}

#[test]
fn use_after_move_is_error() {
    let r = check("let x = [1,2]\nmove x\nprint(x)");
    assert!(r.errors.iter().any(|e| e.contains("moved")));
}

#[test]
fn borrow_then_use_ok() {
    let r = check("let x = 1\nlet y = &x\nprint(x)\nprint(y)");
    assert!(r.errors.is_empty(), "{:?}", r.errors);
}

#[test]
fn nll_lets_move_after_last_use() {
    let r = check("let x = [1,2]\nlet r = &x\nprint(r)\nlet y = move x");
    // NLL: `r`'s last use was on line 3; line 4 move is fine.
    assert!(r.errors.is_empty(), "{:?}", r.errors);
}