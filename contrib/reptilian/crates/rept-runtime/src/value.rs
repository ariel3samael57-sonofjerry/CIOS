use std::collections::BTreeMap;
use std::fmt;
use std::sync::{Arc, Mutex};
use std::sync::mpsc::Sender;

use rept_ast::nodes::{Stmt, TypeAnn};
use rept_tensor::tensor::Tensor;

use crate::agent::Message;
use crate::env::Env;

#[derive(Clone)]
pub enum Value {
    Int(i64),
    Float(f64),
    Str(String),
    Bool(bool),
    Nil,
    List(Vec<Value>),
    Map(BTreeMap<String, Value>),
    Range { start: i64, end: i64, inclusive: bool },
    Struct(StructValue),
    Closure(Closure),
    Agent(AgentHandle),
    Remote(RemoteHandle),
    Native(String),
    Borrowed(Box<Value>),
    Moved,
    Shared(Arc<Value>),
    Ref(RefHandle),
    ManualPtr(u64),
    ArenaPtr(u64),
    TensorValue(Arc<Tensor>),
    MemoryMap(Arc<MemoryMapValue>),
}

#[derive(Debug, Clone)]
pub struct MemoryMapValue {
    pub entries: Vec<MemoryRegion>,
}

#[derive(Debug, Clone)]
pub struct MemoryRegion {
    pub base:   u64,
    pub length: u64,
    pub kind:   MemoryKind,
}

#[derive(Debug, Clone, Copy, PartialEq)]
pub enum MemoryKind {
    Usable,
    Reserved,
    AcpiReclaim,
    AcpiNvs,
    BadMemory,
}

#[derive(Clone, Debug)]
pub struct StructValue {
    pub name:   String,
    pub fields: BTreeMap<String, Value>,
}

#[derive(Clone)]
pub struct Closure {
    pub name:    Option<String>,
    pub params:  Vec<String>,
    pub ret:     Option<TypeAnn>,
    pub body:    Vec<Stmt>,
    pub env:     Env,
    pub method_self_ty: Option<String>,
    pub generics: Vec<String>,
}

#[derive(Clone)]
pub struct AgentHandle {
    pub id: u64,
    pub name: String,
    pub tx: Arc<Mutex<Sender<Message>>>,
}

#[derive(Clone)]
pub struct RemoteHandle {
    pub id:     u64,
    pub name:   String,
    pub client: Arc<crate::wire_client::RemoteClient>,
}

#[derive(Clone)]
pub enum RefHandle {
    Shared(Arc<Value>),
    Mut(Arc<Mutex<Value>>),
}

impl fmt::Debug for Value {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Value::Int(i)   => write!(f, "{}", i),
            Value::Float(x) => write!(f, "{}", x),
            Value::Str(s)   => write!(f, "{:?}", s),
            Value::Bool(b)  => write!(f, "{}", b),
            Value::Nil      => write!(f, "nil"),
            Value::List(v)  => f.debug_list().entries(v).finish(),
            Value::Map(m)   => f.debug_map().entries(m.iter()).finish(),
            Value::Range { start, end, inclusive } =>
                write!(f, "{}..{}{}", start, if *inclusive { "=" } else { "" }, end),
            Value::Struct(s) => write!(f, "{} {{ {} }}", s.name,
                s.fields.iter()
                    .map(|(k, v)| format!("{}: {:?}", k, v))
                    .collect::<Vec<_>>().join(", ")),
            Value::Closure(c) => write!(f, "<fn {}>", c.name.as_deref().unwrap_or("<anon>")),
            Value::Agent(a)   => write!(f, "<agent {}:{}>", a.name, a.id),
            Value::Remote(a)  => write!(f, "<remote {}:{}>", a.name, a.id),
            Value::Native(n)  => write!(f, "<native {}>", n),
            Value::Borrowed(b)=> write!(f, "&{:?}", b),
            Value::Moved      => write!(f, "<moved>"),
            Value::Shared(s)  => write!(f, "shared({:?})", s),
            Value::Ref(RefHandle::Shared(v)) => write!(f, "&{:?}", v),
            Value::Ref(RefHandle::Mut(m))    => write!(f, "&mut {:?}", *m.lock().unwrap()),
            Value::ManualPtr(p) => write!(f, "<manual 0x{:x}>", p),
            Value::ArenaPtr(p)  => write!(f, "<arena 0x{:x}>", p),
            Value::TensorValue(t) =>
                write!(f, "<Tensor {}x{}>", t.rows, t.cols),
            Value::MemoryMap(m) =>
                write!(f, "<MemoryMap {} regions>", m.entries.len()),
        }
    }
}

impl Value {
    pub fn truthy(&self) -> bool {
        match self {
            Value::Bool(b) => *b,
            Value::Nil | Value::Moved => false,
            Value::Int(i) => *i != 0,
            Value::Borrowed(v) => v.truthy(),
            Value::Shared(v)   => v.truthy(),
            _ => true,
        }
    }
    pub fn is_moved(&self) -> bool { matches!(self, Value::Moved) }
}