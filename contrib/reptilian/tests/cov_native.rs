//! Coverage tests for the native (Cranelift) backend: emit.rs, layout.rs,
//! lower.rs and lib.rs. `emit.rs` had 0/339 lines covered before this file:
//! no test had ever run `compile_program` / `jit_run`.
//!
//! Strategy: `jit_run` for behaviour (real computed values through the JIT)
//! and the object backend (`new_object` + `finalize`) for programs that
//! declare external imports (`print` / `alloc` / `free`) which the JIT
//! cannot resolve.

use rept_ast::nodes::{Expr, Stmt, TypeAnn, UnOp};
use rept_lexer::Lexer;
use rept_native::emit::Compiler;
use rept_native::layout::{LayoutTable, LayoutTy, ScalarTy as LayoutScalar};
use rept_native::lower::{is_native_eligible, ty_to_scalar, ScalarTy};
use rept_parser::Parser;

fn parse(src: &str) -> Vec<Stmt> {
    Parser::new(Lexer::new(src).tokenize().unwrap())
        .parse_program()
        .unwrap()
}

fn jit(src: &str) -> Result<i64, String> {
    rept_native::jit_run(&parse(src))
}

/// Compile with the object backend and return the emitted object bytes.
fn object_bytes(src: &str) -> Result<Vec<u8>, String> {
    let stmts = parse(src);
    let mut c = Compiler::new_object()?;
    let prog = c.compile_program(&stmts)?;
    assert!(!prog.entry_name.is_empty());
    c.finalize()
}

// ---------------------------------------------------------------- jit_run

#[test]
fn jit_int_arithmetic() {
    assert_eq!(jit("fn main() -> Int { return 40 + 2; }").unwrap(), 42);
    assert_eq!(
        jit("fn main() -> Int { let a: Int = 6; let b: Int = 7; return a * b - 0; }").unwrap(),
        42
    );
    assert_eq!(
        jit("fn main() -> Int { return (100 - 58) / 2 + 21; }").unwrap(),
        42
    );
}

#[test]
fn jit_let_and_assign() {
    let v = jit(
        "fn main() -> Int { let x: Int = 1; x = x + 41; return x; }",
    )
    .unwrap();
    assert_eq!(v, 42);
}

#[test]
fn jit_if_else() {
    let v = jit(
        "fn main() -> Int { let x: Int = 10; if x > 5 { return 1; } else { return 2; } }",
    )
    .unwrap();
    assert_eq!(v, 1);
}

#[test]
fn jit_if_without_else() {
    // A branch that only introduces a new local (never read afterwards)
    // keeps every use dominated by its definition, so this verifies.
    let v = jit(
        "fn main() -> Int { let x: Int = 1; if x == 1 { let y: Int = 2; } return x; }",
    )
    .unwrap();
    assert_eq!(v, 1);
}

#[test]
fn jit_all_int_comparisons() {
    // One program per comparison: each branch returns directly, so no
    // value assigned in a branch is read after the merge.
    let cases = [
        ("fn main() -> Int { if 1 < 2 { return 1; } return 0; }", 1),
        ("fn main() -> Int { if 2 > 1 { return 2; } return 0; }", 2),
        ("fn main() -> Int { if 1 <= 1 { return 4; } return 0; }", 4),
        ("fn main() -> Int { if 2 >= 2 { return 8; } return 0; }", 8),
        ("fn main() -> Int { if 3 == 3 { return 16; } return 0; }", 16),
        ("fn main() -> Int { if 3 != 4 { return 32; } return 0; }", 32),
    ];
    let mut total = 0;
    for (src, want) in cases {
        assert_eq!(jit(src).unwrap(), want, "src: {src}");
        total += want;
    }
    assert_eq!(total, 63);
}

#[test]
fn while_loops_compile_via_object() {
    // Bodies that do not reassign a variable read by the condition (or
    // after the loop) compile: `print` reads the entry-defined value and
    // a branch-local `let` is never read outside its block.
    for src in [
        "fn main() -> Int { let i: Int = 0; while i < 5 { print(i); } return i; }",
        "fn main() -> Int { let i: Int = 0; while i < 5 { let y: Int = 1; } return i; }",
    ] {
        assert!(object_bytes(src).is_ok(), "src: {src}");
    }
}

