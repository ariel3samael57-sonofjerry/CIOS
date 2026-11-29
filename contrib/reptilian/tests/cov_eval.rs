//! Coverage tests for rept-runtime's evaluator (was 221/494 lines):
//! builtins, borrow/move/shared, tensor/arena calls, struct methods,
//! send/spawn, bare-metal stubs, binop variants and error paths.

use std::sync::mpsc::channel;
use std::sync::{Arc, Mutex};
use std::time::Duration;

use rept_ast::nodes::{Expr, Handler, Stmt};
use rept_lexer::Lexer;
use rept_parser::Parser;
use rept_runtime::env::Env;
use rept_runtime::eval::{registry_bridge, Evaluator};
use rept_runtime::registry::{AgentSpec, Registry};
use rept_runtime::value::{
    MemoryKind, MemoryMapValue, MemoryRegion, RefHandle, Value,
};
use rept_tensor::tensor::Tensor;

fn prog(src: &str) -> Vec<Stmt> {
    Parser::new(Lexer::new(src).tokenize().unwrap())
        .parse_program()
        .unwrap()
}

fn run(src: &str) -> Value {
    let stmts = prog(src);
    let mut env = Env::new();
    Evaluator::eval_block(&stmts, &mut env).unwrap()
}

fn run_err(src: &str) -> String {
    let stmts = prog(src);
    let mut env = Env::new();
    Evaluator::eval_block(&stmts, &mut env).unwrap_err()
}

fn run_with(src: &str, env: &mut Env) -> Value {
    let stmts = prog(src);
    Evaluator::eval_block(&stmts, env).unwrap()
}

// ------------------------------------------------------------------ values

#[test]
fn map_and_range_literals() {
    let v = run("let m = {\"a\": 1, \"b\": 2}\nm");
    match v {
        Value::Map(m) => {
            assert_eq!(m.len(), 2);
            assert!(matches!(m.get("a"), Some(Value::Int(1))));
        }
        _ => panic!("not a map: {v:?}"),
    }
    // Non-string keys are formatted with Debug.
    let v = run("let m = {1: 2}\nm");
    assert!(matches!(v, Value::Map(_)));
    assert!(matches!(run("1..5"), Value::Range { start: 1, end: 5, inclusive: false }));
    assert!(matches!(run("1..=5"), Value::Range { start: 1, end: 5, inclusive: true }));
    assert!(run_err("\"a\"..5").contains("range start must be Int"));
    assert!(run_err("1..\"b\"").contains("range end must be Int"));
}

#[test]
fn unary_and_deref() {
    assert!(matches!(run("-5"), Value::Int(-5)));
    assert!(matches!(run("-1.5"), Value::Float(x) if (x - -1.5).abs() < f64::EPSILON));
    assert!(matches!(run("not true"), Value::Bool(false)));
    assert!(matches!(run("not 0"), Value::Bool(true)));
    assert!(matches!(run("not 2"), Value::Bool(false)));
    assert!(run_err("-\"s\"").contains("bad unary operand"));
    assert!(matches!(run("let x = 1; let r = &x; *r"), Value::Int(1)));
    assert!(run_err("*1").contains("cannot deref"));
}

#[test]
fn index_and_assign_targets() {
    assert!(matches!(run("[10, 20, 30][1]"), Value::Int(20)));
    assert!(run_err("[1, 2][5]").contains("index out of range"));
    assert!(run_err("{\"a\": 1}[0]").contains("bad index"));
    assert!(matches!(
        run("struct Point { x: Int, y: Int } let p = Point { x: 3, y: 4 } p.x = 9 p.x"),
        Value::Int(9)
    ));
    assert!(run_err("struct Point { x: Int } let p = Point { x: 1 } p.z = 2")
        .contains("has no field"));
    assert!(run_err("let x = 1; x.y = 2").contains("field write on non-struct"));
    assert!(run_err("let x = 1; y = 2").contains("undefined variable"));
    assert!(run_err("let x = 1; x.y = 2").contains("field write"));
}

