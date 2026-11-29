//! Coverage tests for rept-types (was 232/423): the checker, the
//! unifier, Ty::from_ann / is_compatible, and schemes.

use rept_ast::nodes::TypeAnn;
use rept_lexer::Lexer;
use rept_parser::Parser;
use rept_types::check::Checker;
use rept_types::infer::InferState;
use rept_types::scheme::Scheme;
use rept_types::ty::Ty;

fn check(src: &str) -> rept_types::check::Report {
    let toks = Lexer::new(src).tokenize().unwrap();
    let stmts = Parser::new(toks).parse_program().unwrap();
    Checker::new().run(&stmts)
}

// ------------------------------------------------------------------ checker

#[test]
fn checker_generic_fn_instantiation() {
    // `T` in an annotation is a struct name, not a type variable: the
    // checker does NOT substitute it at call sites, so calling a generic
    // fn with concrete args errors (one "cannot unify" per call).
    let r = check("fn id<T>(x: T) -> T { x } let a = id(1); let b = id(\"s\");");
    assert_eq!(r.errors.len(), 2, "{:?}", r.errors);
    assert!(r.errors.iter().all(|e| e.contains("cannot unify")), "{:?}", r.errors);
    assert!(r.inferred_fns.iter().any(|(n, _)| n == "id"));
    // An unannotated fn is monomorphic: its param meta is bound by the
    // first call, so a second call with a different type errors.
    let r = check("fn pair(x) { [x, x] } let a = pair(1);");
    assert!(r.errors.is_empty(), "{:?}", r.errors);
    let (_, ty) = r.inferred_lets.iter().find(|(n, _)| n == "a").unwrap();
    assert!(matches!(ty, Ty::List(Some(_))));
    let r = check("fn pair(x) { [x, x] } let a = pair(1); let b = pair(\"s\");");
    assert_eq!(r.errors.len(), 1, "{:?}", r.errors);
    assert!(r.errors[0].contains("cannot unify Int with Str"), "{:?}", r.errors);
}

#[test]
fn checker_method_calls() {
    // Struct literals check to Ty::Any, so a method call on a struct-lit
    // let-binding never reaches method lookup; use a struct-typed fn
    // parameter as the receiver instead.
    let head = "struct Point { x: Int, y: Int }
fn Point::sum(self) -> Int { self.x + self.y }
";
    let r = check(&format!("{head}fn f(p: Point) -> Int {{ p.sum() }}"));
    assert!(r.errors.is_empty(), "{:?}", r.errors);
    let r = check(&format!("{head}fn f(p: Point) -> Int {{ p.sum(1, 2) }}"));
    assert!(r.errors.iter().any(|e| e.contains("expects 0, got 2")), "{:?}", r.errors);
    let r = check(&format!("{head}fn f(p: Point) -> Int {{ p.nope() }}"));
    assert!(r.errors.iter().any(|e| e.contains("has no method nope")), "{:?}", r.errors);
}

#[test]
fn checker_tensor_calls() {
    let r = check(
        "let a = Tensor::zeros(2, 2)
         let b = Tensor::add(a, a)
         let c = Tensor::relu(a)
         let d = Tensor::matmul(a, a)
         let e = Tensor::bogus(a)",
    );
    assert!(r.errors.is_empty(), "{:?}", r.errors);
    let (_, ty) = r.inferred_lets.iter().find(|(n, _)| n == "b").unwrap();
    assert!(matches!(ty, Ty::Tensor { shape, .. } if shape == &vec![2, 2]));
    let (_, ty) = r.inferred_lets.iter().find(|(n, _)| n == "d").unwrap();
    assert!(matches!(ty, Ty::Tensor { shape, .. } if shape.is_empty()));
}

#[test]
fn checker_literals_and_unary() {
    let r = check("let xs = [1, \"s\"]");
    assert!(r.errors.iter().any(|e| e.contains("heterogeneous")), "{:?}", r.errors);
    let r = check("let xs = []");
    let (_, ty) = r.inferred_lets.iter().find(|(n, _)| n == "xs").unwrap();
    assert_eq!(*ty, Ty::List(None));
    let r = check("let m = {\"a\": 1}");
    let (_, ty) = r.inferred_lets.iter().find(|(n, _)| n == "m").unwrap();
    assert_eq!(*ty, Ty::Map(None, None));
    let r = check("let r = 1..5");
    let (_, ty) = r.inferred_lets.iter().find(|(n, _)| n == "r").unwrap();
    assert_eq!(*ty, Ty::Any);
    let r = check("let x = -1; let b = not true;");
    assert!(r.errors.is_empty(), "{:?}", r.errors);
    let (_, ty) = r.inferred_lets.iter().find(|(n, _)| n == "b").unwrap();
    assert_eq!(*ty, Ty::Bool);
    // Deref through a &Int annotation resolves to Int.
    let r = check("let x = 1; let r: &Int = &x; let v = *r;");
    let (_, ty) = r.inferred_lets.iter().find(|(n, _)| n == "v").unwrap();
    assert_eq!(*ty, Ty::Int);
}

