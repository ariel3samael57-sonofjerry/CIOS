//! Coverage tests for rept-fmt's printer (was 73/316 lines). Every statement,
//! expression and type form gets formatted, mostly through the real
//! lexer+parser pipeline; a few AST-only forms (call type args, struct
//! generics, `TypeAnn::Var` / `Inferred`) are built by hand because the
//! parser never produces them.

use rept_ast::nodes::{BinOp, Expr, Stmt, TypeAnn, UnOp};
use rept_fmt::printer::Printer;
use rept_lexer::Lexer;
use rept_parser::Parser;

fn fmt(src: &str) -> String {
    let toks = Lexer::new(src).tokenize().unwrap();
    let stmts = Parser::new(toks).parse_program().unwrap();
    Printer::new().format(&stmts)
}

#[test]
fn exact_small_forms() {
    assert_eq!(fmt("let x = 1"), "let x = 1\n");
    assert_eq!(fmt("let x: Int = 1"), "let x: Int = 1\n");
    assert_eq!(
        fmt("fn add(a, b) { a + b }"),
        "fn add(a, b) {\n    a + b\n}\n"
    );
    assert_eq!(fmt("return 42"), "return 42\n");
    assert_eq!(fmt("return"), "return\n");
    assert_eq!(fmt("nil"), "nil\n");
    assert_eq!(fmt("true"), "true\n");
    assert_eq!(fmt("1.5"), "1.5\n");
    assert_eq!(fmt("\"a\\\"b\""), "\"a\\\"b\"\n");
}

#[test]
fn statements_kitchen_sink() {
    let src = r#"
        struct Point { x: Int, y: Int }
        struct Box<T> { v: T }
        fn Point::sum(self) -> Int { self.x + self.y }
        fn id<T>(x: T) -> T { x }
        let n: Int = 0
        let xs: List<Int> = [1, 2, 3]
        let m: Map<Str, Int> = {"a": 1}
        let t: Tensor<Float, (2, 3)> = x
        let r: &Int = &n
        let rm: &mut Int = &mut n
        let s: shared(Int) = shared(1)
        let f: fn(Int) -> Int = fn(x) { x + 1 }
        let v: Nil = nil
        let any: Any = 1
        if n == 0 { n = 1; } else if n == 1 { n = 2; } else { n = 3; }
        while n < 10 { n = n + 1; }
        for i in 1..=5 { n = n + i; }
        for x in [1, 2] { print(x); }
        agent Counter { state = 0 on Inc(n) { state = state + n } }
    "#;
    let out = fmt(src);
    for frag in [
        "struct Point {",
        "x: Int",
        "struct Box<T> {",
        "fn Point::sum(self) -> Int {",
        "fn id<T>(x: T) -> T {",
        "let xs: List<Int> = [1, 2, 3]",
        "let m: Map<Str, Int> = {\"a\": 1}",
        "let t: Tensor<Float, (2, 3)> = x",
        "let r: &Int = &n",
        "let rm: &mut Int = &mut n",
        "let s: shared(Int) = shared(1)",
        "let f: fn(Int) -> Int = fn(x) {",
        "let v: Nil = nil",
        "let any: Any = 1",
        "if n == 0 {",
        "} else {",
        "while n < 10 {",
        "for i in 1..=5 {",
        "for x in [1, 2] {",
        "agent Counter {",
        "state = 0",
        "on Inc(n) {",
    ] {
        assert!(out.contains(frag), "missing {frag:?} in:\n{out}");
    }
    // Idempotent: formatting the formatted output changes nothing.
    assert_eq!(fmt(&out), out);
}

#[test]
fn tensor_call_prints_with_dot_and_does_not_round_trip() {
    // The printer renders `Tensor::zeros` with a dot, but the parser's
    // `Tensor` keyword arm requires `::` after it, so formatted output
    // for a Tensor call does not re-parse. Pinning current behaviour.
    assert_eq!(
        fmt("let t = Tensor::zeros(2, 3)"),
        "let t = Tensor.zeros(2, 3)\n"
    );
}