#[test]
fn assign_inside_branch_is_verifier_error() {
    // KNOWN BACKEND LIMITATION (not intended behaviour): the emitter keeps
    // locals in a plain map with no block parameters (phi nodes), so a
    // value assigned inside an if/while branch and read after the merge
    // (or in the loop head) is not dominated by its definition and the
    // Cranelift verifier rejects the function. These tests pin the current
    // behaviour so a future phi-node fix updates them deliberately.
    for src in [
        "fn main() -> Int { let i: Int = 0; let s: Int = 0; while i < 5 { s = s + i; i = i + 1; } return s; }",
        "fn main() -> Int { let x: Int = 1; if x == 1 { x = 2; } return x; }",
        "fn main() -> Int { let x: Int = 1; if x == 1 { x = 2; } else { x = 3; } return x; }",
    ] {
        let err = object_bytes(src).unwrap_err();
        assert!(err.contains("Verifier"), "src: {src} err: {err}");
    }
}

#[test]
fn jit_fib_recursive_call() {
    let v = jit(
        "fn fib(n: Int) -> Int { if n < 2 { return n; } return fib(n - 1) + fib(n - 2); } \
         fn main() -> Int { return fib(10); }",
    )
    .unwrap();
    assert_eq!(v, 55);
}

#[test]
fn jit_unary_neg_and_not() {
    assert_eq!(jit("fn main() -> Int { return -5 + 47; }").unwrap(), 42);
    let v = jit(
        "fn main() -> Int { let b: Bool = not false; if (b) { return 1; } else { return 0; } }",
    )
    .unwrap();
    assert_eq!(v, 1);
    // `and` / `or` lower to band / bor on the i8 bool representation.
    let v = jit(
        "fn main() -> Int { let b: Bool = true and false; if (b) { return 1; } else { return 7; } }",
    )
    .unwrap();
    assert_eq!(v, 7);
    let v = jit(
        "fn main() -> Int { let b: Bool = false or true; if (b) { return 8; } else { return 9; } }",
    )
    .unwrap();
    assert_eq!(v, 8);
}

#[test]
fn jit_bare_return_is_zero() {
    assert_eq!(jit("fn main() -> Int { return }").unwrap(), 0);
}

#[test]
fn jit_entry_is_last_fn_without_main() {
    let v = jit("fn a() -> Int { return 1; } fn b() -> Int { return 2; }").unwrap();
    assert_eq!(v, 2);
}

#[test]
fn jit_struct_literal_and_fields() {
    let v = jit(
        "struct Point { x: Int, y: Int } \
         fn main() -> Int { let p = Point { x: 3, y: 4 }; return p.x + p.y; }",
    )
    .unwrap();
    assert_eq!(v, 7);
}

#[test]
fn jit_struct_all_scalar_fields() {
    let v = jit(
        "struct S { a: Int, b: Float, c: Bool, d: Str } \
         fn main() -> Int { let s = S { a: 1, b: 2.0, c: true, d: \"\" }; return s.a; }",
    )
    .unwrap();
    assert_eq!(v, 1);
}

#[test]
fn jit_nested_struct_layout() {
    // The nested field value is a placeholder int: layout lowers the field
    // without type-checking it, so this exercises nested-struct layout
    // (size_align on LayoutTy::Struct) while asserting the real field.
    let v = jit(
        "struct Inner { x: Int } struct Outer { inner: Inner, y: Int } \
         fn main() -> Int { let o = Outer { inner: 0, y: 1 }; return o.y; }",
    )
    .unwrap();
    assert_eq!(v, 1);
}

#[test]
fn jit_struct_param_member_access_is_error() {
    // Struct params lower to a single pointer local with no `p.x` locals,
    // so member access on a struct parameter fails at codegen time.
    let err = jit("struct Point { x: Int, y: Int } fn sum(p: Point) -> Int { return p.x; }")
        .unwrap_err();
    assert!(err.contains("unknown field p.x"), "err: {err}");
}

#[test]
fn jit_str_param_ignored_returns_value() {
    // Str params are lowered to (ptr, len) pairs; a body that ignores them
    // still compiles and runs.
    let v = jit("fn main(s: Str) -> Int { return 7; }").unwrap();
    assert_eq!(v, 7);
}

