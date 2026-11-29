//! Coverage tests for rept-runtime's value.rs (was 4/39): the Debug
//! rendering of every Value variant, truthiness, and is_moved.

use std::sync::mpsc::channel;
use std::sync::{Arc, Mutex};

use rept_runtime::agent::Message;
use rept_runtime::env::Env;
use rept_runtime::value::{
    AgentHandle, Closure, MemoryKind, MemoryMapValue, MemoryRegion, RefHandle, StructValue, Value,
};
use rept_tensor::tensor::Tensor;

fn closure(name: Option<&str>) -> Value {
    Value::Closure(Closure {
        name: name.map(|s| s.to_string()),
        params: vec![],
        ret: None,
        body: vec![],
        env: Env::new(),
        method_self_ty: None,
        generics: vec![],
    })
}

#[test]
fn debug_all_variants() {
    let (tx, _rx) = channel::<Message>();
    let cases: Vec<(Value, &str)> = vec![
        (Value::Int(-3), "-3"),
        (Value::Float(1.5), "1.5"),
        (Value::Str("hi".into()), "\"hi\""),
        (Value::Bool(true), "true"),
        (Value::Nil, "nil"),
        (Value::List(vec![Value::Int(1), Value::Int(2)]), "[1, 2]"),
        (
            Value::Map([("k".to_string(), Value::Int(1))].into_iter().collect()),
            "{\"k\": 1}",
        ),
        (Value::Range { start: 1, end: 5, inclusive: false }, "1..5"),
        (Value::Range { start: 1, end: 5, inclusive: true }, "1..=5"),
        (
            Value::Struct(StructValue {
                name: "P".into(),
                fields: [("x".to_string(), Value::Int(1))].into_iter().collect(),
            }),
            "P { x: 1 }",
        ),
        (closure(Some("f")), "<fn f>"),
        (closure(None), "<fn <anon>>"),
        (
            Value::Agent(AgentHandle { id: 3, name: "c".into(), tx: Arc::new(Mutex::new(tx)) }),
            "<agent c:3>",
        ),
        (Value::Native("x".into()), "<native x>"),
        (Value::Borrowed(Box::new(Value::Int(1))), "&1"),
        (Value::Moved, "<moved>"),
        (Value::Shared(Arc::new(Value::Int(2))), "shared(2)"),
        (
            Value::Ref(RefHandle::Shared(Arc::new(Value::Int(4)))),
            "&4",
        ),
        (
            Value::Ref(RefHandle::Mut(Arc::new(Mutex::new(Value::Int(5))))),
            "&mut 5",
        ),
        (Value::ManualPtr(0x1000), "<manual 0x1000>"),
        (Value::ArenaPtr(0x2000), "<arena 0x2000>"),
        (
            Value::TensorValue(Arc::new(Tensor::zeros(2, 3))),
            "<Tensor 2x3>",
        ),
        (
            Value::MemoryMap(Arc::new(MemoryMapValue {
                entries: vec![
                    MemoryRegion { base: 0, length: 1, kind: MemoryKind::Usable },
                    MemoryRegion { base: 0, length: 1, kind: MemoryKind::Reserved },
                ],
            })),
            "<MemoryMap 2 regions>",
        ),
    ];
    for (v, want) in cases {
        assert_eq!(format!("{v:?}"), want, "value debug mismatch");
    }
}

#[test]
fn truthy_and_is_moved() {
    assert!(Value::Bool(true).truthy());
    assert!(!Value::Bool(false).truthy());
    assert!(!Value::Nil.truthy());
    assert!(!Value::Moved.truthy());
    assert!(!Value::Int(0).truthy());
    assert!(Value::Int(-1).truthy());
    assert!(Value::Borrowed(Box::new(Value::Int(0))).truthy() == false);
    assert!(Value::Borrowed(Box::new(Value::Int(1))).truthy());
    assert!(!Value::Shared(Arc::new(Value::Int(0))).truthy());
    assert!(Value::Shared(Arc::new(Value::Int(1))).truthy());
    // Everything else is truthy, including empty containers and strings.
    assert!(Value::Str(String::new()).truthy());
    assert!(Value::List(vec![]).truthy());
    assert!(Value::Float(0.0).truthy());
    assert!(Value::Moved.is_moved());
    assert!(!Value::Int(1).is_moved());
    assert!(!Value::Nil.is_moved());
}
