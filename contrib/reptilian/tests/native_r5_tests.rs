//! R5 tests: the native backend gaps closed in R5, proven by
//! executing JIT-compiled programs (not just eligibility checks).
//!
//! Each test runs a small program through `rept_native::jit_run`
//! and asserts the entry function's return value.

use rept_ast::nodes::Stmt;
use rept_lexer::Lexer;
use rept_native::lower::is_native_eligible;
use rept_parser::Parser;

fn parse(src: &str) -> Vec<Stmt> {
    Parser::new(Lexer::new(src).tokenize().unwrap())
        .parse_program()
        .unwrap()
}

fn jit(src: &str) -> i64 {
    rept_native::jit_run(&parse(src)).unwrap()
}

fn first_fn(src: &str) -> Stmt {
    parse(src).into_iter().next().unwrap()
}

// --- implicit returns (expression-bodied functions) ---

#[test]
fn fib_jit_returns_6765() {
    assert_eq!(
        jit("fn fib(n: Int) -> Int { if n < 2 { n } else { fib(n - 1) + fib(n - 2) } }\nfn main() -> Int { fib(20) }\n"),
        6765
    );
}

#[test]
fn if_else_tail_returns_branch_value() {
    assert_eq!(
        jit("fn f(x: Int) -> Int { if x < 2 { x } else { x + 10 } }\nfn main() -> Int { return f(1) + f(5) }\n"),
        16
    );
}

// --- for loops over ranges ---

#[test]
fn for_loop_sums_exclusive_range() {
    assert_eq!(
        jit("fn main() -> Int {\n let s = 0\n for i in 0..10 {\n s = s + i\n }\n return s\n}\n"),
        45
    );
}

#[test]
fn for_loop_sums_inclusive_range() {
    assert_eq!(
        jit("fn main() -> Int {\n let s = 0\n for i in 1..=5 {\n s = s + i\n }\n return s\n}\n"),
        15
    );
}

#[test]
fn nested_for_loops() {
    assert_eq!(
        jit("fn main() -> Int {\n let s = 0\n for i in 0..3 {\n for j in 0..3 {\n s = s + 1\n }\n }\n return s\n}\n"),
        9
    );
}

#[test]
fn loop_var_does_not_clobber_outer_binding() {
    assert_eq!(
        jit("fn main() -> Int {\n let i = 99\n for i in 0..3 {\n print(i)\n }\n return i\n}\n"),
        99
    );
}

// --- while loops with loop-carried variables ---

#[test]
fn while_loop_with_assignment_terminates() {
    assert_eq!(
        jit("fn main() -> Int {\n let i = 0\n let s = 0\n while i < 5 {\n s = s + i\n i = i + 1\n }\n return s\n}\n"),
        10
    );
}

// --- float and bool comparisons ---

#[test]
fn float_less_than() {
    assert_eq!(jit("fn main() -> Int { if 1.5 < 2.5 { 1 } else { 0 } }\n"), 1);
}

#[test]
fn float_equality() {
    assert_eq!(jit("fn main() -> Int { if 1.5 == 1.5 { 1 } else { 0 } }\n"), 1);
    assert_eq!(jit("fn main() -> Int { if 1.5 != 2.5 { 1 } else { 0 } }\n"), 1);
}

#[test]
fn bool_equality() {
    assert_eq!(jit("fn main() -> Int { if true == true { 1 } else { 0 } }\n"), 1);
    assert_eq!(jit("fn main() -> Int { if true != false { 1 } else { 0 } }\n"), 1);
}

// --- string equality ---

#[test]
fn str_equality() {
    assert_eq!(jit("fn main() -> Int { if \"abc\" == \"abc\" { 1 } else { 0 } }\n"), 1);
    assert_eq!(jit("fn main() -> Int { if \"abc\" != \"abd\" { 1 } else { 0 } }\n"), 1);
    assert_eq!(jit("fn main() -> Int { if \"abc\" == \"abd\" { 1 } else { 0 } }\n"), 0);
}

// --- string builtins ---

#[test]
fn length_of_literal() {
    assert_eq!(jit("fn main() -> Int { return length(\"hello\") }\n"), 5);
}

#[test]
fn length_of_concat() {
    assert_eq!(
        jit("fn main() -> Int { return length(str_concat(\"ab\", \"cde\")) }\n"),
        5
    );
}

