use rept_arena::check::ArenaChecker;
use rept_lexer::Lexer;
use rept_parser::Parser;

fn check(src: &str) -> rept_arena::check::ArenaReport {
    let toks = Lexer::new(src).tokenize().unwrap();
    let stmts = Parser::new(toks).parse_program().unwrap();
    ArenaChecker::new().run(&stmts)
}

#[test]
fn arena_alloc_inside_block_passes() {
    let r = check("fn main() { arena { let p = arena.alloc(64) } }");
    assert!(r.errors.is_empty(), "{:?}", r.errors);
    assert_eq!(r.allocs, 1);
}

#[test]
fn arena_alloc_outside_block_fails() {
    let r = check("fn main() { let p = arena.alloc(64) }");
    assert!(r.errors.iter().any(|e| e.contains("outside")));
}

#[test]
fn free_on_arena_alloc_fails() {
    let r = check("fn main() { arena { let p = arena.alloc(64)\nfree(p) } }");
    assert!(r.errors.iter().any(|e| e.contains("cannot free")));
}