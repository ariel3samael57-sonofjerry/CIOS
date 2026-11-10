use rept_lexer::Lexer;
use rept_parser::Parser;
use rept_runtime::{env::Env, eval::Evaluator, value::Value};

fn run(src: &str) -> Value {
    let toks = Lexer::new(src).tokenize().unwrap();
    let prog = Parser::new(toks).parse_program().unwrap();
    let mut env = Env::new();
    Evaluator::eval_block(&prog, &mut env).unwrap()
}

#[test]
fn arithmetic() {
    assert!(matches!(run("1 + 2 * 3"), Value::Int(7)));
}

#[test]
fn let_binding() {
    assert!(matches!(run("let x = 10\nx * 2"), Value::Int(20)));
}

#[test]
fn closures_capture() {
    let v = run("fn make_adder(n) { fn add(x) { x + n }\n add }\nlet a = make_adder(5)\na(10)");
    assert!(matches!(v, Value::Int(15)));
}

#[test]
fn range_sum() {
    let v = run("let s = 0\nfor i in 1..=5 { s = s + i }\ns");
    assert!(matches!(v, Value::Int(15)));
}

#[test]
fn arity_mismatch_is_error() {
    let toks = Lexer::new("fn add(a, b) { a + b }\nadd(1)").tokenize().unwrap();
    let prog = Parser::new(toks).parse_program().unwrap();
    let mut env = Env::new();
    let err = Evaluator::eval_block(&prog, &mut env).unwrap_err();
    assert!(err.contains("arity"));
}

#[test]
fn struct_field() {
    let v = run("struct Point { x: Int, y: Int }\nlet p = Point { x: 3, y: 4 }\np.x");
    assert!(matches!(v, Value::Int(3)));
}