#[test]
fn deref_assign() {
    assert!(matches!(
        run("let x = 1; let r = &mut x; *r = 5; *r"),
        Value::Int(5)
    ));
    assert!(run_err("let x = 1; let r = &x; *r = 5").contains("deref-assign requires &mut"));
    assert!(run_err("*nosuch = 5").contains("undefined"));
}

#[test]
fn borrow_move_shared() {
    assert!(matches!(run("let x = [1, 2]; let y = &x; y"), Value::Borrowed(_)));
    assert!(matches!(
        run("let x = 1; let r = &mut x; *r"),
        Value::Int(1)
    ));
    assert!(matches!(run("let x = 42; move x"), Value::Int(42)));
    assert!(matches!(run("let x = 42; move x; x"), Value::Moved));
    assert!(run_err("let x = 42; move x; move x").contains("use of moved value"));
    assert!(matches!(run("move 5"), Value::Int(5)));
    assert!(matches!(run("shared(42)"), Value::Shared(_)));
    // Shared truthiness delegates to the inner value.
    assert!(matches!(
        run("let s = shared(0); if (s) { 1 } else { 2 }"),
        Value::Int(2)
    ));
    assert!(matches!(
        run("let s = shared(1); if (s) { 1 } else { 2 }"),
        Value::Int(1)
    ));
}

#[test]
fn move_field() {
    assert!(matches!(
        run("struct Point { x: Int, y: Int } let p = Point { x: 3, y: 4 } move p.x"),
        Value::Int(3)
    ));
    assert!(run_err(
        "struct Point { x: Int, y: Int } let p = Point { x: 3, y: 4 } move p.x move p.x"
    )
    .contains("use of moved field"));
    assert!(run_err(
        "struct Point { x: Int } let p = Point { x: 1 } move p.z"
    )
    .contains("no field z"));
    assert!(run_err("let x = 1; move x.y").contains("field move on non-struct"));
}

#[test]
fn ref_and_shared_field_reads() {
    // read_field unwraps &mut refs and shared values before field access.
    assert!(matches!(
        run("struct Point { x: Int, y: Int } let p = Point { x: 3, y: 4 } \
             let r = &mut p; r.x"),
        Value::Int(3)
    ));
    assert!(matches!(
        run("struct Point { x: Int, y: Int } let p = Point { x: 3, y: 4 } \
             let s = shared(p); s.y"),
        Value::Int(4)
    ));
    assert!(run_err("let x = 1; x.y").contains("field access on non-struct"));
    assert!(run_err("struct Point { x: Int } let p = Point { x: 1 } p.z").contains("no field z"));
}

#[test]
fn memory_map_field_reads() {
    let mut env = Env::new();
    env.define(
        "m".into(),
        Value::MemoryMap(Arc::new(MemoryMapValue {
            entries: vec![
                MemoryRegion { base: 0x1000, length: 0x9000, kind: MemoryKind::Usable },
                MemoryRegion { base: 0xA000, length: 0x1000, kind: MemoryKind::Reserved },
                MemoryRegion { base: 0xB000, length: 0x2000, kind: MemoryKind::AcpiReclaim },
                MemoryRegion { base: 0xD000, length: 0x3000, kind: MemoryKind::AcpiNvs },
                MemoryRegion { base: 0x10000, length: 0x4000, kind: MemoryKind::BadMemory },
            ],
        })),
    );
    let entries = run_with("m.entries", &mut env);
    match entries {
        Value::List(xs) => {
            assert_eq!(xs.len(), 5);
            match &xs[0] {
                Value::Struct(s) => {
                    assert_eq!(s.name, "MemoryRegion");
                    assert!(matches!(s.fields.get("kind"), Some(Value::Int(1))));
                    assert!(matches!(s.fields.get("base"), Some(Value::Int(0x1000))));
                }
                other => panic!("not a struct: {other:?}"),
            }
            // kind codes 2..=5 on the remaining entries.
            for (i, want) in [(1, 2), (2, 3), (3, 4), (4, 5)] {
                match &xs[i] {
                    Value::Struct(s) => {
                        assert!(matches!(s.fields.get("kind"), Some(Value::Int(k)) if *k == want))
                    }
                    other => panic!("not a struct: {other:?}"),
                }
            }
        }
        other => panic!("not a list: {other:?}"),
    }
    assert!(matches!(run_with("m.usable_bytes", &mut env), Value::Int(0x9000)));
    assert!(matches!(run_with("m.total_bytes", &mut env), Value::Int(0x13000)));
    let stmts = prog("m.nope");
    assert!(Evaluator::eval_block(&stmts, &mut env)
        .unwrap_err()
        .contains("MemoryMap has no field"));
}

