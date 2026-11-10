use rept_runtime::value::Value;
use rept_runtime::wire_codec::{decode, encode};

#[test]
fn roundtrip_int() {
    let v = Value::Int(42);
    let j = encode(&v).unwrap();
    let back = decode(&j).unwrap();
    assert!(matches!(back, Value::Int(42)));
}

#[test]
fn roundtrip_list() {
    let v = Value::List(vec![Value::Int(1), Value::Str("two".into())]);
    let j = encode(&v).unwrap();
    let back = decode(&j).unwrap();
    match back {
        Value::List(xs) => {
            assert!(matches!(xs[0], Value::Int(1)));
            assert!(matches!(xs[1], Value::Str(_)));
        }
        _ => panic!("not a list"),
    }
}

#[test]
fn closure_rejected() {
    use rept_runtime::value::Closure;
    use rept_runtime::env::Env;
    let v = Value::Closure(Closure {
        name: None,
        params: vec![],
        ret: None,
        body: vec![],
        env: Env::new(),
        method_self_ty: None,
        generics: vec![],
    });
    assert!(encode(&v).is_err());
}