#[test]
fn checker_binary_rules() {
    let r = check("let x = \"a\" + \"b\"");
    assert!(r.errors.is_empty(), "{:?}", r.errors);
    let r = check("let x = \"a\" - \"b\"");
    assert!(r.errors.iter().any(|e| e.contains("cannot apply")), "{:?}", r.errors);
    let r = check("let x = 1 + \"s\"");
    assert!(r.errors.iter().any(|e| e.contains("cannot apply")), "{:?}", r.errors);
    let r = check("let x = \"a\" < \"b\"");
    assert!(r.errors.iter().any(|e| e.contains("cannot apply")), "{:?}", r.errors);
    let r = check("let x = \"a\" == \"b\"; let y = 1 and 2; let z = 1 or 2;");
    assert!(r.errors.is_empty(), "{:?}", r.errors);
    let (_, ty) = r.inferred_lets.iter().find(|(n, _)| n == "x").unwrap();
    assert_eq!(*ty, Ty::Bool);
}

#[test]
fn checker_call_rules() {
    let r = check("fn add(a: Int, b: Int) -> Int { a + b } add(1)");
    assert!(r.errors.iter().any(|e| e.contains("arity mismatch")), "{:?}", r.errors);
    let r = check("fn add(a: Int, b: Int) -> Int { a + b } add(1, \"s\")");
    assert!(r.errors.iter().any(|e| e.contains("argument 1")), "{:?}", r.errors);
    let r = check("print(1, \"s\", true)");
    assert!(r.errors.is_empty(), "{:?}", r.errors);
    // Calling an unbound identifier infers a fresh function type.
    let r = check("let v = nosuch(1)");
    assert!(r.errors.is_empty(), "{:?}", r.errors);
    // Annotated let with a mismatched initializer is an error.
    let r = check("let x: Int = \"hello\"");
    assert!(r.errors.iter().any(|e| e.contains("annotated")), "{:?}", r.errors);
}

#[test]
fn checker_statements_and_report() {
    // Agent declarations are accepted and ignored by the checker.
    let r = check("agent C { state = 0 on Inc(n) { state = state + n } }");
    assert!(r.errors.is_empty(), "{:?}", r.errors);
    // For over a list binds the element type; for over a scalar falls
    // back to Int.
    let r = check("for x in [1, 2] { print(x) } for y in 5 { print(y) }");
    assert!(r.errors.is_empty(), "{:?}", r.errors);
    // Early return inside a function body unifies with the return type.
    let r = check("fn f() -> Int { return 1; 2 }");
    assert!(r.errors.is_empty(), "{:?}", r.errors);
    // Generic struct + generic fn + assign statement.
    let r = check(
        "struct Box<T> { v: T }
         fn make() -> Box<Int> { Box { v: 1 } }
         let x = 1
         x = 2",
    );
    assert!(r.errors.is_empty(), "{:?}", r.errors);
    // Report coverage: fully typed vs untyped.
    let r = check("fn fib(n: Int) -> Int { if n < 2 { n } else { fib(n - 1) + fib(n - 2) } }");
    assert!(r.is_strict_ok());
    assert!((r.coverage() - 1.0).abs() < f64::EPSILON);
    let r = check("fn f(x) { x }");
    assert!(!r.is_strict_ok());
    assert!(r.coverage() < 1.0);
    let r = check("");
    assert!((r.coverage() - 1.0).abs() < f64::EPSILON);
}

// --------------------------------------------------------------------- Ty