#[test]
fn deref_shared_ref_handle() {
    // RefHandle::Shared is never built by the evaluator itself; place one
    // in the env directly to cover the deref arm.
    let mut env = Env::new();
    env.define(
        "r".into(),
        Value::Ref(RefHandle::Shared(Arc::new(Value::Int(9)))),
    );
    assert!(matches!(run_with("*r", &mut env), Value::Int(9)));
}

// ---------------------------------------------------------------- builtins

#[test]
fn print_length_alloc_free() {
    assert!(matches!(run("print(1, 2)"), Value::Nil));
    assert!(matches!(run("length([1, 2, 3])"), Value::Int(3)));
    // The lexer is byte-oriented: the 2-byte `é` becomes two chars, so
    // the 5-grapheme string has 6 chars.
    assert!(matches!(run("length(\"héllo\")"), Value::Int(6)));
    assert!(run_err("length()").contains("length expects 1 arg"));
    assert!(run_err("length(1)").contains("length expects List or Str"));
    assert!(matches!(run("let p = alloc(16); free(p)"), Value::Nil));
    assert!(matches!(run("let p = alloc(16); p"), Value::ManualPtr(_)));
    assert!(run_err("alloc()").contains("alloc expects 1 arg"));
    assert!(run_err("alloc(-1)").contains("alloc expects a non-negative Int"));
    assert!(run_err("alloc(\"s\")").contains("alloc expects a non-negative Int"));
    assert!(run_err("free(1)").contains("free expects a ManualPtr"));
    assert!(run_err("free()").contains("free expects 1 arg"));
    assert!(run_err("let p = alloc(8); free(p); free(p)").contains("free of unknown pointer"));
    assert!(run_err("receive()").contains("receive() outside reply context"));
    assert!(matches!(run("self()"), Value::Native(n) if n == "<reply>"));
}

#[test]
fn bare_metal_stubs() {
    assert!(matches!(run("port_in(3)"), Value::Int(0)));
    assert!(matches!(run("port_out(3, 1)"), Value::Nil));
    assert!(matches!(run("volatile_read(4096)"), Value::Int(0)));
    assert!(matches!(run("volatile_write(4096, 1)"), Value::Nil));
    assert!(matches!(run("hlt()"), Value::Nil));
    assert!(matches!(run("cli()"), Value::Nil));
    assert!(matches!(run("sti()"), Value::Nil));
    assert!(matches!(run("rdmsr(1)"), Value::Int(0)));
    assert!(matches!(run("wrmsr(1, 2)"), Value::Nil));
    match run("cpuid(1)") {
        Value::List(xs) => {
            assert_eq!(xs.len(), 4);
            assert!(xs.iter().all(|x| matches!(x, Value::Int(0))));
        }
        other => panic!("not a list: {other:?}"),
    }
    assert!(run_err("port_in()").contains("port_in expects 1 arg"));
    assert!(run_err("port_out(1)").contains("port_out expects 2 args"));
    assert!(run_err("volatile_read()").contains("volatile_read expects 1 arg"));
    assert!(run_err("rdmsr()").contains("rdmsr expects 1 arg"));
    assert!(run_err("wrmsr(1)").contains("wrmsr expects 2 args"));
    assert!(run_err("cpuid()").contains("cpuid expects 1 arg"));
}

// ------------------------------------------------------------------ tensor

