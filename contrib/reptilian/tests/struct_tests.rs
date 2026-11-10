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
fn struct_construction_and_field() {
    let v = run("struct Point { x: Int, y: Int }\nlet p = Point { x: 1, y: 2 }\np.y");
    assert!(matches!(v, Value::Int(2)));
}

#[test]
fn field_assignment() {
    let v = run("struct Point { x: Int, y: Int }\nlet p = Point { x: 1, y: 2 }\np.x = 10\np.x");
    assert!(matches!(v, Value::Int(10)));
}

#[test]
fn field_move_leaves_rest() {
    let v = run(r#"
        struct Pair { a: Int, b: Int }
        let p = Pair { a: 1, b: 2 }
        let a = move p.a
        p.b
    "#);
    assert!(matches!(v, Value::Int(2)));
}