#[test]
fn ty_from_ann_all_variants() {
    assert_eq!(Ty::from_ann(&TypeAnn::Int), Ty::Int);
    assert_eq!(Ty::from_ann(&TypeAnn::Float), Ty::Float);
    assert_eq!(Ty::from_ann(&TypeAnn::Str), Ty::Str);
    assert_eq!(Ty::from_ann(&TypeAnn::Bool), Ty::Bool);
    assert_eq!(Ty::from_ann(&TypeAnn::Nil), Ty::Nil);
    assert_eq!(Ty::from_ann(&TypeAnn::Any), Ty::Any);
    assert_eq!(Ty::from_ann(&TypeAnn::Inferred), Ty::Any);
    assert_eq!(
        Ty::from_ann(&TypeAnn::List { elem: Some(Box::new(TypeAnn::Int)) }),
        Ty::List(Some(Box::new(Ty::Int)))
    );
    assert_eq!(Ty::from_ann(&TypeAnn::List { elem: None }), Ty::List(None));
    assert_eq!(
        Ty::from_ann(&TypeAnn::Map {
            key: Some(Box::new(TypeAnn::Str)),
            val: Some(Box::new(TypeAnn::Int)),
        }),
        Ty::Map(Some(Box::new(Ty::Str)), Some(Box::new(Ty::Int)))
    );
    assert_eq!(
        Ty::from_ann(&TypeAnn::Ref { mutable: true, inner: Box::new(TypeAnn::Int) }),
        Ty::Ref { mutable: true, inner: Box::new(Ty::Int) }
    );
    assert_eq!(
        Ty::from_ann(&TypeAnn::Shared { inner: Box::new(TypeAnn::Int) }),
        Ty::Shared { inner: Box::new(Ty::Int) }
    );
    assert_eq!(
        Ty::from_ann(&TypeAnn::Fn {
            params: vec![TypeAnn::Int],
            ret: Box::new(TypeAnn::Bool),
        }),
        Ty::Fn { params: vec![Ty::Int], ret: Box::new(Ty::Bool) }
    );
    assert_eq!(
        Ty::from_ann(&TypeAnn::Struct { name: "P".into(), generics: vec![TypeAnn::Int] }),
        Ty::Struct { name: "P".into(), generics: vec![Ty::Int] }
    );
    assert_eq!(
        Ty::from_ann(&TypeAnn::Struct { name: "MemoryMap".into(), generics: vec![] }),
        Ty::MemoryMap
    );
    assert_eq!(
        Ty::from_ann(&TypeAnn::Tensor { elem: Box::new(TypeAnn::Float), shape: vec![2, 2] }),
        Ty::Tensor { elem: Box::new(Ty::Float), shape: vec![2, 2] }
    );
    assert_eq!(
        Ty::from_ann(&TypeAnn::Var { name: "T".into() }),
        Ty::Var { name: "T".into() }
    );
}

#[test]
fn ty_is_compatible_matrix() {
    assert!(Ty::Int.is_compatible(&Ty::Int));
    assert!(Ty::Int.is_compatible(&Ty::Any));
    assert!(Ty::Any.is_compatible(&Ty::Str));
    assert!(Ty::Var { name: "T".into() }.is_compatible(&Ty::Int));
    assert!(Ty::Int.is_compatible(&Ty::Var { name: "T".into() }));
    assert!(Ty::Meta(0).is_compatible(&Ty::Int));
    assert!(!Ty::Int.is_compatible(&Ty::Str));
    assert!(Ty::Ref { mutable: false, inner: Box::new(Ty::Int) }.is_compatible(&Ty::Int));
    assert!(Ty::Int.is_compatible(&Ty::Ref { mutable: true, inner: Box::new(Ty::Int) }));
    assert!(Ty::Shared { inner: Box::new(Ty::Int) }.is_compatible(&Ty::Int));
    assert!(Ty::List(Some(Box::new(Ty::Int))).is_compatible(&Ty::List(Some(Box::new(Ty::Int)))));
    assert!(Ty::List(Some(Box::new(Ty::Int))).is_compatible(&Ty::List(None)));
    assert!(!Ty::List(Some(Box::new(Ty::Int))).is_compatible(&Ty::List(Some(Box::new(Ty::Str)))));
    assert!(Ty::Tensor { elem: Box::new(Ty::Float), shape: vec![2, 2] }
        .is_compatible(&Ty::Tensor { elem: Box::new(Ty::Float), shape: vec![2, 2] }));
    assert!(!Ty::Tensor { elem: Box::new(Ty::Float), shape: vec![2, 2] }
        .is_compatible(&Ty::Tensor { elem: Box::new(Ty::Float), shape: vec![2, 3] }));
    assert!(Ty::Struct { name: "P".into(), generics: vec![Ty::Int] }
        .is_compatible(&Ty::Struct { name: "P".into(), generics: vec![Ty::Int] }));
    assert!(!Ty::Struct { name: "P".into(), generics: vec![] }
        .is_compatible(&Ty::Struct { name: "Q".into(), generics: vec![] }));
}

// ------------------------------------------------------------------- infer