#[test]
fn tensor_calls() {
    match run("Tensor::zeros(2, 3)") {
        Value::TensorValue(t) => {
            assert_eq!((t.rows, t.cols), (2, 3));
            assert_eq!(t.data.len(), 6);
        }
        other => panic!("not a tensor: {other:?}"),
    }
    match run("let a = Tensor::zeros(2, 2); let b = Tensor::zeros(2, 2); Tensor::add(a, b)") {
        Value::TensorValue(t) => assert_eq!((t.rows, t.cols), (2, 2)),
        other => panic!("not a tensor: {other:?}"),
    }
    match run("let a = Tensor::zeros(2, 3); let b = Tensor::zeros(3, 4); Tensor::matmul(a, b)") {
        Value::TensorValue(t) => assert_eq!((t.rows, t.cols), (2, 4)),
        other => panic!("not a tensor: {other:?}"),
    }
    match run("let a = Tensor::zeros(2, 2); Tensor::relu(a)") {
        Value::TensorValue(t) => assert_eq!((t.rows, t.cols), (2, 2)),
        other => panic!("not a tensor: {other:?}"),
    }
    assert!(run_err("Tensor::zeros(2)").contains("Tensor::zeros expects (rows, cols)"));
    assert!(run_err("Tensor::zeros(-1, 2)").contains("rows must be non-negative Int"));
    assert!(run_err("Tensor::zeros(2, -1)").contains("cols must be non-negative Int"));
    assert!(run_err("Tensor::add(1, 2)").contains("arg 0 must be Tensor"));
    assert!(run_err("let a = Tensor::zeros(1, 1); Tensor::add(a, 2)")
        .contains("arg 1 must be Tensor"));
    assert!(run_err("Tensor::add(1, 2, 3)").contains("expects 2 args"));
    assert!(run_err("let a = Tensor::zeros(2, 2); let b = Tensor::zeros(3, 3); Tensor::matmul(a, b)")
        .contains("matmul"));
    assert!(run_err("Tensor::relu(1)").contains("arg must be Tensor"));
    assert!(run_err("Tensor::relu()").contains("expects 1 arg"));
    assert!(run_err("Tensor::nope(1)").contains("unknown Tensor constructor"));
}

// ------------------------------------------------------------------- arena

#[test]
fn arena_block_calls() {
    assert!(matches!(
        run("arena { let p = arena.alloc(64); arena.reset(); }"),
        Value::Nil
    ));
    assert!(matches!(
        run("arena { let p = arena.alloc(64); p }"),
        Value::ArenaPtr(_)
    ));
    // The `arena` identifier reads the currently-bound arena. The parser
    // never produces a bare `arena` identifier (it requires `{` or `.`),
    // so build the AST by hand for this arm.
    let stmts = vec![Stmt::Expr(Expr::ArenaBlock {
        body: vec![Stmt::Expr(Expr::Ident("arena".into()))],
    })];
    let mut env = Env::new();
    let v = Evaluator::eval_block(&stmts, &mut env).unwrap();
    assert!(matches!(v, Value::Native(n) if n.starts_with("<arena:0x")));
    let stmts = vec![Stmt::Expr(Expr::Ident("arena".into()))];
    let v = Evaluator::eval_block(&stmts, &mut env).unwrap();
    assert!(matches!(v, Value::Native(n) if n == "<arena:unbound>"));
    assert!(run_err("arena.alloc(8)").contains("outside `arena"));
    assert!(run_err("arena.reset()").contains("outside `arena"));
    assert!(run_err("arena { arena.nope() }").contains("unknown arena method"));
    assert!(run_err("arena { arena.alloc() }").contains("arena.alloc expects 1 arg"));
    assert!(run_err("arena { arena.alloc(-1) }").contains("non-negative Int"));
    assert!(run_err("arena { arena.alloc(65537) }").contains("arena out of memory"));
}

// ----------------------------------------------------------------- methods

#[test]
fn struct_method_dispatch() {
    let src = r#"
        struct Point { x: Int, y: Int }
        fn Point::sum(self) -> Int { self.x + self.y }
        let p = Point { x: 3, y: 4 }
        p.sum()
    "#;
    assert!(matches!(run(src), Value::Int(7)));
    // Wrong arity on a method is an error.
    let src = r#"
        struct Point { x: Int, y: Int }
        fn Point::sum(self) -> Int { self.x + self.y }
        let p = Point { x: 3, y: 4 }
        p.sum(1)
    "#;
    assert!(run_err(src).contains("arity"));
    // Unknown method falls through to field lookup, which fails.
    let src = r#"
        struct Point { x: Int, y: Int }
        let p = Point { x: 3, y: 4 }
        p.nope()
    "#;
    assert!(run_err(src).contains("no field nope"));
    // Method call on a non-struct fails in field lookup.
    assert!(run_err("(1).foo()").contains("field access on non-struct"));
}