#[test]
fn expressions_kitchen_sink() {
    let src = r#"
        let a = -5
        let b = not true
        let c = *p
        let d = [1, 2][0]
        let e = {"k": 1, "j": 2}
        let f = 1..10
        let g = 1..=10
        let h = a + b - c * d / e
        let i = a == b
        let j = a != b
        let k = a < b
        let l = a <= b
        let m = a > b
        let n = a >= b
        let o = a and b
        let p = a or b
        let q = f(1, 2)
        let r = p.x
        let s = c ! Inc(5)
        let t = spawn Counter()
        let u = spawn_on("127.0.0.1:9000", Counter())
        let v = move x
        let w = shared(x)
        let z = Point { x: 1, y: 2 }
        let mb = manual { let q = alloc(8); free(q) }
        let ab = arena { let q = arena.alloc(8) }
    "#;
    let out = fmt(src);
    for frag in [
        "let a = -5",
        "let b = not true",
        "let c = *p",
        "let d = [1, 2][0]",
        "let e = {\"k\": 1, \"j\": 2}",
        "let f = 1..10",
        "let g = 1..=10",
        "let h = a + b - c * d / e",
        "let i = a == b",
        "let j = a != b",
        "let k = a < b",
        "let l = a <= b",
        "let m = a > b",
        "let n = a >= b",
        "let o = a and b",
        "let p = a or b",
        "let q = f(1, 2)",
        "let r = p.x",
        "let s = c ! Inc(5)",
        "let t = spawn Counter()",
        "let u = spawn_on(\"127.0.0.1:9000\", Counter())",
        "let v = move x",
        "let w = shared(x)",
        "let z = Point { x: 1, y: 2 }",
        "let mb = manual {",
        "let ab = arena {",
        "alloc(8)",
        "arena.alloc(8)",
    ] {
        assert!(out.contains(frag), "missing {frag:?} in:\n{out}");
    }
    assert_eq!(fmt(&out), out);
}

#[test]
fn string_escapes_roundtrip() {
    // Printer escapes backslash and quote; the lexer reads them back.
    let out = fmt(r#"let s = "a\"b\\c""#);
    assert!(out.contains(r#""a\"b\\c""#), "out: {out}");
    assert_eq!(fmt(&out), out);
}

#[test]
fn ast_only_forms() {
    // Call type args, struct-literal generics, Var/Inferred types: the
    // parser never produces these, so build the AST by hand.
    let stmts = vec![
        Stmt::Let {
            name: "x".into(),
            ty: Some(TypeAnn::Inferred),
            value: Expr::Call {
                callee: Box::new(Expr::Ident("id".into())),
                args: vec![Expr::Int(1)],
                type_args: vec![TypeAnn::Int, TypeAnn::Var { name: "t".into() }],
            },
        },
        Stmt::Let {
            name: "p".into(),
            ty: Some(TypeAnn::Var { name: "t".into() }),
            value: Expr::StructLit {
                name: "Box".into(),
                generics: vec![TypeAnn::Int],
                fields: vec![("v".into(), Expr::Int(3))],
            },
        },
        Stmt::Fn {
            name: "g".into(),
            self_ty: None,
            generics: vec!["T".into()],
            params: vec![("x".into(), Some(TypeAnn::Inferred))],
            ret: Some(TypeAnn::Inferred),
            body: vec![Stmt::Expr(Expr::Binary {
                op: BinOp::Add,
                lhs: Box::new(Expr::Ident("x".into())),
                rhs: Box::new(Expr::Int(1)),
            })],
        },
    ];
    let out = Printer::new().format(&stmts);
    assert!(out.contains("let x = id<Int, t>(1)"), "out: {out}");
    assert!(out.contains("let p: t = Box<Int> { v: 3 }"), "out: {out}");
    assert!(out.contains("fn g<T>(x) {"), "out: {out}");
    // Unary deref via the UnOp form.
    let stmts = vec![Stmt::Expr(Expr::Unary {
        op: UnOp::Deref,
        rhs: Box::new(Expr::Ident("p".into())),
    })];
    assert_eq!(Printer::new().format(&stmts), "*p\n");
}

#[test]
fn empty_program_is_newline() {
    assert_eq!(Printer::new().format(&[]), "\n");
}