#[test]
fn infer_fresh_resolve_unify() {
    let mut st = InferState::new();
    assert_eq!(st.next_id(), 0);
    let m0 = st.fresh();
    let m1 = st.fresh();
    assert_eq!(st.next_id(), 2);
    assert_eq!(m0, Ty::Meta(0));
    // Unifying a meta binds it; resolve follows the binding.
    st.unify(&m0, &Ty::Int).unwrap();
    assert_eq!(st.resolve(&m0), Ty::Int);
    // Resolve recurses through composite types: m1 is bound to
    // List(Int), so resolving a List containing m1 nests it.
    st.unify(&m1, &Ty::List(Some(Box::new(Ty::Int)))).unwrap();
    assert_eq!(
        st.resolve(&Ty::List(Some(Box::new(m1.clone())))),
        Ty::List(Some(Box::new(Ty::List(Some(Box::new(Ty::Int))))))
    );
    for t in [
        Ty::Map(Some(Box::new(m1.clone())), None),
        Ty::Ref { mutable: true, inner: Box::new(m1.clone()) },
        Ty::Shared { inner: Box::new(m1.clone()) },
        Ty::Fn { params: vec![m1.clone()], ret: Box::new(Ty::Int) },
        Ty::Struct { name: "P".into(), generics: vec![m1.clone()] },
        Ty::Tensor { elem: Box::new(m1.clone()), shape: vec![1] },
    ] {
        let _ = st.resolve(&t);
    }
    assert_eq!(st.resolve(&Ty::MemoryMap), Ty::MemoryMap);
    assert_eq!(st.resolve(&Ty::List(None)), Ty::List(None));
    // Same-type and Any unifications succeed.
    st.unify(&Ty::Int, &Ty::Int).unwrap();
    st.unify(&Ty::Any, &Ty::Str).unwrap();
    st.unify(&Ty::Str, &Ty::Any).unwrap();
    st.unify(&Ty::Var { name: "T".into() }, &Ty::Int).unwrap();
    // Tensor shape mismatch, fn arity mismatch, struct mismatches fail.
    assert!(st
        .unify(
            &Ty::Tensor { elem: Box::new(Ty::Float), shape: vec![2, 2] },
            &Ty::Tensor { elem: Box::new(Ty::Float), shape: vec![2, 3] },
        )
        .is_err());
    assert!(st
        .unify(
            &Ty::Fn { params: vec![Ty::Int], ret: Box::new(Ty::Int) },
            &Ty::Fn { params: vec![], ret: Box::new(Ty::Int) },
        )
        .is_err());
    assert!(st
        .unify(
            &Ty::Struct { name: "A".into(), generics: vec![] },
            &Ty::Struct { name: "B".into(), generics: vec![] },
        )
        .is_err());
    assert!(st
        .unify(
            &Ty::Struct { name: "A".into(), generics: vec![Ty::Int] },
            &Ty::Struct { name: "A".into(), generics: vec![] },
        )
        .is_err());
    assert!(st.unify(&Ty::Int, &Ty::Str).is_err());
    assert!(st.unify(&Ty::Float, &Ty::Bool).is_err());
    // Occurs check: a meta cannot unify with a type containing itself.
    let mut st2 = InferState::new();
    let m = st2.fresh();
    let err = st2
        .unify(&m, &Ty::List(Some(Box::new(m.clone()))))
        .unwrap_err();
    assert!(err.contains("infinite type"), "err: {err}");
    // Unify through Ref / Shared / List / Fn delegates inward.
    let mut st3 = InferState::default();
    let a = st3.fresh();
    st3.unify(
        &Ty::Ref { mutable: false, inner: Box::new(a.clone()) },
        &Ty::Ref { mutable: true, inner: Box::new(Ty::Int) },
    )
    .unwrap();
    assert_eq!(st3.resolve(&a), Ty::Int);
    let b = st3.fresh();
    st3.unify(
        &Ty::Shared { inner: Box::new(b.clone()) },
        &Ty::Shared { inner: Box::new(Ty::Bool) },
    )
    .unwrap();
    assert_eq!(st3.resolve(&b), Ty::Bool);
    let c = st3.fresh();
    st3.unify(
        &Ty::Fn { params: vec![c.clone()], ret: Box::new(c.clone()) },
        &Ty::Fn { params: vec![Ty::Str], ret: Box::new(Ty::Str) },
    )
    .unwrap();
    assert_eq!(st3.resolve(&c), Ty::Str);
}

// ------------------------------------------------------------------ scheme

#[test]
fn scheme_free_metas() {
    let mono = Scheme::mono(Ty::Int);
    assert!(mono.free_metas().is_empty());
    let s = Scheme {
        vars: vec![0],
        body: Ty::Fn {
            params: vec![
                Ty::List(Some(Box::new(Ty::Meta(0)))),
                Ty::Map(Some(Box::new(Ty::Meta(1))), None),
                Ty::Ref { mutable: false, inner: Box::new(Ty::Meta(2)) },
                Ty::Shared { inner: Box::new(Ty::Meta(3)) },
                Ty::Struct { name: "P".into(), generics: vec![Ty::Meta(4)] },
                Ty::Tensor { elem: Box::new(Ty::Meta(5)), shape: vec![1] },
            ],
            ret: Box::new(Ty::Meta(0)),
        },
    };
    let metas = s.free_metas();
    for i in 0..6 {
        assert!(metas.contains(&i), "missing meta {i}");
    }
    assert_eq!(metas.len(), 6);
}
