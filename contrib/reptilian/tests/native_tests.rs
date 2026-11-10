use rept_native::lower::is_native_eligible;
use rept_ast::nodes::{Stmt, TypeAnn};

#[test]
fn fib_is_native_eligible() {
    let fib = Stmt::Fn {
        name: "fib".into(),
        self_ty: None,
        generics: vec![],
        params: vec![("n".into(), Some(TypeAnn::Int))],
        ret: Some(TypeAnn::Int),
        body: vec![],
    };
    if let Stmt::Fn { params, ret, body, .. } = &fib {
        assert!(is_native_eligible(params, ret, body));
    }
}

#[test]
fn untyped_is_not_eligible() {
    let params = vec![("x".into(), None)];
    let ret = None;
    let body = Vec::new();
    assert!(!is_native_eligible(&params, &ret, &body));
}