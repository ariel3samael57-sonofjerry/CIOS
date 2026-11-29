//! Coverage tests for rept-arena (was 45/105) and rept-manual
//! (was 53/94): the Arena bump allocator, the ManualHeap, and both
//! static checkers.

use rept_arena::arena::Arena;
use rept_arena::check::ArenaChecker;
use rept_lexer::Lexer;
use rept_manual::allocate::ManualHeap;
use rept_manual::check::ManualChecker;
use rept_parser::Parser;

fn arena_check(src: &str) -> rept_arena::check::ArenaReport {
    let toks = Lexer::new(src).tokenize().unwrap();
    let stmts = Parser::new(toks).parse_program().unwrap();
    ArenaChecker::new().run(&stmts)
}

fn manual_check(src: &str) -> rept_manual::check::ManualReport {
    let toks = Lexer::new(src).tokenize().unwrap();
    let stmts = Parser::new(toks).parse_program().unwrap();
    ManualChecker::new().run(&stmts)
}

// --------------------------------------------------------------------- Arena

#[test]
fn arena_alloc_reserve_reset() {
    let a = Arena::new();
    assert_eq!(a.capacity(), 0);
    assert_eq!(a.used(), 0);
    assert_eq!(a.peak(), 0);
    // No capacity yet: any alloc fails -- and even the failed alloc
    // burns 1 byte of cursor (fetch_add runs before the capacity check).
    assert_eq!(a.alloc(1), None);
    assert_eq!(a.used(), 1);
    a.reserve(64);
    assert_eq!(a.capacity(), 64);
    // reserve never shrinks.
    a.reserve(32);
    assert_eq!(a.capacity(), 64);
    assert_eq!(a.alloc(8), Some(1));
    assert_eq!(a.alloc(8), Some(9));
    assert_eq!(a.used(), 17);
    assert_eq!(a.peak(), 17);
    // A failed alloc still burns cursor, so the arena is exhausted after
    // one overrun.
    assert_eq!(a.alloc(64), None);
    assert_eq!(a.used(), 81);
    assert_eq!(a.peak(), 17);
    assert_eq!(a.alloc(48), None);
    a.reset();
    assert_eq!(a.used(), 0);
    assert_eq!(a.peak(), 17);
    assert_eq!(a.alloc(4), Some(0));
    let d = Arena::default();
    assert_eq!(d.capacity(), 0);
}

// ---------------------------------------------------------------- ManualHeap

#[test]
fn manual_heap_alloc_free() {
    let h = ManualHeap::new();
    assert_eq!(h.live_count(), 0);
    let p1 = h.alloc(64);
    let p2 = h.alloc(32);
    assert_ne!(p1, p2);
    assert_eq!(h.live_count(), 2);
    h.free(p1).unwrap();
    assert_eq!(h.live_count(), 1);
    // Double free and unknown pointers are errors.
    assert!(h.free(p1).is_err());
    assert!(h.free(0xdead).unwrap_err().contains("free of unknown pointer"));
    h.free(p2).unwrap();
    assert_eq!(h.live_count(), 0);
    let _ = ManualHeap::default();
}

// ------------------------------------------------------------- ArenaChecker

