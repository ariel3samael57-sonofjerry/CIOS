//! Coverage tests for rept-own (was 107/208): the borrow checker,
//! PlaceTable and Liveness.

use rept_ast::nodes::Stmt;
use rept_lexer::Lexer;
use rept_own::check::BorrowChecker;
use rept_own::place::{Place, PlaceState, PlaceTable};
use rept_own::region::Liveness;
use rept_parser::Parser;

fn check(src: &str) -> rept_own::check::OwnReport {
    let toks = Lexer::new(src).tokenize().unwrap();
    let stmts = Parser::new(toks).parse_program().unwrap();
    BorrowChecker::new().run(&stmts)
}

fn parse(src: &str) -> Vec<Stmt> {
    Parser::new(Lexer::new(src).tokenize().unwrap())
        .parse_program()
        .unwrap()
}

// ------------------------------------------------------------ borrow checker

#[test]
fn double_mut_borrow_on_one_line_is_error() {
    // Two &mut borrows opened on the same line: the first is still live
    // (last_use == current line) when the second opens.
    let r = check("let x = 1\nprint(&mut x, &mut x)");
    assert!(
        r.errors.iter().any(|e| e.contains("another mutable borrow is live")),
        "{:?}",
        r.errors
    );
}

#[test]
fn shared_borrow_while_mut_live_is_error() {
    let r = check("let x = 1\nprint(&mut x, &x)");
    assert!(
        r.errors.iter().any(|e| e.contains("while &mut")),
        "{:?}",
        r.errors
    );
}

#[test]
fn borrow_of_moved_and_unknown_is_error() {
    let r = check("let x = 1\nmove x\nlet y = &x");
    assert!(r.errors.iter().any(|e| e.contains("moved")), "{:?}", r.errors);
    let r = check("let y = &nosuch");
    assert!(r.errors.iter().any(|e| e.contains("unknown place")), "{:?}", r.errors);
}

#[test]
fn move_while_borrowed_is_error() {
    // The borrow handle is used in the same statement as the move, so
    // its last-use line equals the move line and the move is blocked.
    // (A move on a later line is NLL-legal once the borrow is dead.)
    let r = check("let x = [1, 2]\nlet r = &x\nprint(r, move x)");
    assert!(
        r.errors.iter().any(|e| e.contains("cannot move while borrowed")),
        "{:?}",
        r.errors
    );
}

#[test]
fn moves_borrows_and_scopes() {
    let r = check("let x = [1, 2]\nlet r = &x\nprint(r)\nlet y = move x");
    assert!(r.errors.is_empty(), "{:?}", r.errors);
    assert_eq!(r.moves, 1);
    assert_eq!(r.borrows, 1);
    assert!(!r.borrow_ends.is_empty());
    // Borrow ends record (place, start line, last use line).
    assert_eq!(r.borrow_ends[0].0, "x");
    // Field borrow / field move.
    let r = check("struct P { x: Int }\nlet p = P { x: 1 }\nlet r = &p.x\nprint(r)");
    assert!(r.errors.is_empty(), "{:?}", r.errors);
    assert_eq!(r.borrows, 1);
    let r = check("struct P { x: Int }\nlet p = P { x: 1 }\nmove p.x");
    assert!(r.errors.is_empty(), "{:?}", r.errors);
    assert_eq!(r.moves, 1);
}

#[test]
fn fn_and_method_bodies_checked() {
    let r = check("fn f(x) { move x\nmove x }");
    assert!(r.errors.iter().any(|e| e.contains("moved")), "{:?}", r.errors);
    assert_eq!(r.moves, 1);
    let r = check("fn Point::m(self) { move self\nmove self }");
    assert!(r.errors.iter().any(|e| e.contains("moved")), "{:?}", r.errors);
    // Clean function body: no errors, counts roll up.
    let r = check("fn f(x) { let r = &x\nprint(r) }");
    assert!(r.errors.is_empty(), "{:?}", r.errors);
    assert_eq!(r.borrows, 1);
}