#[test]
fn function_valued_field_call() {
    let src = r#"
        struct S { f: Any }
        let g = fn(x) { x + 1 }
        let s = S { f: g }
        s.f(41)
    "#;
    assert!(matches!(run(src), Value::Int(42)));
}

#[test]
fn fn_literals_and_call_errors() {
    assert!(matches!(run("let f = fn(x) { x + 1 }; f(41)"), Value::Int(42)));
    assert!(matches!(run("let id = fn<T>(x) { x }; id(7)"), Value::Int(7)));
    assert!(run_err("let f = fn(x) { x }; f(1, 2)").contains("arity mismatch"));
    // Evaluator::call directly: non-callable and the <reply> native.
    assert!(Evaluator::call(Value::Int(1), vec![])
        .unwrap_err()
        .contains("not callable"));
    assert!(matches!(
        Evaluator::call(Value::Native("<reply>".into()), vec![]),
        Ok(Value::Native(_))
    ));
}

// -------------------------------------------------------------- send/spawn

fn counter_registry() -> Registry {
    let reg = Registry::new();
    reg.register(AgentSpec {
        name: "Counter".into(),
        state: vec![("state".into(), Stmt::Expr(Expr::Int(0)))],
        handlers: vec![
            Handler {
                message: "Inc".into(),
                params: vec!["n".into()],
                body: vec![Stmt::Expr(Expr::Assign {
                    target: Box::new(Expr::Ident("state".into())),
                    value: Box::new(Expr::Binary {
                        op: rept_ast::nodes::BinOp::Add,
                        lhs: Box::new(Expr::Ident("state".into())),
                        rhs: Box::new(Expr::Ident("n".into())),
                    }),
                })],
            },
            Handler {
                message: "Get".into(),
                params: vec![],
                body: vec![Stmt::Expr(Expr::Ident("state".into()))],
            },
        ],
    });
    reg
}

#[test]
fn spawn_and_send_with_reply() {
    registry_bridge::set(counter_registry());
    let src = r#"
        let c = spawn Counter()
        c ! Inc(5)
        c ! Get(self())
        receive()
    "#;
    assert!(matches!(run(src), Value::Int(5)));
}

#[test]
fn agent_shutdown_closes_channel() {
    use rept_runtime::agent::{spawn_agent, Message};
    let spec = counter_registry().get("Counter").unwrap();
    let handle = spawn_agent(99, spec, Env::new());
    // An unknown handler replies Nil through the reply channel.
    let (tx, rx) = channel();
    handle
        .tx
        .lock()
        .unwrap()
        .send(Message::Invoke { message: "Nope".into(), args: vec![], reply: Some(tx) })
        .unwrap();
    assert!(matches!(
        rx.recv_timeout(Duration::from_secs(5)).unwrap(),
        Value::Nil
    ));
    // Shutdown ends the agent thread; further sends then fail because
    // the receiver is gone.
    handle.tx.lock().unwrap().send(Message::Shutdown).unwrap();
    let deadline = std::time::Instant::now() + Duration::from_secs(5);
    loop {
        if handle.tx.lock().unwrap().send(Message::Shutdown).is_err() {
            break;
        }
        if std::time::Instant::now() > deadline {
            panic!("agent thread did not exit after Shutdown");
        }
        std::thread::sleep(Duration::from_millis(20));
    }
}

#[test]
fn spawn_and_send_errors() {
    registry_bridge::set(counter_registry());
    assert!(run_err("spawn Nope()").contains("unknown agent: Nope"));
    assert!(run_err("1 ! Inc(1)").contains("send target must be agent"));
    assert!(run_err("let c = spawn Counter(); c ! 5").contains("message must be Identifier"));
    // spawn_on without a remote client installed.
    assert!(run_err("spawn_on(\"127.0.0.1:1\", Counter())").contains("no remote client installed"));
    assert!(run_err("spawn_on(1, Counter())").contains("addr must be Str"));
}