#[test]
fn jit_str_return_bare_is_zero() {
    // `return;` in a Str function returns the (0, 0) pair.
    let v = jit("fn main() -> Str { return }").unwrap();
    assert_eq!(v, 0);
}

// ------------------------------------------------------- object backend

#[test]
fn object_float_ops_compile() {
    // Float arithmetic has no JIT-observable result (jit_run returns i64),
    // so these go through the object backend: fadd/fsub/fmul/fdiv/fneg.
    let bytes = object_bytes(
        "fn main() -> Int { \
           let a: Float = 1.5 + 2.5; let b: Float = a - 1.0; let c: Float = b * 2.0; \
           let d: Float = c / 2.0; let n: Float = -d; return 1; }",
    )
    .unwrap();
    assert!(!bytes.is_empty());
}

#[test]
fn object_print_builtins_compile() {
    for src in [
        "fn main() -> Int { print(42); return 0; }",
        "fn main() -> Int { print(1.5); return 0; }",
        "fn main() -> Int { print(true); return 0; }",
        "fn main() -> Int { let s: Str = \"\"; print(s); return 0; }",
    ] {
        assert!(object_bytes(src).is_ok(), "src: {src}");
    }
}

#[test]
fn object_manual_alloc_free_compile() {
    let bytes = object_bytes(
        "fn main() -> Int { manual { let p: Int = alloc(8); free(p) }; return 9; }",
    )
    .unwrap();
    assert!(!bytes.is_empty());
}

#[test]
fn object_str_param_abi() {
    // Str parameter lowers to two i64 ABI params; `s__len` is the len local
    // the backend creates for it.
    let stmts = parse("fn f(s: Str) -> Int { return s__len; }");
    let mut c = Compiler::new_object().unwrap();
    let prog = c.compile_program(&stmts).unwrap();
    assert_eq!(prog.entry_name, "f");
    assert!(matches!(prog.entry_ret, LayoutTy::Scalar(LayoutScalar::Int)));
    assert!(!c.finalize().unwrap().is_empty());
}

#[test]
fn object_empty_program_finalizes() {
    let bytes = Compiler::new_object().unwrap().finalize().unwrap();
    // An object module with no functions still emits a valid object file.
    assert!(!bytes.is_empty());
}

#[test]
fn finalize_on_jit_backend_is_error() {
    let err = Compiler::new_jit().unwrap().finalize().unwrap_err();
    assert!(err.contains("not an object backend"), "err: {err}");
}

// ------------------------------------------------------------- error paths

#[test]
fn compile_no_functions_is_error() {
    let err = object_bytes("let x = 1;").unwrap_err();
    assert!(err.contains("no native-eligible functions"), "err: {err}");
}

#[test]
fn compile_untyped_main_is_error() {
    let err = object_bytes("fn main(x) -> Int { return x; }").unwrap_err();
    assert!(err.contains("main is not native-eligible"), "err: {err}");
}

#[test]
fn compile_nonempty_str_literal_is_error() {
    let err = object_bytes("fn main() -> Int { let s = \"hi\"; return 0; }").unwrap_err();
    assert!(err.contains("non-empty Str"), "err: {err}");
}

#[test]
fn compile_unknown_fn_is_error() {
    let err = object_bytes("fn main() -> Int { return nosuch(1); }").unwrap_err();
    assert!(err.contains("unknown fn nosuch"), "err: {err}");
}

#[test]
fn compile_builtin_without_lowering_is_error() {
    // `length` is eligibility-accepted but has no codegen arm.
    let err = object_bytes("fn main() -> Int { return length(\"hi\"); }").unwrap_err();
    assert!(err.contains("unknown fn length"), "err: {err}");
}

#[test]
fn compile_struct_lit_as_statement_is_error() {
    let err = object_bytes(
        "struct Point { x: Int, y: Int } \
         fn main() -> Int { Point { x: 1, y: 2 }; return 0; }",
    )
    .unwrap_err();
    assert!(err.contains("only valid on the RHS of a let"), "err: {err}");
}

#[test]
fn compile_member_on_struct_lit_is_error() {
    let err = object_bytes(
        "struct Point { x: Int, y: Int } \
         fn main() -> Int { return Point { x: 1, y: 2 }.x; }",
    )
    .unwrap_err();
    assert!(err.contains("member access on non-identifier"), "err: {err}");
}

