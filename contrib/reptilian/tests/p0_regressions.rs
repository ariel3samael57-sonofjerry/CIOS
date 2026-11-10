use rept_lexer::Lexer;
use rept_parser::Parser;
use rept_own::check::BorrowChecker;
use rept_types::check::Checker;

fn own(src: &str) -> rept_own::check::OwnReport {
    let toks = Lexer::new(src).tokenize().unwrap();
    let stmts = Parser::new(toks).parse_program().unwrap();
    BorrowChecker::new().run(&stmts)
}

fn types(src: &str) -> rept_types::check::Report {
    let toks = Lexer::new(src).tokenize().unwrap();
    let stmts = Parser::new(toks).parse_program().unwrap();
    Checker::new().run(&stmts)
}

// `move (x + 1)`: the moved operand is not a place, so the inner `x`
// must still be validated — use after move is an error.
#[test]
fn move_of_non_place_still_checks_operand() {
    let r = own("let x = 1\nmove x\nmove (x + 1)");
    assert!(r.errors.iter().any(|e| e.contains("moved")), "{:?}", r.errors);
}

// Incompatible arithmetic must be an error, not just `Any`.
#[test]
fn incompatible_arithmetic_is_error() {
    let r = types("fn bad() -> Int { 1 + \"x\" }");
    assert!(!r.errors.is_empty(), "expected an error");
    assert!(!r.is_strict_ok());
}

// `print` is variadic: any arity is valid.
#[test]
fn print_is_variadic() {
    let r = types("fn main() { print() print(1) print(1, 2) }");
    assert!(r.errors.is_empty(), "{:?}", r.errors);
}

// Builtins stay visible inside function bodies.
#[test]
fn builtins_visible_inside_fns() {
    let r = types("fn f() { print(1) }\nfn main() { print(length([1, 2])) }");
    assert!(r.errors.is_empty(), "{:?}", r.errors);
    assert!(r.is_strict_ok(), "coverage {:?}", r.coverage());
}
use rept_runtime::env::Env;
use rept_runtime::eval::Evaluator;

fn run(src: &str) -> Result<rept_runtime::value::Value, String> {
    let toks = Lexer::new(src).tokenize().unwrap();
    let stmts = Parser::new(toks).parse_program().unwrap();
    let mut env = Env::new();
    Evaluator::eval_block(&stmts, &mut env)
}

// Boolean/Str arithmetic is unsupported by the evaluator; the checker
// must reject it, not certify it.
#[test]
fn bool_arithmetic_rejected() {
    let r = types("fn bad() -> Bool { true + true }");
    assert!(!r.errors.is_empty(), "expected an error");
    assert!(!r.is_strict_ok());
}

#[test]
fn str_subtraction_rejected() {
    let r = types("fn bad() -> Str { \"a\" - \"b\" }");
    assert!(!r.errors.is_empty(), "expected an error");
    assert!(!r.is_strict_ok());
}

// Heterogeneous list literals must not be certified as List(Int).
#[test]
fn heterogeneous_list_rejected() {
    let r = types("fn main() { let xs = [1, \"x\"] }");
    assert!(!r.errors.is_empty(), "expected an error");
}

// A struct method named `send` must dispatch normally (the reply-handle
// special case keys on receiver kind, not method name). The call is a
// top-level expression so eval_block returns its value.
#[test]
fn struct_method_named_send_works() {
    let r = run("struct Chan { v: Int }\nfn Chan::send(self) -> Int { self.v }\nChan { v: 5 }.send()");
    assert!(matches!(r, Ok(rept_runtime::value::Value::Int(5))), "{:?}", r);
}

// Function-valued struct fields: `b.f()` reads the field and calls it
// when no method-table entry exists.
#[test]
fn function_valued_struct_field_call() {
    let r = run("struct Box { f: fn() -> Int }\nfn id(x: Int) -> Int { x }\nlet b = Box { f: fn() { 42 } }\nb.f()");
    assert!(matches!(r, Ok(rept_runtime::value::Value::Int(42))), "{:?}", r);
}