// ------------------------------------------------------------------- binop

#[test]
fn binop_variants() {
    assert!(matches!(run("1.5 + 2.5"), Value::Float(x) if (x - 4.0).abs() < f64::EPSILON));
    assert!(matches!(run("5.0 - 2.0"), Value::Float(x) if (x - 3.0).abs() < f64::EPSILON));
    assert!(matches!(run("2.0 * 3.0"), Value::Float(x) if (x - 6.0).abs() < f64::EPSILON));
    assert!(matches!(run("7.0 / 2.0"), Value::Float(x) if (x - 3.5).abs() < f64::EPSILON));
    assert!(matches!(run("\"a\" + \"b\""), Value::Str(s) if s == "ab"));
    assert!(matches!(run("7 / 2"), Value::Int(3)));
    assert!(matches!(run("1 < 2"), Value::Bool(true)));
    assert!(matches!(run("2 > 1"), Value::Bool(true)));
    assert!(matches!(run("1 <= 1"), Value::Bool(true)));
    assert!(matches!(run("2 >= 3"), Value::Bool(false)));
    // Eq/Ne compare Debug renderings.
    assert!(matches!(run("1 == 1.0"), Value::Bool(true)));
    assert!(matches!(run("1 != 2"), Value::Bool(true)));
    assert!(matches!(run("1 and 2"), Value::Bool(true)));
    assert!(matches!(run("0 and 2"), Value::Bool(false)));
    assert!(matches!(run("0 or 2"), Value::Bool(true)));
    assert!(matches!(run("0 or 0"), Value::Bool(false)));
    assert!(run_err("\"a\" - \"b\"").contains("bad operands"));
    assert!(run_err("1 < \"s\"").contains("bad operands"));
    assert!(run_err("true + 1").contains("bad operands"));
}

// ------------------------------------------------------------- misc stmts

#[test]
fn misc_statements() {
    // Agent and struct declarations evaluate to Nil.
    assert!(matches!(
        run("agent Counter { state = 0 on Inc(n) { state = state + n } }"),
        Value::Nil
    ));
    assert!(matches!(run("struct P { x: Int }"), Value::Nil));
    // Bare return and return-with-value inside a function.
    assert!(matches!(run("fn f() { return } f()"), Value::Nil));
    assert!(matches!(run("fn f() -> Int { return 3 } f()"), Value::Int(3)));
    // For over a list; for over a bad iterable is an error.
    assert!(matches!(
        run("let s = 0; for x in [1, 2, 3] { s = s + x } s"),
        Value::Int(6)
    ));
    assert!(run_err("for x in 5 { print(x) }").contains("for-loop expects range or list"));
    // If without else on a false condition is Nil; while-false is Nil.
    assert!(matches!(run("if false { 1 }"), Value::Nil));
    assert!(matches!(run("while false { 1 }"), Value::Nil));
    // Manual blocks just evaluate their body.
    assert!(matches!(
        run("manual { let p = alloc(8); free(p) }"),
        Value::Nil
    ));
    // Undefined identifiers and unbound assignment targets.
    assert!(run_err("nosuch").contains("undefined: nosuch"));
    let _ = Tensor::zeros(1, 1);
}

#[test]
fn env_child_snapshot_and_assign() {
    let env = Env::new();
    env.define("a".into(), Value::Int(1));
    let child = env.child();
    assert!(matches!(child.lookup("a"), Some(Value::Int(1))));
    child.define("b".into(), Value::Int(2));
    assert!(env.lookup("b").is_none());
    let snap = child.snapshot();
    assert!(matches!(snap.lookup("a"), Some(Value::Int(1))));
    assert!(matches!(snap.lookup("b"), Some(Value::Int(2))));
    assert!(child.assign("zz", Value::Int(0)).is_err());
    let d = Env::default();
    assert!(d.lookup("a").is_none());
}