#[test]
fn compile_struct_missing_field_is_error() {
    let err = object_bytes(
        "struct Point { x: Int, y: Int } \
         fn main() -> Int { let p = Point { x: 1 }; return 0; }",
    )
    .unwrap_err();
    assert!(err.contains("missing field y"), "err: {err}");
}

#[test]
fn compile_unknown_struct_lit_is_error() {
    let err = object_bytes("fn main() -> Int { let p = Nope { x: 1 }; return 0; }").unwrap_err();
    assert!(err.contains("unknown struct Nope"), "err: {err}");
}

#[test]
fn compile_unknown_field_is_error() {
    let err = object_bytes(
        "struct Point { x: Int, y: Int } \
         fn main() -> Int { let p = Point { x: 1, y: 2 }; return p.z; }",
    )
    .unwrap_err();
    assert!(err.contains("unknown field p.z"), "err: {err}");
}

#[test]
fn compile_bad_arity_builtins_are_errors() {
    for (src, frag) in [
        ("fn main() -> Int { print(1, 2); return 0; }", "print expects 1 arg"),
        (
            "fn main() -> Int { manual { let p: Int = alloc(1, 2); free(p) }; return 0; }",
            "alloc expects 1 arg",
        ),
        (
            "fn main() -> Int { manual { let p: Int = alloc(8); free(p, p) }; return 0; }",
            "free expects 1 arg",
        ),
    ] {
        let err = object_bytes(src).unwrap_err();
        assert!(err.contains(frag), "src {src} err: {err}");
    }
}

#[test]
fn compile_float_comparison_is_error() {
    let err = object_bytes("fn main() -> Int { if 1.0 < 2.0 { return 1; } return 0; }")
        .unwrap_err();
    assert!(err.contains("unsupported"), "err: {err}");
}

#[test]
fn compile_bool_fn_without_return_is_error() {
    // Fallthrough returns an i64 zero against an i8 signature.
    let err = object_bytes("fn main() -> Bool { let x: Bool = true; }").unwrap_err();
    assert!(!err.is_empty());
}

#[test]
fn compile_float_fn_without_return_is_error() {
    let err = object_bytes("fn main() -> Float { let x: Float = 1.5; }").unwrap_err();
    assert!(!err.is_empty());
}

#[test]
fn compile_str_return_with_value_is_error() {
    // Return(Some(str)) emits one value against a two-value signature.
    let err = object_bytes("fn main() -> Str { return \"\"; }").unwrap_err();
    assert!(!err.is_empty());
}

#[test]
fn compile_for_loop_main_is_error() {
    let err =
        object_bytes("fn main() -> Int { for i in 0..3 { print(i); } return 0; }").unwrap_err();
    assert!(err.contains("main is not native-eligible"), "err: {err}");
}

#[test]
fn compile_handbuilt_deref_is_error() {
    // UnOp::Deref is never produced by the parser, so build the AST by hand.
    let stmts = vec![Stmt::Fn {
        name: "main".into(),
        self_ty: None,
        generics: vec![],
        params: vec![],
        ret: Some(TypeAnn::Int),
        body: vec![Stmt::Return(Some(Expr::Unary {
            op: UnOp::Deref,
            rhs: Box::new(Expr::Int(5)),
        }))],
    }];
    let mut c = Compiler::new_object().unwrap();
    let err = match c.compile_program(&stmts) {
        Ok(_) => panic!("expected deref error"),
        Err(e) => e,
    };
    assert!(err.contains("deref not supported"), "err: {err}");
}

// ------------------------------------------------------------------ layout

#[test]
fn layout_sizes_and_aligns() {
    let stmts = parse(
        "struct Point { x: Int, y: Int } \
         struct S { a: Int, b: Float, c: Bool, d: Str } \
         struct Inner { x: Int } struct Outer { inner: Inner, y: Int }",
    );
    let t = LayoutTable::build(&stmts).unwrap();
    assert_eq!(t.lookup("Point").unwrap().size, 16);
    assert_eq!(t.lookup("Point").unwrap().align, 8);
    assert_eq!(t.lookup("S").unwrap().size, 8 + 8 + 1 + 16);
    assert_eq!(t.lookup("Outer").unwrap().size, 8 + 8);
    assert_eq!(t.lookup("Outer").unwrap().fields.len(), 2);
    assert!(t.lookup("Nope").is_none());
}