#[test]
fn control_flow_scopes() {
    let r = check("let x = 1\nif true { let r = &x\nprint(r) } else { let q = &x\nprint(q) }");
    assert!(r.errors.is_empty(), "{:?}", r.errors);
    assert_eq!(r.borrows, 2);
    let r = check("let x = 1\nwhile false { let r = &x\nprint(r) }");
    assert!(r.errors.is_empty(), "{:?}", r.errors);
    let r = check("for i in [1, 2] { print(i) }");
    assert!(r.errors.is_empty(), "{:?}", r.errors);
    // Manual blocks and fn literals get their own scopes.
    let r = check("let x = 1\nmanual { let r = &x\nprint(r) }");
    assert!(r.errors.is_empty(), "{:?}", r.errors);
    let r = check("let x = 1\nlet f = fn() { move x }");
    assert!(r.errors.is_empty(), "{:?}", r.errors);
    assert_eq!(r.moves, 1);
}

#[test]
fn expr_forms_checked() {
    // Unary, deref, binary, assign, call, index, send, struct literal,
    // range: each check_expr arm runs without spurious errors.
    let r = check(
        "let x = 1\nlet y = -x\nlet z = x + 1\nprint(z)\nlet xs = [1, 2]\nprint(xs[0])\n\
         struct P { x: Int }\nlet p = P { x: 1 }\nlet q = p.x\nlet r = &x\nprint(*r)\n\
         let f = fn(a) { a }\nprint(f(1))\nlet w = 1..5\n",
    );
    assert!(r.errors.is_empty(), "{:?}", r.errors);
    // Agent / struct declarations and spawn are no-ops for the checker.
    let r = check("agent C { state = 0 on Inc(n) { state = state + n } }");
    assert!(r.errors.is_empty(), "{:?}", r.errors);
    let r = check("struct P { x: Int }");
    assert!(r.errors.is_empty(), "{:?}", r.errors);
    let r = check("let c = spawn Counter()");
    assert!(r.errors.is_empty(), "{:?}", r.errors);
    let r = check("let c = spawn_on(\"127.0.0.1:1\", Counter())");
    assert!(r.errors.is_empty(), "{:?}", r.errors);
    let _ = parse("let x = 1");
}

// -------------------------------------------------------------- place table

#[test]
fn place_table_states() {
    let mut t = PlaceTable::default();
    let x = Place::from_ident("x");
    assert_eq!(t.state(&x), None);
    assert!(t.borrow(&x).is_err());
    assert!(t.move_out(&x).is_err());
    t.insert_owned(x.clone());
    assert_eq!(t.state(&x), Some(PlaceState::Owned));
    // Borrow counts accumulate; state of a sub-place walks up to the root.
    t.borrow(&x).unwrap();
    assert_eq!(t.state(&x), Some(PlaceState::Borrowed { count: 1 }));
    t.borrow(&x).unwrap();
    assert_eq!(t.state(&x), Some(PlaceState::Borrowed { count: 2 }));
    let xf = x.field("f");
    assert_eq!(t.state(&xf), Some(PlaceState::Borrowed { count: 2 }));
    assert_eq!(xf.display(), "x.f");
    // Cannot move out while borrowed; force Moved, then borrow/move fail.
    assert!(t.move_out(&x).is_err());
    t.set(x.clone(), PlaceState::Moved);
    assert_eq!(t.state(&x), Some(PlaceState::Moved));
    assert!(t.borrow(&x).unwrap_err().contains("moved"));
    assert!(t.move_out(&x).unwrap_err().contains("moved"));
    // Owned again moves out cleanly.
    t.set(x.clone(), PlaceState::Owned);
    t.move_out(&x).unwrap();
    assert_eq!(t.state(&x), Some(PlaceState::Moved));
}

// ----------------------------------------------------------------- liveness

#[test]
fn liveness_open_touch_live() {
    let mut l = Liveness::default();
    let s0 = l.enter_scope();
    let s1 = l.enter_scope();
    assert_ne!(s0, s1);
    let x = Place::from_ident("x");
    l.open(2, x.clone(), true);
    // Still live on its open line and later (last_use starts at open).
    assert!(l.live_mut_at(2, s1, &x));
    assert!(l.live_at(2, s1, &x));
    // A touch extends last_use; liveness follows.
    l.touch(5, &x);
    assert_eq!(l.end_line(2), Some(5));
    assert!(l.live_at(5, s1, &x));
    assert!(!l.live_at(6, s1, &x));
    // A different scope does not see the borrow.
    assert!(!l.live_at(2, s0, &x));
    // Touching a sub-place extends the borrow of its prefix.
    l.touch(7, &x.field("f"));
    assert_eq!(l.end_line(2), Some(7));
    l.exit_scope();
    l.exit_scope();
}
