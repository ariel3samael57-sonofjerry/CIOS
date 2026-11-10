//! JSON encoding for `rept_runtime::value::Value`.
//!
//! Serializable variants: Int, Float, Str, Bool, Nil, List, Map,
//! Struct, Agent (as a remote handle reference).
//!
//! Non-serializable (rejected at encode time): Closure, Ref, Borrowed,
//! Moved, Native, Shared. Sending one of these is a runtime error.

use crate::value::{RefHandle, StructValue, Value};
use serde_json::{json, Value as Json};

#[derive(Debug, thiserror::Error)]
pub enum CodecError {
    #[error("value is not serializable: {0}")]
    NotSerializable(&'static str),
    #[error("bad wire value: {0}")]
    Bad(&'static str),
}

/// Encode a value to JSON. Agent handles are encoded as remote refs
/// (the id field); the receiver side re-hydrates them against the same
/// connection.
pub fn encode(v: &Value) -> Result<Json, CodecError> {
    let r = match v {
        Value::Int(i)   => json!({"Int": i}),
        Value::Float(f) => json!({"Float": f}),
        Value::Str(s)   => json!({"Str": s}),
        Value::Bool(b)  => json!({"Bool": b}),
        Value::Nil      => json!("Nil"),
        Value::List(xs) => {
            let items: Result<Vec<_>, _> = xs.iter().map(encode).collect();
            json!({"List": items?})
        }
        Value::Map(m) => {
            let mut obj = serde_json::Map::new();
            for (k, v) in m {
                obj.insert(k.clone(), encode(v)?);
            }
            json!({"Map": obj})
        }
        Value::Struct(StructValue { name, fields }) => {
            let mut obj = serde_json::Map::new();
            for (k, v) in fields {
                obj.insert(k.clone(), encode(v)?);
            }
            json!({"Struct": {"name": name, "fields": obj}})
        }
        Value::Agent(a) => json!({"AgentRef": format!("{}:{}", a.name, a.id)}),
        Value::Range { start, end, inclusive } => {
            json!({"Range": {"start": start, "end": end, "inclusive": inclusive}})
        }
        Value::Closure(_)  => return Err(CodecError::NotSerializable("Closure")),
        Value::Ref(RefHandle::Shared(_)) => return Err(CodecError::NotSerializable("&ref")),
        Value::Ref(RefHandle::Mut(_))    => return Err(CodecError::NotSerializable("&mut ref")),
        Value::Borrowed(_) => return Err(CodecError::NotSerializable("&ref")),
        Value::Moved       => return Err(CodecError::NotSerializable("<moved>")),
        Value::Native(_)   => return Err(CodecError::NotSerializable("native")),
        Value::Shared(_)   => return Err(CodecError::NotSerializable("shared")),
        Value::Remote(_)   => return Err(CodecError::NotSerializable("remote")),
        Value::ManualPtr(_) => return Err(CodecError::NotSerializable("manual ptr")),
        Value::ArenaPtr(_) => return Err(CodecError::NotSerializable("arena ptr")),
        Value::TensorValue(_) => return Err(CodecError::NotSerializable("tensor")),
        Value::MemoryMap(_) => return Err(CodecError::NotSerializable("memory map")),
    };
    Ok(r)
}

/// Decode a JSON value back to a runtime `Value`. AgentRef decodes to a
/// `RemoteRef` native marker; the transport re-binds it to a live handle
/// before passing to the evaluator.
pub fn decode(j: &Json) -> Result<Value, CodecError> {
    if j == "Nil" { return Ok(Value::Nil); }
    let obj = j.as_object().ok_or(CodecError::Bad("expected object"))?;
    if let Some(i) = obj.get("Int").and_then(|v| v.as_i64()) {
        return Ok(Value::Int(i));
    }
    if let Some(f) = obj.get("Float").and_then(|v| v.as_f64()) {
        return Ok(Value::Float(f));
    }
    if let Some(s) = obj.get("Str").and_then(|v| v.as_str()) {
        return Ok(Value::Str(s.to_string()));
    }
    if let Some(b) = obj.get("Bool").and_then(|v| v.as_bool()) {
        return Ok(Value::Bool(b));
    }
    if let Some(arr) = obj.get("List").and_then(|v| v.as_array()) {
        let mut out = Vec::with_capacity(arr.len());
        for jv in arr { out.push(decode(jv)?); }
        return Ok(Value::List(out));
    }
    if let Some(m) = obj.get("Map").and_then(|v| v.as_object()) {
        let mut out = std::collections::BTreeMap::new();
        for (k, jv) in m {
            out.insert(k.clone(), decode(jv)?);
        }
        return Ok(Value::Map(out));
    }
    if let Some(s) = obj.get("Struct").and_then(|v| v.as_object()) {
        let name = s.get("name").and_then(|v| v.as_str())
            .ok_or(CodecError::Bad("struct missing name"))?;
        let fields = s.get("fields").and_then(|v| v.as_object())
            .ok_or(CodecError::Bad("struct missing fields"))?;
        let mut fm = std::collections::BTreeMap::new();
        for (k, jv) in fields { fm.insert(k.clone(), decode(jv)?); }
        return Ok(Value::Struct(StructValue { name: name.into(), fields: fm }));
    }
    if let Some(s) = obj.get("AgentRef").and_then(|v| v.as_str()) {
        return Ok(Value::Native(format!("<remote-ref:{}>", s)));
    }
    if let Some(r) = obj.get("Range").and_then(|v| v.as_object()) {
        let start = r.get("start").and_then(|v| v.as_i64()).ok_or(CodecError::Bad("range start"))?;
        let end   = r.get("end").and_then(|v| v.as_i64()).ok_or(CodecError::Bad("range end"))?;
        let inclusive = r.get("inclusive").and_then(|v| v.as_bool()).unwrap_or(false);
        return Ok(Value::Range { start, end, inclusive });
    }
    Err(CodecError::Bad("unknown value shape"))
}