#[test]
fn layout_unknown_struct_is_error() {
    let stmts = parse("struct Bad { x: Nope }");
    let err = LayoutTable::build(&stmts).unwrap_err();
    assert!(err.contains("unknown struct Nope"), "err: {err}");
}

#[test]
fn layout_unsupported_field_type_is_error() {
    let stmts = parse("struct B { x: List<Int> }");
    let err = LayoutTable::build(&stmts).unwrap_err();
    assert!(err.contains("unsupported type"), "err: {err}");
}

#[test]
fn layout_byte_sizes() {
    assert_eq!(LayoutTy::Scalar(LayoutScalar::Int).byte_size(), 8);
    assert_eq!(LayoutTy::Scalar(LayoutScalar::Float).byte_size(), 8);
    assert_eq!(LayoutTy::Scalar(LayoutScalar::Bool).byte_size(), 1);
    assert_eq!(LayoutTy::Str.byte_size(), 16);
    assert_eq!(LayoutTy::Struct(3).byte_size(), 0);
    assert_eq!(LayoutTy::Unit.byte_size(), 0);
}

// ------------------------------------------------------------------- lower

#[test]
fn ty_to_scalar_mapping() {
    assert_eq!(ty_to_scalar(&Some(TypeAnn::Int)), Some(ScalarTy::Int));
    assert_eq!(ty_to_scalar(&Some(TypeAnn::Float)), Some(ScalarTy::Float));
    assert_eq!(ty_to_scalar(&Some(TypeAnn::Bool)), Some(ScalarTy::Bool));
    assert_eq!(ty_to_scalar(&Some(TypeAnn::Str)), None);
    assert_eq!(ty_to_scalar(&None), None);
    assert_eq!(
        ty_to_scalar(&Some(TypeAnn::List { elem: None })),
        None
    );
}

#[test]
fn eligibility_str_and_struct_params() {
    let stmts = parse("fn f(s: Str) -> Str { s }");
    let Stmt::Fn { params, ret, body, .. } = &stmts[0] else { panic!() };
    assert!(is_native_eligible(params, ret, body));

    let stmts = parse("fn sum(p: Point) -> Int { p.x }");
    let Stmt::Fn { params, ret, body, .. } = &stmts[0] else { panic!() };
    assert!(is_native_eligible(params, ret, body));

    // Struct returns are not in the native ABI yet.
    let params: Vec<(String, Option<TypeAnn>)> = vec![];
    let ret = Some(TypeAnn::Struct { name: "P".into(), generics: vec![] });
    let body: Vec<Stmt> = vec![];
    assert!(!is_native_eligible(&params, &ret, &body));
}

#[test]
fn eligibility_body_forms() {
    // Empty body, bare return, if/while, manual blocks: eligible.
    for src in [
        "fn f() -> Int { }",
        "fn f() -> Int { return }",
        "fn f() -> Int { if true { return 1; } return 0; }",
        "fn f() -> Int { while false { } return 0; }",
        "fn f() -> Int { manual { let p: Int = alloc(8); free(p) }; return 0; }",
    ] {
        let stmts = parse(src);
        let Stmt::Fn { params, ret, body, .. } = &stmts[0] else { panic!() };
        assert!(is_native_eligible(params, ret, body), "src: {src}");
    }
    // For loops, arena blocks, member-assign, member calls: not eligible.
    for src in [
        "fn f() -> Int { for i in 0..3 { print(i); } return 0; }",
        "fn f() -> Int { arena { let p = arena.alloc(8) }; return 0; }",
        "fn f() -> Int { let p = Point { x: 1, y: 2 }; p.x = 5; return p.x; }",
        "fn f() -> Int { let p = Point { x: 1, y: 2 }; return p.sum(); }",
    ] {
        let stmts = parse(src);
        let Stmt::Fn { params, ret, body, .. } = &stmts[0] else { panic!() };
        assert!(!is_native_eligible(params, ret, body), "src: {src}");
    }
}