#[test]
fn arena_checker_reset_and_nesting() {
    let r = arena_check("arena { arena.reset() }");
    assert!(r.errors.is_empty(), "{:?}", r.errors);
    assert_eq!(r.resets, 1);
    let r = arena_check("arena.reset()");
    assert!(r.errors.iter().any(|e| e.contains("outside")), "{:?}", r.errors);
    assert_eq!(r.resets, 1);
    // Nested arena blocks are fine; unknown arena methods are ignored.
    let r = arena_check("arena { arena { let p = arena.alloc(8) } }");
    assert!(r.errors.is_empty(), "{:?}", r.errors);
    assert_eq!(r.allocs, 1);
    let r = arena_check("arena { arena.bogus() }");
    assert!(r.errors.is_empty(), "{:?}", r.errors);
    assert_eq!(r.allocs, 0);
    // Alloc inside a fn body at top level is outside any block.
    let r = arena_check("fn f() { arena.alloc(8) }");
    assert!(r.errors.iter().any(|e| e.contains("outside")), "{:?}", r.errors);
    // free(arena.alloc(..)) directly, and free of a tracked pointer.
    let r = arena_check("arena { free(arena.alloc(8)) }");
    assert!(r.errors.iter().any(|e| e.contains("cannot free")), "{:?}", r.errors);
    let r = arena_check("arena { let p = arena.alloc(8)\nfree(p) }");
    assert!(r.errors.iter().any(|e| e.contains("cannot free")), "{:?}", r.errors);
    // Allocations inside if/while/for/manual/fn-lit bodies are checked.
    let r = arena_check("arena { if true { let p = arena.alloc(8) } }");
    assert!(r.errors.is_empty(), "{:?}", r.errors);
    assert_eq!(r.allocs, 1);
    let r = arena_check("arena { while false { let p = arena.alloc(8) } }");
    assert_eq!(r.allocs, 1);
    let r = arena_check("arena { for i in [1] { let p = arena.alloc(8) } }");
    assert_eq!(r.allocs, 1);
    let r = arena_check("arena { manual { let p = arena.alloc(8) } }");
    assert_eq!(r.allocs, 1);
    let r = arena_check("arena { let f = fn() { let p = arena.alloc(8) } }");
    assert_eq!(r.allocs, 1);
    // Unary / deref / binary / assign / index / send / member / struct
    // literal / list / map / range expressions recurse into the checker.
    let r = arena_check("arena { let x = -arena.alloc(8) }");
    assert_eq!(r.allocs, 1);
    let r = arena_check("arena { let xs = [arena.alloc(8)] }");
    assert_eq!(r.allocs, 1);
    let r = arena_check("arena { let m = {\"k\": arena.alloc(8)} }");
    assert_eq!(r.allocs, 1);
    let r = arena_check("arena { let w = 1..(arena.alloc(8)) }");
    assert_eq!(r.allocs, 1);
}

// ------------------------------------------------------------ ManualChecker

#[test]
fn manual_checker_branches_and_loops() {
    // An alloc in either if-branch escapes the if and is reported leaked.
    let r = manual_check(
        "manual { if true { let p = alloc(8) } else { let q = alloc(8) } }",
    );
    assert_eq!(r.errors.iter().filter(|e| e.contains("leaked")).count(), 2);
    // Loop bodies are merged conservatively: the alloc escapes.
    let r = manual_check("manual { while true { let p = alloc(8) } }");
    assert!(r.errors.iter().any(|e| e.contains("leaked")), "{:?}", r.errors);
    let r = manual_check("manual { for i in [1] { let p = alloc(8) } }");
    assert!(r.errors.iter().any(|e| e.contains("leaked")), "{:?}", r.errors);
    // A freed alloc inside a branch does not leak.
    let r = manual_check("manual { if true { let p = alloc(8)\nfree(p) } }");
    assert!(r.errors.is_empty(), "{:?}", r.errors);
    assert_eq!((r.allocs, r.frees), (1, 1));
    // Function bodies have their own live set.
    let r = manual_check("fn f() { manual { let p = alloc(8) } }");
    assert!(r.errors.iter().any(|e| e.contains("leaked")), "{:?}", r.errors);
    let r = manual_check("fn f() { let p = alloc(8) }");
    assert!(r.errors.iter().any(|e| e.contains("leaked")), "{:?}", r.errors);
    // Nested manual blocks have their own live set.
    let r = manual_check("manual { manual { let p = alloc(8)\nfree(p) } }");
    assert!(r.errors.is_empty(), "{:?}", r.errors);
    // alloc with the wrong arity is not tracked; free of an unknown
    // pointer and double free are silently ignored (no error is pushed).
    let r = manual_check("manual { let p = alloc(1, 2) }");
    assert_eq!(r.allocs, 0);
    assert!(r.errors.is_empty(), "{:?}", r.errors);
    let r = manual_check("manual { free(p) }");
    assert_eq!(r.frees, 0);
    assert!(r.errors.is_empty(), "{:?}", r.errors);
    let r = manual_check("manual { let p = alloc(8)\nfree(p)\nfree(p) }");
    assert_eq!((r.allocs, r.frees), (1, 1));
    assert!(r.errors.is_empty(), "{:?}", r.errors);
    // Arena blocks inside manual share the live set, so the alloc leaks.
    let r = manual_check("manual { arena { let p = alloc(8) } }");
    assert!(r.errors.iter().any(|e| e.contains("leaked")), "{:?}", r.errors);
    // Return statements recurse; bare expressions recurse.
    let r = manual_check("fn f() -> Int { manual { let p = alloc(8) }\nreturn 0 }");
    assert!(r.errors.iter().any(|e| e.contains("leaked")), "{:?}", r.errors);
}