#[test]
fn length_of_int_to_str() {
    assert_eq!(jit("fn main() -> Int { return length(int_to_str(12345)) }\n"), 5);
    assert_eq!(jit("fn main() -> Int { return length(int_to_str(0)) }\n"), 1);
    assert_eq!(jit("fn main() -> Int { return length(int_to_str(0 - 42)) }\n"), 3);
}

#[test]
fn str_let_from_call_keeps_length() {
    assert_eq!(
        jit("fn main() -> Int {\n let s = str_concat(\"ab\", \"cd\")\n return length(s)\n}\n"),
        4
    );
}

#[test]
fn str_param_and_str_return() {
    assert_eq!(
        jit("fn greet(s: Str) -> Int { return length(s) }\nfn main() -> Int { return greet(\"hello\") }\n"),
        5
    );
    assert_eq!(
        jit("fn dup(s: Str) -> Str { return str_concat(s, s) }\nfn main() -> Int { return length(dup(\"ab\")) }\n"),
        4
    );
}

// --- structs ---

#[test]
fn member_assign_then_read() {
    assert_eq!(
        jit("struct Point {\n x: Int,\n y: Int\n}\nfn main() -> Int {\n let p = Point { x: 1, y: 2 }\n p.x = 10\n return p.x + p.y\n}\n"),
        12
    );
}

#[test]
fn print_struct_runs() {
    // Prints `Point { x: 3, y: 4 }` to stdout (captured by cargo);
    // the return value proves the print code ran without crashing.
    assert_eq!(
        jit("struct Point {\n x: Int,\n y: Int\n}\nfn main() -> Int {\n let p = Point { x: 3, y: 4 }\n print(p)\n return p.x + p.y\n}\n"),
        7
    );
}

#[test]
fn print_struct_with_str_field_runs() {
    assert_eq!(
        jit("struct Named {\n name: Str,\n n: Int\n}\nfn main() -> Int {\n let p = Named { name: \"ada\", n: 5 }\n print(p)\n return p.n\n}\n"),
        5
    );
}

// --- nil ---

#[test]
fn nil_let_compiles() {
    assert_eq!(jit("fn main() -> Int {\n let x = nil\n return 7\n}\n"), 7);
}

// --- eligibility of the newly supported constructs ---

#[test]
fn for_range_is_eligible() {
    let f = first_fn("fn f() -> Int { for i in 0..10 { print(i) } 0 }");
    let Stmt::Fn { params, ret, body, .. } = &f else { panic!() };
    assert!(is_native_eligible(params, ret, body));
}

#[test]
fn for_over_non_range_is_not_eligible() {
    // Note: `for x in xs {` does not parse (the parser reads `xs {` as
    // a struct literal), so the non-range iterable is a call.
    let f = first_fn("fn f() -> Int { for x in get_list() { print(x) } 0 }");
    let Stmt::Fn { params, ret, body, .. } = &f else { panic!() };
    assert!(!is_native_eligible(params, ret, body));
}

#[test]
fn nil_is_eligible() {
    let f = first_fn("fn f() -> Int { let x = nil 0 }");
    let Stmt::Fn { params, ret, body, .. } = &f else { panic!() };
    assert!(is_native_eligible(params, ret, body));
}

#[test]
fn member_assign_is_eligible() {
    let f = first_fn("fn f() -> Int { let p = Point { x: 1, y: 2 } p.x = 3 0 }");
    let Stmt::Fn { params, ret, body, .. } = &f else { panic!() };
    assert!(is_native_eligible(params, ret, body));
}

#[test]
fn list_still_not_eligible() {
    let f = first_fn("fn f() -> Int { let xs = [1, 2] 0 }");
    let Stmt::Fn { params, ret, body, .. } = &f else { panic!() };
    assert!(!is_native_eligible(params, ret, body));
}

#[test]
fn borrow_still_not_eligible() {
    let f = first_fn("fn f(x: Int) -> Int { let r = &x 0 }");
    let Stmt::Fn { params, ret, body, .. } = &f else { panic!() };
    assert!(!is_native_eligible(params, ret, body));
}

// --- object backend: struct printing compiles to an object file ---

#[test]
fn print_struct_compiles_to_object() {
    use rept_native::emit::Compiler;
    let stmts = parse(
        "struct Point {\n x: Int,\n y: Int\n}\nfn main() -> Int {\n let p = Point { x: 3, y: 4 }\n print(p)\n return p.x + p.y\n}\n",
    );
    let mut compiler = Compiler::new_object().unwrap();
    compiler.compile_program(&stmts).unwrap();
    let obj = compiler.finalize().unwrap();
    assert!(!obj.is_empty());
}
